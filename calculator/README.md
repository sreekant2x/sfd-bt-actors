cat > calculator/README.md <<'EOF'
# Calculator smoke test (v1)

Goal: prove the plumbing works before building the real framework.

What it checks:
- The BT library (BTEng) installs and runs.
- A plain Python function (actor) can be wrapped by one adapter into a BT action node.
- The adapter turns a crash into FAILURE; a normal result into SUCCESS.
- A Sequence stops at the first FAILURE.

Tree: Sequence(root) -> add(2, 3) -> div(6, 0)

## Run
    pip install -r calculator/requirements.txt
    python3 calculator/main.py

## Result (tested 2026-12-17, Python 3.12, BTEng 0.4.1)
    add = 5
    div failed: division by zero
    Tree result: NodeStatus.FAILURE

As expected: add succeeds, divide by zero fails, the Sequence stops, the tree returns FAILURE.

## Not covered yet (v2)
- Common Actor interface (start/tick/stop), so the tree never sees the actor's tech
- All four ops (add, sub, mul, div)
- Blackboard to pass results between steps
- A long-running actor that returns RUNNING
EOF