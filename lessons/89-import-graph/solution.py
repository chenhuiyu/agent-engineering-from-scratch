def imports(source):
    import ast
    out=set()
    for n in ast.walk(ast.parse(source)):
        if isinstance(n,ast.Import):out.update(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):out.add("."*n.level+(n.module or ""))
    return out
