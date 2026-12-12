def resolve_inside(root,relative):
    from pathlib import Path
    base=Path(root).resolve(strict=True);r=Path(relative)
    if r.is_absolute():raise PermissionError("absolute path")
    target=(base/r).resolve()
    if not target.is_relative_to(base):raise PermissionError("outside root")
    return target
