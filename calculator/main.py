from bteng import NodeStatus, TreeBuilder, TreeExecutor

def add(x, y): return x + y
def div(x, y): return x / y
def diff(x, y): return x - y
def mult(x, y): return x * y

def adapt(name, fn, *args):          # the ONE adapter
    def calculation_run():
        try:
            print(name, "=", fn(*args)); return NodeStatus.SUCCESS
        except Exception as e:
            print(name, "failed:", e); return NodeStatus.FAILURE
    return calculation_run

tree = (TreeBuilder().tree_id("Calculator").sequence("root")
        .action("add", adapt("add", add, 2, -3))
        .action("diff", adapt("diff", diff, 5, 2))
        .action("mult", adapt("mult", mult, 0, 4))
        .action("div", adapt("div", div, 6, 0))     # div with 0 will cause ZeroDivisionError = Failure 
        .end().build())

ex = TreeExecutor(); ex.set_tree(tree)
print("Tree result:", ex.tick_until_result(max_ticks=10))