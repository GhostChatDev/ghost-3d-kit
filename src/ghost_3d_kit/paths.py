"""Safe relative paths: no traversal, no absolute paths, no symlink escapes."""

from __future__ import annotations

from pathlib import Path, PurePosixPath


def is_safe_relpath(rel: object) -> bool:
    if not isinstance(rel, str) or not rel or len(rel) > 255:
        return False
    if "\\" in rel or ":" in rel or "\x00" in rel or rel.startswith("/"):
        return False
    parts = PurePosixPath(rel).parts
    return bool(parts) and all(p not in ("", ".", "..") for p in parts) and rel == "/".join(parts)


def resolve_inside(base: Path, rel: str) -> Path:
    """Return base/rel if it is a safe path with no symlink anywhere below base.

    Raises ValueError with a reason otherwise. The file itself need not exist.
    """
    if not is_safe_relpath(rel):
        raise ValueError(f"unsafe path {rel!r} (must be relative, no '..', no backslashes)")
    base_resolved = base.resolve()
    current = base
    for part in PurePosixPath(rel).parts:
        current = current / part
        if current.is_symlink():
            raise ValueError(f"path {rel!r} goes through a symlink ({part!r})")
    target = (base / rel).resolve()
    try:
        target.relative_to(base_resolved)
    except ValueError:
        raise ValueError(f"path {rel!r} escapes the run folder") from None
    return base / rel
