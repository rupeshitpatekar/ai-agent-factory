"""Install one kit without replacing existing project files."""
import argparse
from pathlib import Path

from render import CLIENTS, KITS


def install(kit, target):
    target = target.resolve()
    additions = []
    conflicts = []
    for source in sorted(kit.rglob("*")):
        relative = source.relative_to(kit)
        dest = target / relative
        if any((target / part).is_symlink() for part in [relative, *relative.parents]):
            conflicts.append(relative)
        elif source.is_dir():
            if dest.exists() and not dest.is_dir():
                conflicts.append(relative)
        elif not dest.exists():
            additions.append((source, dest))
        elif not dest.is_file() or dest.read_bytes() != source.read_bytes():
            conflicts.append(relative)
    if conflicts:
        raise SystemExit("Existing paths require manual merge. No files copied.\n" + "\n".join(map(str, conflicts)))
    for source, dest in additions:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(source.read_bytes())
    print(f"Installed {len(additions)} files in {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", choices=["kiro", *CLIENTS])
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    install(KITS / args.kit, args.project)
