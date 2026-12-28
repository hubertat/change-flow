#!/bin/sh
# Install, replace or remove the change-flow skill for the current user.
command -v python3 >/dev/null 2>&1 || { echo "install: python3 is required" >&2; exit 1; }
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 1
exec python3 -I - "$script_dir" "$@" <<'PY'
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import uuid
from pathlib import Path

NAME = "change-flow"
MANIFEST = ".change-flow-install.json"
TARGETS = {"codex": ("CODEX_HOME", ".codex"), "claude": ("CLAUDE_CONFIG_DIR", ".claude")}


class Refused(Exception):
    pass


def is_cache(path, mode):
    """True only for what Python or Finder generates; a matching name is not enough."""
    if path.name == ".DS_Store":
        if not stat.S_ISREG(mode):
            return False
        with path.open("rb") as handle:
            return handle.read(8) == b"\0\0\0\1Bud1"
    if path.name != "__pycache__" or not stat.S_ISDIR(mode):
        return False
    for entry in path.iterdir():
        match = re.fullmatch(r"(.+)\.(cpython|pypy)[\w-]*(\.opt-\d)?\.pyc", entry.name)
        if not (match and stat.S_ISREG(entry.lstat().st_mode)):
            return False
        if not (path.parent / f"{match.group(1)}.py").is_file():
            return False
    return True


def snapshot(root):
    """Map each path under root to a content hash; directories map to ''."""
    found = {}

    def walk(directory):
        for path in sorted(directory.iterdir()):
            relative = path.relative_to(root).as_posix()
            mode = path.lstat().st_mode
            if relative == MANIFEST or is_cache(path, mode):
                continue
            if stat.S_ISDIR(mode):
                found[relative + "/"] = ""
                walk(path)
            elif stat.S_ISREG(mode):
                found[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
            else:
                raise Refused(f"symlink or special file: {path}")

    walk(root)
    return found


def release_of(source):
    skill = source / "SKILL.md"
    if source.is_symlink() or skill.is_symlink() or not skill.is_file():
        raise Refused(f"no skill bundle at {source}")
    match = re.search(r"^Release: (\d+\.\d+\.\d+)[ \t]*$", skill.read_text("utf-8"), re.M)
    if not match:
        raise Refused(f"no 'Release: X.Y.Z' line in {skill}")
    return match.group(1)


def destination(target):
    variable, default = TARGETS[target]
    base = os.environ.get(variable)
    base = Path(base) if base else Path.home() / default
    if not base.is_absolute():
        raise Refused(f"{variable} and HOME must give an absolute path")
    skills = base / "skills"
    if skills.is_symlink():
        raise Refused(f"{skills} is a symlink; left untouched")
    return skills / NAME


def installed(dest):
    """Return the manifest of an unmodified managed copy, or None if absent."""
    if dest.is_symlink():
        raise Refused(f"{dest} is a symlink; left untouched")
    if not dest.exists():
        return None
    marker = dest / MANIFEST
    try:
        if marker.is_symlink() or not marker.is_file():
            raise ValueError
        manifest = json.loads(marker.read_text("utf-8"))
        if manifest["name"] != NAME or not isinstance(manifest["files"], dict):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        raise Refused(f"{dest} is not managed by this installer; move it aside first")
    if snapshot(dest) != manifest["files"]:
        raise Refused(f"{dest} was modified; move it aside to keep your edits")
    return manifest


def scratch(dest, label):
    return dest.with_name(f".{NAME}-{label}-{uuid.uuid4().hex}")


def install(source, dest, files, release):
    dest.parent.mkdir(parents=True, exist_ok=True)
    staging, backup = scratch(dest, "new"), scratch(dest, "old")
    try:
        staging.mkdir()
        for relative in sorted(files):
            if relative.endswith("/"):
                (staging / relative).mkdir()
            else:
                shutil.copyfile(source / relative, staging / relative)
        manifest = {"name": NAME, "release": release, "files": files}
        (staging / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", "utf-8")
        if snapshot(staging) != files:
            raise Refused("the source changed while copying; try again")
        if dest.exists():
            dest.rename(backup)
        try:
            staging.rename(dest)
        except OSError:
            if backup.exists():
                backup.rename(dest)
            raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    shutil.rmtree(backup, ignore_errors=True)


def main():
    script_dir = Path(sys.argv[1])
    parser = argparse.ArgumentParser(prog="install.sh", allow_abbrev=False)
    parser.add_argument("--target", required=True, choices=sorted(TARGETS))
    parser.add_argument("--dry-run", action="store_true", help="check and report only")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--replace", action="store_true", help="replace an unmodified managed copy")
    action.add_argument("--remove", action="store_true", help="remove an unmodified managed copy")
    args = parser.parse_args(sys.argv[2:])
    prefix = "dry run: would " if args.dry_run else ""

    dest = destination(args.target)
    current = installed(dest)

    if args.remove:
        if current is None:
            print(f"nothing to remove at {dest}")
            return
        if not args.dry_run:
            trash = scratch(dest, "old")
            dest.rename(trash)
            shutil.rmtree(trash)
        print(f"{prefix}remove {dest}")
        return

    source = script_dir.parent / "skills" / NAME
    release = release_of(source)
    files = snapshot(source)
    if current is not None:
        if current["files"] == files:
            print(f"release {release} already installed at {dest}")
            return
        if not args.replace:
            raise Refused(f"a different copy is installed at {dest}; use --replace")
    if not args.dry_run:
        install(source, dest, files, release)
    print(f"{prefix}install release {release} at {dest}")


try:
    main()
except (Refused, OSError, UnicodeError) as error:
    sys.exit(f"install: {error}")
PY
