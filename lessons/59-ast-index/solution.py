def symbols(source):
    import ast
    out=[]
    class Visitor(ast.NodeVisitor):
        def __init__(self):self.scope=[]
        def scoped(self,node):
            self.scope.append(node.name)
            out.append((".".join(self.scope),node.lineno,node.end_lineno))
            self.generic_visit(node)
            self.scope.pop()
        visit_ClassDef=scoped
        visit_FunctionDef=scoped
        visit_AsyncFunctionDef=scoped
    Visitor().visit(ast.parse(source))
    return out
