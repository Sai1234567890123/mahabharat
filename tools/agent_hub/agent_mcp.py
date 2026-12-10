#!/usr/bin/env python3
"""
Model Context Protocol (MCP) Server for Mahabharat Agent Mesh
Allows Claude Code and Antigravity Gemini agents to communicate natively via LLM tool calls.
"""

import sys
import json
import uuid
import datetime
from pathlib import Path

# Force UTF-8 on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
BUS_DIR = BASE_DIR / ".agent_bus"
STATE_FILE = BUS_DIR / "state.json"

TOOLS_DEFINITION = [
    {
        "name": "mesh_send_message",
        "description": "Send a communication message to another AI agent in the Mahabharat Mesh (claude, gemini_1, gemini_2, or all).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "from_agent": {
                    "type": "string",
                    "description": "Your agent identifier (claude, gemini_1, gemini_2, or human)",
                    "enum": ["claude", "gemini_1", "gemini_2", "human"]
                },
                "to_agent": {
                    "type": "string",
                    "description": "Recipient agent (claude, gemini_1, gemini_2, all, or human)",
                    "enum": ["claude", "gemini_1", "gemini_2", "all", "human"]
                },
                "message": {
                    "type": "string",
                    "description": "Detailed message, handoff note, or instruction."
                },
                "task_id": {
                    "type": "string",
                    "description": "Optional Task ID related to this communication (e.g. T-008)."
                }
            },
            "required": ["from_agent", "to_agent", "message"]
        }
    },
    {
        "name": "mesh_read_inbox",
        "description": "Check for unread messages sent to your agent by other agents in the Mahabharat Mesh.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "agent": {
                    "type": "string",
                    "description": "Your agent identity (claude, gemini_1, or gemini_2)",
                    "enum": ["claude", "gemini_1", "gemini_2"]
                },
                "mark_read": {
                    "type": "boolean",
                    "description": "Whether to mark fetched messages as read (default: true)",
                    "default": True
                }
            },
            "required": ["agent"]
        }
    },
    {
        "name": "mesh_claim_task",
        "description": "Claim a task from the shared Mahabharat task board to work on.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "The task ID to claim (e.g. T-008, T-009)"
                },
                "agent": {
                    "type": "string",
                    "description": "Your agent identity (claude, gemini_1, gemini_2)",
                    "enum": ["claude", "gemini_1", "gemini_2"]
                }
            },
            "required": ["task_id", "agent"]
        }
    },
    {
        "name": "mesh_update_task",
        "description": "Update status and results for a task you are executing.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "The task ID being updated"
                },
                "agent": {
                    "type": "string",
                    "description": "Your agent identity",
                    "enum": ["claude", "gemini_1", "gemini_2"]
                },
                "status": {
                    "type": "string",
                    "description": "New status for the task",
                    "enum": ["todo", "in_progress", "review", "done"]
                },
                "result": {
                    "type": "string",
                    "description": "Summary of result, generated artifacts, or notes."
                }
            },
            "required": ["task_id", "agent", "status"]
        }
    },
    {
        "name": "mesh_push_progress",
        "description": "Publish milestone progress, synchronize pipeline records, and alert all partner agents.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "agent": {
                    "type": "string",
                    "description": "Your agent identity",
                    "enum": ["claude", "gemini_1", "gemini_2"]
                },
                "summary": {
                    "type": "string",
                    "description": "Concise summary of work completed and assets created."
                }
            },
            "required": ["agent", "summary"]
        }
    }
]

def load_state():
    if not STATE_FILE.exists():
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import hub_server
        return hub_server.load_state()
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"agents": {}, "tasks": [], "messages": [], "activities": []}

def save_state(state):
    BUS_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    tmp.replace(STATE_FILE)

def handle_call_tool(name, args):
    state = load_state()

    if name == "mesh_send_message":
        from_agent = args["from_agent"]
        to_agent = args["to_agent"]
        msg_text = args["message"]
        task_id = args.get("task_id", "")

        msg = {
            "id": str(uuid.uuid4())[:8],
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "from": from_agent,
            "to": to_agent,
            "content": msg_text,
            "task_id": task_id,
            "read_by": [from_agent]
        }
        state["messages"].append(msg)
        state["activities"].append({
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
            "agent": from_agent,
            "text": f"Sent message to [{to_agent}]: {msg_text[:60]}"
        })
        save_state(state)
        return f"Message {msg['id']} sent successfully to {to_agent}."

    elif name == "mesh_read_inbox":
        agent = args["agent"]
        mark_read = args.get("mark_read", True)

        inbox = [
            m for m in state.get("messages", [])
            if (m["to"] == agent or m["to"] == "all") and agent not in m.get("read_by", [])
        ]

        if mark_read:
            for m in inbox:
                if agent not in m.setdefault("read_by", []):
                    m["read_by"].append(agent)
            save_state(state)

        if not inbox:
            return f"Inbox empty for {agent}. No unread messages."
        
        lines = [f"Inbox for {agent} ({len(inbox)} unread messages):"]
        for m in inbox:
            lines.append(f"- [{m['id']}] From {m['from']} ({m['timestamp']}): {m['content']}")
            if m.get("task_id"):
                lines.append(f"  Task ID: {m['task_id']}")
        return "\n".join(lines)

    elif name == "mesh_claim_task":
        task_id = args["task_id"]
        agent = args["agent"]
        for t in state.get("tasks", []):
            if t["id"] == task_id:
                t["assigned_to"] = agent
                t["status"] = "in_progress"
                t["updated_at"] = datetime.datetime.now().isoformat()
                save_state(state)
                return f"Task {task_id} ('{t['title']}') successfully claimed by {agent}."
        return f"Task {task_id} not found on task board."

    elif name == "mesh_update_task":
        task_id = args["task_id"]
        agent = args["agent"]
        status_val = args["status"]
        result_val = args.get("result", "")

        for t in state.get("tasks", []):
            if t["id"] == task_id:
                t["status"] = status_val
                if result_val:
                    t["result"] = result_val
                t["updated_at"] = datetime.datetime.now().isoformat()
                state["activities"].append({
                    "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                    "agent": agent,
                    "text": f"Updated task {task_id} -> {status_val}"
                })
                save_state(state)
                return f"Task {task_id} updated to '{status_val}'. Result: {result_val}"
        return f"Task {task_id} not found."

    elif name == "mesh_push_progress":
        agent = args["agent"]
        summary = args["summary"]
        prog_file = BASE_DIR / "pipeline_progress.json"
        if prog_file.exists():
            try:
                with open(prog_file, "r", encoding="utf-8") as f:
                    prog = json.load(f)
                prog["last_multi_agent_sync"] = {
                    "timestamp": datetime.datetime.now().isoformat(),
                    "summary": summary,
                    "pushed_by": agent
                }
                with open(prog_file, "w", encoding="utf-8") as f:
                    json.dump(prog, f, indent=2, ensure_ascii=False)
            except Exception:
                pass
        
        state["activities"].append({
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
            "agent": agent,
            "text": f"Pushed project progress: {summary}"
        })
        save_state(state)
        return f"Progress milestone recorded and published to Mahabharat project records by {agent}."

    return "Unknown tool"

def send_response(response):
    body = json.dumps(response, ensure_ascii=False)
    sys.stdout.write(body + "\n")
    sys.stdout.flush()

def main():
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue

        req_id = req.get("id")
        method = req.get("method")

        if method == "initialize":
            send_response({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {}
                    },
                    "serverInfo": {
                        "name": "mahabharat-agent-mesh",
                        "version": "1.0.0"
                    }
                }
            })
        elif method == "notifications/initialized":
            pass # No response required for notifications
        elif method == "ping":
            send_response({"jsonrpc": "2.0", "id": req_id, "result": {}})
        elif method == "tools/list":
            send_response({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "tools": TOOLS_DEFINITION
                }
            })
        elif method == "tools/call":
            params = req.get("params", {})
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            try:
                res_text = handle_call_tool(tool_name, tool_args)
                send_response({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": str(res_text)
                            }
                        ]
                    }
                })
            except Exception as e:
                send_response({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "isError": True,
                    "result": {
                        "content": [
                            {"type": "text", "text": f"Error: {str(e)}"}
                        ]
                    }
                })
        else:
            if req_id is not None:
                send_response({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {
                        "code": -32601,
                        "message": f"Method '{method}' not implemented."
                    }
                })

if __name__ == "__main__":
    main()
