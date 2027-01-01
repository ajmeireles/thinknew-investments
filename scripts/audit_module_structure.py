"""Report internal imports, dependency cycles and identical nontrivial function bodies."""
import ast
from collections import defaultdict
from pathlib import Path
import importlib.util

root = Path("src")
modules = {}
for path in sorted(root.rglob("*.py")):
    parts = path.relative_to(root).with_suffix("").parts
    name = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
    modules[name] = (path, ast.parse(path.read_text(encoding="utf-8")))
edges = defaultdict(set)
bodies = defaultdict(list)
for name, (path, tree) in modules.items():
    package = name if path.name == "__init__.py" else name.rpartition(".")[0]
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Import):
            targets = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                base = importlib.util.resolve_name("." * node.level + base, package)
            targets = [base, *(base + "." + alias.name for alias in node.names)]
        for target in targets:
            if target in modules and target != name:
                edges[name].add(target)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                body = body[1:]
            if len(body) >= 3:
                key = ast.dump(ast.Module(body=body, type_ignores=[]), include_attributes=False)
                bodies[key].append(f"{path}:{node.lineno}:{node.name}")
print(f"Modules: {len(modules)}")
for name in sorted(modules):
    print(f"{name}: {', '.join(sorted(edges[name])) or '-'}")
cycles = set()
def visit(name, path):
    if name in path:
        cycle = path[path.index(name):]
        cycles.add(min(tuple(cycle[i:] + cycle[:i]) for i in range(len(cycle))))
        return
    for target in sorted(edges[name]):
        visit(target, path + [name])
for name in sorted(modules):
    visit(name, [])
print(f"Static import cycles: {len(cycles)}")
for cycle in sorted(cycles):
    print(" -> ".join((*cycle, cycle[0])))
duplicates = [locations for locations in bodies.values() if len(locations) > 1]
print(f"Identical function body groups (>=3 statements): {len(duplicates)}")
for locations in duplicates:
    print(" | ".join(locations))
print("Scope: static imports and exact AST bodies only; not runtime reachability or semantic duplication.")
