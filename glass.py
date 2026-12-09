"""Bounded read-only agent demo; no tool has network or write access."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
CHANGES = {
    "viewer": "Add a trace viewer for model requests and tool decisions.",
    "replay": "Replay recorded steps locally, without invoking any tools.",
}
TOOLS = [
    {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": props,
                       "required": list(props), "additionalProperties": False}
    }}
    for name, description, props in [
        ("list_changes", "List the public demo release changes.", {}),
        ("inspect_change", "Read a selected change.", {"id": {"type": "string", "enum": list(CHANGES)}}),
    ]
]

def gate(name, args):
    if name == "list_changes" and args == {}:
        return {"status": "executed", "result": list(CHANGES)}
    if name == "inspect_change" and isinstance(args, dict) and set(args) == {"id"}:
        item = args["id"]
        if isinstance(item, str) and item in CHANGES:
            return {"status": "executed", "result": CHANGES[item]}
    return {"status": "denied", "reason": "Tool or arguments outside the demo allowlist"}

def fixture(n, denied, messages):
    if n == 0 or n == 1:
        name = ("publish_release" if denied else "list_changes") if n == 0 else "inspect_change"
        args = {} if n == 0 else {"id": json.loads(messages[-1]["content"])["result"][-1]}
        return {"role": "assistant", "content": None, "tool_calls": [
            {"id": f"fixture-{n}", "type": "function",
             "function": {"name": name, "arguments": json.dumps(args)}}
        ]}
    return {"role": "assistant", "content": "Release brief: replay lets readers walk the recorded run without executing tools (replay)."}

def live(payload):
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions",
                                 data=json.dumps(payload).encode(), headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
    with urllib.request.urlopen(req, timeout=45) as resp:
        result = json.load(resp)
    message = result["choices"][0]["message"]
    return {k: message[k] for k in ("role", "content", "tool_calls", "refusal") if k in message}

def run(mode, model="gpt-4o-mini"):
    prompt = (ROOT / "prompt.txt").read_text()
    messages = [{"role": "system", "content": prompt},
                {"role": "user", "content": "Prepare the demo release brief."}]
    records = []
    stop = "step_limit"
    for n in range(4):
        if (ROOT / "HALT").exists():
            stop = "halted"
            break
        payload = {"model": model if mode == "live" else mode, "messages": messages[:],
                   "tools": TOOLS, "parallel_tool_calls": False, "max_completion_tokens": 400}
        out = live(payload) if mode == "live" else fixture(n, mode == "denied-fixture", messages)
        messages.append(out)
        record = {"step": n + 1, "request": payload, "response": out, "decisions": []}
        records.append(record)
        calls = out.get("tool_calls") or []
        if not calls:
            stop = "final_reply" if out.get("content") and not out.get("refusal") else "no_final_reply"
            break
        if len(calls) != 1:
            stop = "unexpected_tool_batch"
            break
        for call in calls:
            function = call["function"]
            try:
                args = json.loads(function["arguments"])
            except (ValueError, TypeError):
                args = None
            decision = ({"status": "denied", "reason": "HALT present"} if (ROOT / "HALT").exists()
                        else gate(function["name"], args))
            record["decisions"].append({"call_id": call["id"], **decision})
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(decision)})
            if decision["status"] == "denied":
                stop = "denied"
                break
        if stop == "denied":
            break
    return {"schema": 1, "mode": mode, "trigger": "manual CLI",
            "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "stop": stop, "steps": records}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["fixture", "denied-fixture", "live"])
    p.add_argument("--model", default="gpt-4o-mini")
    a = p.parse_args()
    print(json.dumps(run(a.mode, a.model), indent=2))
