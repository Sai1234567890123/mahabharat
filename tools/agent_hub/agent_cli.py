#!/usr/bin/env python3
"""
Mahabharat Agent Mesh CLI Client
Enables Claude Code and Gemini Antigravity agents to send/receive messages, claim tasks, and push project progress.
Can operate via HTTP daemon (port 19890) or directly on .agent_bus/state.json if daemon is inactive.
"""

import sys
import json
import argparse
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime

# Safe UTF-8 output on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
BUS_DIR = BASE_DIR / ".agent_bus"
STATE_FILE = BUS_DIR / "state.json"
HUB_URL = "http://localhost:19890"

def _http_request(endpoint, method="GET", data=None):
    url = f"{HUB_URL}{endpoint}"
    try:
        req = urllib.request.Request(url, method=method)
        req.add_header("Content-Type", "application/json")
        body = json.dumps(data).encode("utf-8") if data else None
        with urllib.request.urlopen(req, data=body, timeout=2) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None

def _load_fallback_state():
    if not STATE_FILE.exists():
        # Import hub_server default initializer
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import hub_server
        return hub_server.load_state()
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading state file: {e}", file=sys.stderr)
        return {"agents": {}, "tasks": [], "messages": [], "activities": []}

def _save_fallback_state(state):
    BUS_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    tmp.replace(STATE_FILE)

# CLI actions
def cmd_status(args):
    res = _http_request("/api/status")
    if not res:
        res = _load_fallback_state()
        print("⚠️ [Offline File Mode - Hub Daemon not running on 19890]")
    
    print("\n================== 🕉️ MAHABHARAT AGENT MESH ==================")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n--- AGENTS ---")
    for aid, a in res.get("agents", {}).items():
        print(f"{a.get('icon', '🤖')} {a['name']:<28} | Role: {a['role']:<38} | Status: {a.get('status', 'online')}")
    
    print("\n--- ACTIVE TASKS ---")
    for t in res.get("tasks", []):
        status_icon = "⏳" if t["status"] == "in_progress" else ("✅" if t["status"] == "done" else "📋")
        print(f"{status_icon} [{t['id']}] {t['title']:<48} -> {t.get('assigned_to', 'unassigned')} ({t['status']})")
    
    print("\n--- RECENT MESSAGES (Last 5) ---")
    for m in res.get("messages", [])[-5:]:
        print(f"[{m['timestamp']}] {m['from']} ➡️ {m['to']}: {m['content']}")
    print("===============================================================\n")

def cmd_send(args):
    payload = {
        "from": args.sender,
        "to": args.to,
        "content": args.msg,
        "task_id": args.task or ""
    }
    res = _http_request("/api/send", method="POST", data=payload)
    if res and res.get("status") == "sent":
        print(f"✅ Sent message [{res['message']['id']}] from {args.sender} to {args.to}")
        return

    # Fallback to direct state file
    state = _load_fallback_state()
    import uuid
    msg = {
        "id": str(uuid.uuid4())[:8],
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "from": args.sender,
        "to": args.to,
        "content": args.msg,
        "task_id": args.task or "",
        "read_by": [args.sender]
    }
    state["messages"].append(msg)
    _save_fallback_state(state)
    print(f"✅ [File Mode] Sent message [{msg['id']}] from {args.sender} to {args.to}")

def cmd_inbox(args):
    res = _http_request(f"/api/inbox?agent={args.agent}")
    if res and "inbox" in res:
        inbox = res["inbox"]
    else:
        state = _load_fallback_state()
        inbox = [
            m for m in state.get("messages", [])
            if (m["to"] == args.agent or m["to"] == "all") and args.agent not in m.get("read_by", [])
        ]
    
    if not inbox:
        print(f"📭 Inbox empty for agent '{args.agent}'.")
        return
    
    print(f"\n📬 Inbox for {args.agent.upper()} ({len(inbox)} unread messages):")
    msg_ids = []
    for m in inbox:
        msg_ids.append(m["id"])
        print(f"  • [{m['id']}] From: {m['from']} | Time: {m['timestamp']}")
        if m.get("task_id"):
            print(f"    Task: {m['task_id']}")
        print(f"    Message: {m['content']}\n")
    
    if args.ack:
        ack_res = _http_request("/api/ack", method="POST", data={"agent": args.agent, "message_ids": msg_ids})
        if not ack_res:
            state = _load_fallback_state()
            for m in state.get("messages", []):
                if m["id"] in msg_ids and args.agent not in m.setdefault("read_by", []):
                    m["read_by"].append(args.agent)
            _save_fallback_state(state)
        print(f" Marked {len(msg_ids)} messages as read.")

def cmd_task_claim(args):
    payload = {"task_id": args.task_id, "agent": args.agent}
    res = _http_request("/api/tasks/claim", method="POST", data=payload)
    if res and "task" in res:
        print(f"✅ Agent '{args.agent}' successfully claimed task {args.task_id}!")
        return

    state = _load_fallback_state()
    for t in state["tasks"]:
        if t["id"] == args.task_id:
            t["assigned_to"] = args.agent
            t["status"] = "in_progress"
            t["updated_at"] = datetime.now().isoformat()
            _save_fallback_state(state)
            print(f"✅ [File Mode] Agent '{args.agent}' claimed task {args.task_id}!")
            return
    print(f"❌ Task {args.task_id} not found.")

def cmd_task_update(args):
    payload = {
        "task_id": args.task_id,
        "agent": args.agent,
        "status": args.status,
        "result": args.result
    }
    res = _http_request("/api/tasks/update", method="POST", data=payload)
    if res and "task" in res:
        print(f"✅ Task {args.task_id} updated: status={args.status}")
        return

    state = _load_fallback_state()
    for t in state["tasks"]:
        if t["id"] == args.task_id:
            if args.status:
                t["status"] = args.status
            if args.result is not None:
                t["result"] = args.result
            t["updated_at"] = datetime.now().isoformat()
            _save_fallback_state(state)
            print(f"✅ [File Mode] Task {args.task_id} updated.")
            return
    print(f"❌ Task {args.task_id} not found.")

def cmd_push(args):
    summary = args.summary or "Multi-agent synchronized project push"
    payload = {"agent": args.agent or "claude", "summary": summary}
    _http_request("/api/sync/push", method="POST", data=payload)
    
    # Also update pipeline_progress.json if it exists
    prog_file = BASE_DIR / "pipeline_progress.json"
    if prog_file.exists():
        try:
            with open(prog_file, "r", encoding="utf-8") as f:
                prog = json.load(f)
            prog["last_multi_agent_sync"] = {
                "timestamp": datetime.now().isoformat(),
                "summary": summary,
                "pushed_by": args.agent or "claude"
            }
            with open(prog_file, "w", encoding="utf-8") as f:
                json.dump(prog, f, indent=2, ensure_ascii=False)
            print(f" Updated pipeline_progress.json with sync milestone.")
        except Exception as e:
            print(f"Warning: could not update pipeline_progress.json: {e}")
            
    print(f"🚀 Project progress synchronized and broadcast across Mahabharat Studio!")

def main():
    parser = argparse.ArgumentParser(description="Mahabharat Multi-Agent Mesh CLI")
    subparsers = parser.add_subparsers(dest="command")

    # status
    p_status = subparsers.add_parser("status", help="Show system status, agents, tasks, and recent messages")
    p_status.set_defaults(func=cmd_status)

    # send
    p_send = subparsers.add_parser("send", help="Send a message to another agent or broadcast")
    p_send.add_argument("--from", dest="sender", default="claude", choices=["claude", "gemini_1", "gemini_2", "human"], help="Sender identity")
    p_send.add_argument("--to", required=True, help="Recipient (claude, gemini_1, gemini_2, all, human)")
    p_send.add_argument("--msg", required=True, help="Message body")
    p_send.add_argument("--task", default="", help="Associated Task ID")
    p_send.set_defaults(func=cmd_send)

    # inbox
    p_inbox = subparsers.add_parser("inbox", help="Check incoming messages for an agent")
    p_inbox.add_argument("--agent", required=True, choices=["claude", "gemini_1", "gemini_2", "human"], help="Agent identity")
    p_inbox.add_argument("--ack", action="store_true", help="Mark retrieved messages as read")
    p_inbox.set_defaults(func=cmd_inbox)

    # task-claim
    p_claim = subparsers.add_parser("task-claim", help="Claim a task for an agent")
    p_claim.add_argument("--task-id", required=True, help="Task ID (e.g. T-008)")
    p_claim.add_argument("--agent", required=True, choices=["claude", "gemini_1", "gemini_2"], help="Agent identity")
    p_claim.set_defaults(func=cmd_task_claim)

    # task-update
    p_update = subparsers.add_parser("task-update", help="Update task status or result")
    p_update.add_argument("--task-id", required=True, help="Task ID")
    p_update.add_argument("--agent", default="claude", help="Agent updating the task")
    p_update.add_argument("--status", choices=["todo", "in_progress", "review", "done"], help="New status")
    p_update.add_argument("--result", help="Result or output note")
    p_update.set_defaults(func=cmd_task_update)

    # push
    p_push = subparsers.add_parser("push", help="Push current results and update project records")
    p_push.add_argument("--agent", default="claude", help="Agent initiating push")
    p_push.add_argument("--summary", default="", help="Summary of work completed")
    p_push.set_defaults(func=cmd_push)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)

if __name__ == "__main__":
    main()
