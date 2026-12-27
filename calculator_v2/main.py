"""Calculator v2 - one file.

Computes ((2 + 3) * 4 - 5) / d with a behavior tree.
d = 3 -> SUCCESS.  d = 0 -> FAILURE (divide by zero stops the Sequence).
"""
from enum import Enum

from bteng import Blackboard, NodeStatus, SequenceNode, StatefulActionNode, Tree, TreeExecutor
from bteng.core.tree import TreeMetadata


# ---------- 1. Common Actor interface (knows nothing about bteng) ----------
class Status(Enum):
    RUNNING = 1
    SUCCESS = 2
    FAILURE = 3


class Actor:
    def __init__(self, name, fn, steps=1):
        self.name = name
        self.fn = fn          # the actual work, e.g. lambda x, y: x + y
        self.steps = steps    # ticks needed; >1 means it returns RUNNING first
        self.result = None
        self.error = None

    def start(self, x, y):
        self.inputs = (x, y)
        self.left = self.steps
        return self.tick()

    def tick(self):
        self.left -= 1
        if self.left > 0:
            print(f"  {self.name}: working...")
            return Status.RUNNING
        try:
            self.result = self.fn(*self.inputs)
            return Status.SUCCESS
        except Exception as e:
            self.error = e
            return Status.FAILURE

    def stop(self):
        self.left = 0


# ---------- 2. The 4 actors ----------
add = Actor("add", lambda x, y: x + y)
sub = Actor("sub", lambda x, y: x - y)
mul = Actor("mul", lambda x, y: x * y, steps=3)   # slow one -> RUNNING
div = Actor("div", lambda x, y: x / y)


# ---------- 3. Adapter: Actor -> bteng node ----------
TO_BT = {Status.RUNNING: NodeStatus.RUNNING,
         Status.SUCCESS: NodeStatus.SUCCESS,
         Status.FAILURE: NodeStatus.FAILURE}


class ActorNode(StatefulActionNode):
    def __init__(self, actor, inputs, output, bb):
        super().__init__(actor.name)
        self.actor, self.inputs, self.output, self.bb = actor, inputs, output, bb

    def read(self):   # "sum" -> value from blackboard, 4 -> 4
        return [self.bb.get(v) if isinstance(v, str) else v for v in self.inputs]

    def done(self, status):
        if status == Status.SUCCESS:
            self.bb.set(self.output, self.actor.result)
            print(f"{self.actor.name}{tuple(self.read())} = {self.actor.result}")
        if status == Status.FAILURE:
            print(f"{self.actor.name}{tuple(self.read())} FAILED: {self.actor.error}")
        return TO_BT[status]

    def on_start(self):   return self.done(self.actor.start(*self.read()))
    def on_running(self): return self.done(self.actor.tick())
    def on_halted(self):  self.actor.stop()


# ---------- 4. Tree: Sequence of the 4 steps ----------
def run(d):
    print(f"\n=== ((2 + 3) * 4 - 5) / {d} ===")
    bb = Blackboard(scope_name="calculator")
    root = SequenceNode("root", children=[
        ActorNode(add, [2, 3], "sum", bb),
        ActorNode(mul, ["sum", 4], "prod", bb),
        ActorNode(sub, ["prod", 5], "diff", bb),
        ActorNode(div, ["diff", d], "answer", bb),
    ])
    ex = TreeExecutor()
    ex.set_tree(Tree(TreeMetadata(id="Calculator"), root, bb))
    print("Tree result:", ex.tick_until_result(max_ticks=20).name)
    print("Blackboard:", bb.snapshot())


run(3)
run(0)