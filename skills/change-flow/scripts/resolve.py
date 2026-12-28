#!/usr/bin/env python3
"""Read Change Flow preferences without launching or modifying anything."""

import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath

MAX_BYTES = 8 * 1024
ROLES = ("plan", "review", "implement", "code_review", "research")
HARNESSES = ("rex", "herdr", "builtin", "headless")
AGENTS = ("codex", "claude", "vibe", "agy")
DEFAULT_HARNESS = ["rex", "herdr", "builtin", "headless"]
# Syntax only; the coordinator checks role, model and tool eligibility at runtime.
EFFORTS = (None, "low", "medium", "high")
PLAN_REVIEW_EFFORTS = EFFORTS + ("xhigh", "max")
MODEL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]*$")
COMMON_KEYS = {"version", "review", "harness", "agents", "roles", "tiers"}


class Invalid(Exception):
    def __init__(self, field):
        self.field = field


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Invalid("object (duplicate key)")
        result[key] = value
    return result


def reject_constant(_value):
    raise Invalid("JSON")


def invalid_unless(condition, field):
    if not condition:
        raise Invalid(field)


def valid_model(value):
    return isinstance(value, str) and MODEL.fullmatch(value) is not None


def valid_history_path(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        return False
    if any(ord(char) < 32 or ord(char) == 127 or 0xD800 <= ord(char) <= 0xDFFF
           for char in value):
        return False
    if value.startswith(("-", "~")):
        return False
    windows = PureWindowsPath(value)
    if PurePosixPath(value).is_absolute() or windows.is_absolute() or windows.drive:
        return False
    parts = value.split("/")
    if parts[-1] == "":
        parts.pop()
    return bool(parts) and all(part not in ("", ".", "..") for part in parts)


def validate_id_list(value, field, allowed):
    invalid_unless(isinstance(value, list) and bool(value), field)
    invalid_unless(all(isinstance(item, str) for item in value), field)
    invalid_unless(len(set(value)) == len(value), field)
    invalid_unless(all(item in allowed for item in value), field)


def validate_review(value):
    invalid_unless(isinstance(value, dict), "review")
    invalid_unless(all(key in {"max_rounds", "follow_up_scope"} for key in value), "review")
    if "max_rounds" in value:
        rounds = value["max_rounds"]
        invalid_unless(
            isinstance(rounds, int) and not isinstance(rounds, bool) and rounds > 0,
            "review.max_rounds",
        )
    if "follow_up_scope" in value:
        invalid_unless(
            value["follow_up_scope"] in ("delta", "full"),
            "review.follow_up_scope",
        )


def validate_roles(value):
    invalid_unless(isinstance(value, dict), "roles")
    invalid_unless(all(role in ROLES for role in value), "roles")
    for role, tuple_value in value.items():
        field = "roles." + role
        invalid_unless(isinstance(tuple_value, dict), field)
        invalid_unless(set(tuple_value) == {"agent", "model", "effort"}, field)
        invalid_unless(tuple_value["agent"] in AGENTS, field + ".agent")
        model = tuple_value["model"]
        invalid_unless(model is None or valid_model(model), field + ".model")
        efforts = PLAN_REVIEW_EFFORTS if role == "review" else EFFORTS
        invalid_unless(tuple_value["effort"] in efforts, field + ".effort")


def validate_tiers(value):
    invalid_unless(isinstance(value, dict), "tiers")
    invalid_unless(all(agent in AGENTS for agent in value), "tiers")
    for agent, models in value.items():
        field = "tiers." + agent
        invalid_unless(isinstance(models, dict), field)
        for model, tier in models.items():
            invalid_unless(valid_model(model), field + ".model")
            invalid_unless(tier in ("low", "mid", "high"), field + ".tier")


def validate_layer(data, project):
    invalid_unless(isinstance(data, dict), "<root>")
    allowed = COMMON_KEYS | ({"history"} if project else set())
    invalid_unless(all(key in allowed for key in data), "<root>")
    invalid_unless("version" in data, "version")
    invalid_unless(
        isinstance(data["version"], int)
        and not isinstance(data["version"], bool)
        and data["version"] == 1,
        "version",
    )
    if "review" in data:
        validate_review(data["review"])
    if "harness" in data:
        validate_id_list(data["harness"], "harness", HARNESSES)
    if "agents" in data:
        validate_id_list(data["agents"], "agents", AGENTS)
    if "roles" in data:
        validate_roles(data["roles"])
    if "tiers" in data:
        validate_tiers(data["tiers"])
    if project and "history" in data:
        history = data["history"]
        invalid_unless(isinstance(history, list), "history")
        invalid_unless(all(valid_history_path(item) for item in history), "history")
        canonical = [item.rstrip("/") for item in history]
        invalid_unless(len(set(canonical)) == len(canonical), "history")


def project_file(root):
    try:
        root = root.resolve(strict=True)
        current = root
        for name in (".change-flow", "project.json"):
            current = current / name
            if current.is_symlink():
                raise Invalid("path")
        resolved = current.resolve(strict=False)
        resolved.relative_to(root)
        return resolved
    except Invalid:
        raise
    except (RuntimeError, ValueError):
        raise Invalid("path")


def validate_history_locations(root, history):
    root = root.resolve(strict=True)
    for item in history:
        try:
            candidate = root / item
            resolved = candidate.resolve(strict=False)
            resolved.relative_to(root)
            if candidate.exists() and not candidate.is_dir():
                raise Invalid("history")
        except Invalid:
            raise
        except (OSError, RuntimeError, ValueError):
            raise Invalid("history")


def read_bytes(path, root=None):
    if root is not None:
        path = project_file(root)
    # Opening a FIFO or device can block, so check the type first.
    invalid_unless(stat.S_ISREG(path.stat().st_mode), "file type")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    invalid_unless(len(data) <= MAX_BYTES, "size")
    return data


def diagnose(label, path, field):
    sys.stderr.write("{} {}: invalid {}; layer ignored\n".format(label, path, field))


def load_layer(label, path, project=False, root=None):
    try:
        text = read_bytes(path, root).decode("utf-8")
        data = json.loads(
            text, object_pairs_hook=unique_object, parse_constant=reject_constant
        )
        validate_layer(data, project)
        if project and root is not None and "history" in data:
            validate_history_locations(root, data["history"])
        return data
    except FileNotFoundError:
        return None
    except Invalid as error:
        diagnose(label, path, error.field)
    except (UnicodeError, ValueError, RecursionError):
        diagnose(label, path, "JSON")
    except OSError:
        diagnose(label, path, "read")
    return None


def user_file():
    xdg = os.environ.get("XDG_CONFIG_HOME", "")
    if xdg and Path(xdg).is_absolute():
        base = Path(xdg)
    else:
        try:
            base = Path.home() / ".config"
        except (KeyError, RuntimeError):
            sys.stderr.write("user: cannot determine home directory; layer ignored\n")
            return None
    return base / "change-flow" / "preferences.json"


def first_field(layers, field, default=None):
    for label in ("user", "project"):
        layer = layers[label]
        if layer is not None and field in layer:
            return layer[field], label
    return default, "default"


def select_role(layers, role):
    for label in ("user", "project"):
        layer = layers[label]
        if layer is None:
            continue
        tuple_value = layer.get("roles", {}).get(role)
        if tuple_value is not None:
            selection = dict(tuple_value)
            if "agents" in layer:
                selection["agents"] = list(layer["agents"])
            return selection, label
        if "agents" in layer:
            return {"agents": list(layer["agents"])}, label
    return None, "default"


def review_settings(layers):
    result = {}
    sources = {}
    for field, default in (("max_rounds", 3), ("follow_up_scope", "delta")):
        value, source = default, "default"
        for label in ("user", "project"):
            layer = layers[label]
            if layer is not None and field in layer.get("review", {}):
                value = layer["review"][field]
                source = label
                break
        result[field] = value
        sources["review." + field] = source
    return result, sources


def merged_tiers(layers):
    result = {}
    sources = {}
    for label in ("project", "user"):
        layer = layers[label]
        if layer is None:
            continue
        for agent, models in layer.get("tiers", {}).items():
            result.setdefault(agent, {}).update(models)
            sources.setdefault(agent, {}).update({model: label for model in models})
    return result, sources


def project_result(root):
    path = root / ".change-flow" / "project.json"
    project = load_layer("project", path, project=True, root=root)
    if project is not None and "history" in project:
        return {"history": project["history"], "sources": {"history": "project"}}
    return {"history": [], "sources": {"history": "default"}}


def select_result(layers, role):
    selection, selection_source = select_role(layers, role)
    review, review_sources = review_settings(layers)
    harness, harness_source = first_field(layers, "harness", DEFAULT_HARNESS)
    tiers, tier_sources = merged_tiers(layers)
    sources = {
        "selection": selection_source,
        "harness": harness_source,
        "tiers": tier_sources,
    }
    sources.update(review_sources)
    return {
        "role": role,
        "selection": selection,
        "review": review,
        "harness": list(harness),
        "tiers": tiers,
        "sources": sources,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    project_parser = commands.add_parser("project")
    project_parser.add_argument("--root", required=True)
    select_parser = commands.add_parser("select")
    select_parser.add_argument("role", choices=ROLES)
    select_parser.add_argument("--root", required=True)
    args = parser.parse_args()
    if not os.path.isdir(args.root):
        parser.error("--root must be an existing directory")
    root = Path(args.root)
    if args.command == "project":
        result = project_result(root)
    else:
        user_path = user_file()
        layers = {
            "user": None if user_path is None else load_layer("user", user_path),
            "project": load_layer(
                "project", root / ".change-flow" / "project.json", project=True, root=root
            ),
        }
        result = select_result(layers, args.role)
    sys.stdout.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
