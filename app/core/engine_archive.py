from __future__ import annotations

import shutil
import tarfile
from pathlib import Path

from app.i18n import _


def extract_engine(tar: tarfile.TarFile, dest: Path) -> None:
    base = dest.resolve()
    files = {}
    aliases = {}
    for member in tar:
        path = (base / member.name).resolve()
        if path == base and member.isdir():
            continue
        if base not in path.parents or path in files or path in aliases:
            raise ValueError(_("Unsafe path in engine archive: {name}").format(name=member.name))
        if member.isdir():
            continue
        if member.isfile():
            files[path] = member
        elif member.issym() and path.suffix == ".dylib":
            target = (path.parent / member.linkname).resolve()
            if target.parent != path.parent or target.suffix != ".dylib":
                raise ValueError(_("Unsafe path in engine archive: {name}").format(name=member.name))
            aliases[path] = target
        else:
            raise ValueError(_("Unsafe path in engine archive: {name}").format(name=member.name))

    # Versioned dylib aliases in release archives become ordinary local files.
    for path, target in aliases.items():
        seen = {path}
        while target in aliases and target not in seen:
            seen.add(target)
            target = aliases[target]
        if target not in files:
            raise ValueError(_("Unsafe path in engine archive: {name}").format(name=path.name))
        files[path] = files[target]

    for path, member in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tar.extractfile(member) as source, path.open("xb") as output:
            shutil.copyfileobj(source, output)
