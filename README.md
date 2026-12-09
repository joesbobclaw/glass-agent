# Glass Agent

A small, inspectable agent loop. One task: prepare a release brief from a
synthetic changelog. The harness records the request, model output, tool
proposal, allow/deny decision, and result. The next step shows the result in the
model's context.

[Read the live trace](trace-live.json) on GitHub, or download and open
[viewer.html](viewer.html). The live trace records a local GPT-4o mini run:
the model listed changes, selected the viewer change to inspect, then wrote a
release brief. The allowed and denied fixture traces are scripted examples.
Playback makes no external calls and never spends model credits.

## Run it
Requires Python 3.9+; no packages to install.

    python3 -m unittest -v
    python3 glass.py fixture
    python3 glass.py denied-fixture
    python3 make_viewer.py

GitHub Actions runs and compares both fixtures on pushes to main or manual
dispatch. It needs no secret and has read-only repository access.

For optional local inference, provide an OpenAI API key via your own environment
and run `python3 glass.py live --model gpt-4o-mini`. This sends only demo inputs
to the model API and may incur charges. It is not enabled in Actions. Review
outputs before sharing. Create an empty local `HALT` file to stop before the
next call or deny a pending tool invocation; this cannot cancel a call in flight.

## Scope
Only two in-memory read tools are allowed. There is no issue-triggered execution,
publishing tool, general shell access, or persistent autonomous worker. The log
is versioned in Git, not signed or independently anchored. Recorded playback
does not regenerate inference. Signed state, remote halt and inference failover
are intentionally deferred.
