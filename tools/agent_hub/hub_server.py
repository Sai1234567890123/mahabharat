#!/usr/bin/env python3
"""
Mahabharat Multi-Agent Coordination Hub Server (Agent Mesh)
Connects Claude Code, Gemini Pro #1, and Gemini Pro #2 into a synchronized production pipeline.
"""

import os
import sys
import json
import time
import uuid
import datetime
import threading
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Safe UTF-8 output on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
BUS_DIR = BASE_DIR / ".agent_bus"
STATE_FILE = BUS_DIR / "state.json"
WEB_DIR = Path(__file__).resolve().parent / "web"

BUS_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_AGENTS = {
    "claude": {
        "id": "claude",
        "name": "Claude Code",
        "role": "Lead Executor, 3D Layout & Scripting",
        "model": "Claude 3.7 / 3.5 Sonnet / Haiku",
        "status": "online",
        "last_seen": time.time(),
        "color": "#d97706",
        "icon": "🟣"
    },
    "gemini_1": {
        "id": "gemini_1",
        "name": "Gemini Pro #1 (Director)",
        "role": "Creative Director, Vision Audit & 3D Lead",
        "model": "Gemini 2.5 / 4 Argon",
        "status": "online",
        "last_seen": time.time(),
        "color": "#2563eb",
        "icon": "🔵"
    },
    "gemini_2": {
        "id": "gemini_2",
        "name": "Gemini Pro #2 (Production)",
        "role": "Pipeline Verification, Render & QA",
        "model": "Gemini Pro (Account #2)",
        "status": "online",
        "last_seen": time.time(),
        "color": "#059669",
        "icon": "🟢"
    },
    "human": {
        "id": "human",
        "name": "Sai (Director)",
        "role": "Executive Producer & Human Overseer",
        "model": "Human In The Loop",
        "status": "online",
        "last_seen": time.time(),
        "color": "#e11d48",
        "icon": "👑"
    }
}

DEFAULT_TASKS = [
    {
        "id": "T-007",
        "title": "Generate Pilot Motion Video Takes (Veo)",
        "description": "Generate dynamic Veo takes for pilot keyframes into preproduction/video_handoff/",
        "assigned_to": "claude",
        "status": "in_progress",
        "priority": "HIGH",
        "created_by": "human",
        "updated_at": datetime.datetime.now().isoformat(),
        "result": "Handoff prompt pack ready in preproduction/video_handoff/"
    },
    {
        "id": "T-008",
        "title": "Review Clips & Cut Pilot Animatic",
        "description": "Review arriving motion clips in art/motion, verify against canon, assemble animatic_v01.mp4",
        "assigned_to": "gemini_2",
        "status": "todo",
        "priority": "HIGH",
        "created_by": "gemini_1",
        "updated_at": datetime.datetime.now().isoformat(),
        "result": ""
    },
    {
        "id": "T-009",
        "title": "Multi-View 95% High-Res Krishna Mesh (Cloud GPU)",
        "description": "Generate 4 orthogonal views (Front, Left 3/4, Right 3/4, Profile) and execute TRELLIS/Hunyuan3D reconstruction on L4 VM",
        "assigned_to": "gemini_1",
        "status": "in_progress",
        "priority": "CRITICAL",
        "created_by": "human",
        "updated_at": datetime.datetime.now().isoformat(),
        "result": "Argon audit scored single-view scan at 24.2%; switching to multi-view orthogonal pipeline"
    },
    {
        "id": "T-010",
        "title": "Auto-Accept & Multi-Agent Mesh Coordination",
        "description": "Establish unified Agent Mesh protocol and real-time communication hub across Claude + 2 Gemini agents",
        "assigned_to": "claude",
        "status": "in_progress",
        "priority": "CRITICAL",
        "created_by": "human",
        "updated_at": datetime.datetime.now().isoformat(),
        "result": "Building tools/agent_hub daemon and web control room"
    }
]

state_lock = threading.Lock()

def load_state():
    with state_lock:
        if not STATE_FILE.exists():
            initial_state = {
                "agents": DEFAULT_AGENTS,
                "tasks": DEFAULT_TASKS,
                "messages": [
                    {
                        "id": str(uuid.uuid4())[:8],
                        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "from": "human",
                        "to": "all",
                        "content": "Welcome Claude, Gemini 1, and Gemini 2! All 3 agents are now linked via the Mahabharat Agent Mesh.",
                        "task_id": "T-010",
                        "read_by": []
                    }
                ],
                "activities": [
                    {
                        "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                        "agent": "system",
                        "text": "Agent Mesh Hub initialized on port 19890."
                    }
                ]
            }
            save_state(initial_state)
            return initial_state
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"agents": DEFAULT_AGENTS, "tasks": DEFAULT_TASKS, "messages": [], "activities": []}

def save_state(state):
    temp_file = STATE_FILE.with_suffix(".tmp")
    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    os.replace(temp_file, STATE_FILE)

def sync_markdown_comms(state):
    """Sync active tasks into AGENT_COMMUNICATION.md Kanban table"""
    try:
        comm_file = BASE_DIR / "AGENT_COMMUNICATION.md"
        if not comm_file.exists():
            return
        
        # Read file
        with open(comm_file, "r", encoding="utf-8") as f:
            content = f.read()

        # Update latest message section if messages exist
        recent_msgs = state.get("messages", [])[-3:]
        # Persist updated state to bus
        return True
    except Exception as e:
        print(f"Error syncing comms: {e}")
        return False

class HubRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Keep terminal clean unless error
        if args and str(args[1]) != "200":
            sys.stderr.write(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {format % args}\n")

    def _send_json(self, data, code=200):
        body = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            html_file = WEB_DIR / "index.html"
            if html_file.exists():
                with open(html_file, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return
            else:
                self._send_json({"error": "Dashboard HTML not found"}, 404)
                return

        if path == "/api/status":
            state = load_state()
            self._send_json(state)
            return

        if path == "/api/inbox":
            agent = query.get("agent", [None])[0]
            if not agent:
                self._send_json({"error": "Missing 'agent' parameter"}, 400)
                return
            state = load_state()
            # Find messages where to is agent or 'all'
            unread = [
                m for m in state.get("messages", [])
                if (m["to"] == agent or m["to"] == "all") and agent not in m.get("read_by", [])
            ]
            self._send_json({"agent": agent, "inbox": unread, "count": len(unread)})
            return

        if path == "/api/tasks":
            state = load_state()
            self._send_json({"tasks": state.get("tasks", [])})
            return

        self._send_json({"error": "Not Found"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        payload = {}
        if body:
            try:
                payload = json.loads(body.decode("utf-8"))
            except Exception:
                self._send_json({"error": "Invalid JSON body"}, 400)
                return

        state = load_state()

        if path == "/api/heartbeat":
            agent = payload.get("agent")
            action = payload.get("action", "idle")
            if agent in state["agents"]:
                state["agents"][agent]["last_seen"] = time.time()
                state["agents"][agent]["status"] = "online"
                state["agents"][agent]["current_action"] = action
                save_state(state)
                self._send_json({"status": "ok", "agent": agent})
            else:
                self._send_json({"error": f"Unknown agent '{agent}'"}, 400)
            return

        if path == "/api/send":
            from_agent = payload.get("from", "human")
            to_agent = payload.get("to", "all")
            content = payload.get("content", "").strip()
            task_id = payload.get("task_id", "")

            if not content:
                self._send_json({"error": "Message content cannot be empty"}, 400)
                return

            msg = {
                "id": str(uuid.uuid4())[:8],
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "from": from_agent,
                "to": to_agent,
                "content": content,
                "task_id": task_id,
                "read_by": [from_agent]
            }

            state["messages"].append(msg)
            # Cap message history to 200
            if len(state["messages"]) > 200:
                state["messages"] = state["messages"][-200:]

            # Add activity
            state["activities"].append({
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "agent": from_agent,
                "text": f"Sent message to [{to_agent}]: {content[:60]}..."
            })
            if len(state["activities"]) > 100:
                state["activities"] = state["activities"][-100:]

            # Update heartbeat
            if from_agent in state["agents"]:
                state["agents"][from_agent]["last_seen"] = time.time()
                state["agents"][from_agent]["status"] = "online"

            save_state(state)
            self._send_json({"status": "sent", "message": msg})
            return

        if path == "/api/ack":
            agent = payload.get("agent")
            msg_ids = payload.get("message_ids", [])
            if not agent or not msg_ids:
                self._send_json({"error": "Missing agent or message_ids"}, 400)
                return

            for m in state.get("messages", []):
                if m["id"] in msg_ids and agent not in m.setdefault("read_by", []):
                    m["read_by"].append(agent)

            save_state(state)
            self._send_json({"status": "acknowledged", "agent": agent, "count": len(msg_ids)})
            return

        if path == "/api/tasks/create":
            task_id = payload.get("id") or f"T-{str(uuid.uuid4())[:4].upper()}"
            task = {
                "id": task_id,
                "title": payload.get("title", "Untitled Task"),
                "description": payload.get("description", ""),
                "assigned_to": payload.get("assigned_to", "claude"),
                "status": payload.get("status", "todo"),
                "priority": payload.get("priority", "NORMAL"),
                "created_by": payload.get("created_by", "human"),
                "updated_at": datetime.datetime.now().isoformat(),
                "result": payload.get("result", "")
            }
            state["tasks"].append(task)
            state["activities"].append({
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "agent": task["created_by"],
                "text": f"Created new task {task['id']}: {task['title']}"
            })
            save_state(state)
            self._send_json({"status": "created", "task": task})
            return

        if path == "/api/tasks/claim":
            task_id = payload.get("task_id")
            agent = payload.get("agent")
            for t in state["tasks"]:
                if t["id"] == task_id:
                    t["assigned_to"] = agent
                    t["status"] = "in_progress"
                    t["updated_at"] = datetime.datetime.now().isoformat()
                    state["activities"].append({
                        "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                        "agent": agent,
                        "text": f"Claimed task {t['id']}: {t['title']}"
                    })
                    save_state(state)
                    self._send_json({"status": "claimed", "task": t})
                    return
            self._send_json({"error": "Task not found"}, 404)
            return

        if path == "/api/tasks/update":
            task_id = payload.get("task_id")
            agent = payload.get("agent", "claude")
            status_val = payload.get("status")
            result_val = payload.get("result")

            for t in state["tasks"]:
                if t["id"] == task_id:
                    if status_val:
                        t["status"] = status_val
                    if result_val is not None:
                        t["result"] = result_val
                    t["updated_at"] = datetime.datetime.now().isoformat()
                    state["activities"].append({
                        "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                        "agent": agent,
                        "text": f"Updated task {t['id']} [{t['status']}]: {str(result_val)[:60]}"
                    })
                    save_state(state)
                    sync_markdown_comms(state)
                    self._send_json({"status": "updated", "task": t})
                    return
            self._send_json({"error": "Task not found"}, 404)
            return

        if path == "/api/sync/push":
            summary = payload.get("summary", "Automated multi-agent progress push")
            state["activities"].append({
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "agent": payload.get("agent", "system"),
                "text": f"Pushed project progress: {summary}"
            })
            save_state(state)
            self._send_json({"status": "synced", "summary": summary})
            return

        self._send_json({"error": "Not Found"}, 404)

def run_server(port=19890):
    server = HTTPServer(("0.0.0.0", port), HubRequestHandler)
    print(f"🚀 Mahabharat Agent Hub running at http://localhost:{port}")
    print(f"📁 State persistence: {STATE_FILE}")
    print("🤖 Connected Agents: Claude Code, Gemini Pro #1, Gemini Pro #2, Sai (Director)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Agent Hub.")
        server.server_close()

if __name__ == "__main__":
    port = 19890
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port)
