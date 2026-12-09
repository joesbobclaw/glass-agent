"""Render recorded events into a standalone HTML viewer. No model or tool calls."""
import html
import json
from pathlib import Path

def escape(obj):
    return html.escape(json.dumps(obj, ensure_ascii=False, indent=2))

page = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Glass Agent · Trace viewer</title>
<style>
body{font:17px/1.5 system-ui;background:#f4f4ed;color:#18282e;max-width:800px;margin:3rem auto;padding:0 1rem}
section{border:1px solid #ccd3cf;background:white;padding:1rem;margin:1rem 0;border-radius:.6rem}
pre{background:#edf3f1;padding:1rem;overflow:auto;font-size:.85rem}
summary{cursor:pointer;margin:.6rem 0}h3{margin:.2rem 0} small{color:#49615a}
</style><h1>Glass Agent</h1><p>Recorded playback: this page never calls a model or a tool.</p>''']
for name in ("live", "allowed", "denied"):
    trace = json.loads(Path(f"trace-{name}.json").read_text())
    page.append(f"<h2>{'Live model · recorded locally' if name == 'live' else name.title() + ' fixture'}</h2><small>{html.escape(trace['mode'])} · stop: {html.escape(trace['stop'])}</small>")
    for step in trace["steps"]:
        outcomes = ", ".join(d["status"] for d in step["decisions"]) or "no action"
        page.append(f"<section><h3>Step {int(step['step'])} · {html.escape(outcomes)}</h3>")
        for key, title in [("request", "What the model saw"), ("response", "What the model returned"),
                           ("decisions", "What the harness allowed and what happened")]:
            page.append(f"<details><summary>{title}</summary><pre>{escape(step[key])}</pre></details>")
        page.append("</section>")
page.append("</html>")
Path("viewer.html").write_text("\n".join(page))
