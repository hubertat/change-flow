#!/usr/bin/env python3
"""Compare what each role loads, before (220b900) and in the working tree.

Usage: python3 scripts/measure.py [--json] [--no-tokens]

Token counts need tiktoken (o200k_base); --no-tokens reports bytes only.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "220b900"
ENCODING = "o200k_base"
SKILL = "skills/change-flow/"


def original(path):
    return subprocess.run(
        ["git", "show", f"{BASE}:{path}"], cwd=ROOT, check=True, capture_output=True
    ).stdout.decode("utf-8")


def current(path):
    return (ROOT / path).read_bytes().decode("utf-8")


def sections(text, numbers):
    """Numbered "## N." sections of the old core, headings included."""
    parts = re.split(r"(?m)^(?=## )", text)
    found = {}
    for part in parts:
        match = re.match(r"## (\d+)\. ", part)
        if match:
            found[int(match.group(1))] = part
    return "".join(found[n] for n in numbers)


def bridge(readme):
    blocks = re.findall(r"(?ms)^```markdown\n(.*?)^```$", readme)
    if len(blocks) != 1:
        raise ValueError(f"README must have one markdown fence, found {len(blocks)}")
    return blocks[0]


def frontmatter(text):
    return re.match(r"(?s)\A---\n.*?\n---\n", text).group(0)


# Old routes: ("core", section numbers) or a file path at BASE.
OLD_COMMON = [1, 2, 8]
OLD_ROLE_SECTIONS = {
    "common": [],
    "planner": [3, 4, 5, 6],
    "reviewer": [4, 5],
    "implementer": [6, 7],
    "code_review": [6, 7],
    "research": [3, 4],
    "orchestrator": [3, 5, 6, 9],
}
# Agent-copied templates, counted identically before and after.
TEMPLATES = {
    "planner": ["plan"],
    "reviewer": ["review"],
    "implementer": ["implementation"],
    "orchestrator": ["review"],
}
ORCHESTRATION = "change-flow/orchestration.md"

# New routes, mirroring the role map in SKILL.md.
COMMON = ["record"]
ROUTES = {
    "common": [],
    "planner": ["input", "plan", "review", "approval"],
    "reviewer": ["plan", "review"],
    "implementer": ["approval", "delivery"],
    "code_review": ["approval", "delivery"],
    "research": ["input", "plan"],
    "orchestrator": ["input", "review", "approval", "offer", "agents", "run"],
}
RECOMMENDATION = ["offer", "agents"]
ADAPTERS = ["rex", "herdr", "builtin", "headless"]
CONDITIONAL = {
    "multi-repo": (["multi-repo"], ["scoped-plan"], ["change-flow/multi-repo.md", "change-flow/templates/scoped-plan.md"]),
    "recovery": (["recovery"], [], ["change-flow/recovery.md"]),
    "remote-sessions": (["remote-sessions"], [], ["change-flow/remote-sessions.md"]),
    "preferences": (["preferences"], [], []),
}


def reference(name):
    return f"{SKILL}references/{name}.md"


def template(name):
    return f"{SKILL}assets/templates/{name}.md"


def old_route(role, recommend=False, suggest=False, full=False):
    """A manual recommendation needs core section 9; suggesting orchestration adds its companion."""
    numbers = OLD_ROLE_SECTIONS[role]
    if (recommend or suggest) and 9 not in numbers:
        numbers = numbers + [9]
    core = original("change-flow.md")
    if not full:
        core = sections(core, sorted(OLD_COMMON + numbers))
    texts = [bridge(original("README.md")), core]
    if suggest or role == "orchestrator":
        texts.append(original(ORCHESTRATION))
    texts += [original(f"change-flow/templates/{n}.md") for n in TEMPLATES.get(role, [])]
    return texts


def new_route(role, recommend=False, adapter=None):
    """recommend covers both a manual recommendation and suggesting orchestration."""
    names = COMMON + ROUTES[role]
    if recommend:
        names += [n for n in RECOMMENDATION if n not in names]
    if adapter:
        names.append(adapter)
    paths = [SKILL + "SKILL.md"] + [reference(n) for n in names]
    paths += [template(n) for n in TEMPLATES.get(role, [])]
    return [bridge(current("README.md"))] + [current(p) for p in paths]


def resolver_output(example):
    """Resolver stdout with no settings, or with the README-style example."""
    with tempfile.TemporaryDirectory() as tmp:
        if example:
            settings = Path(tmp, "change-flow", "preferences.json")
            settings.parent.mkdir()
            settings.write_text(json.dumps(example), encoding="utf-8")
        run = subprocess.run(
            [sys.executable, "-I", str(ROOT / SKILL / "scripts/resolve.py"), "select", "review", "--root", tmp],
            env={**os.environ, "XDG_CONFIG_HOME": tmp},
            check=True,
            capture_output=True,
        )
        output = run.stdout.decode("utf-8")
        return output.replace(os.path.realpath(tmp), "<tmp>").replace(tmp, "<tmp>")


EXAMPLE = {
    "version": 1,
    "review": {"max_rounds": 3, "follow_up_scope": "delta"},
    "harness": ["rex", "herdr", "builtin"],
    "agents": ["codex", "claude"],
    "roles": {"review": {"agent": "claude", "model": "fable", "effort": "medium"}},
}


def rows():
    """(name, old texts or None, new texts or None)."""
    yield "discovery (frontmatter)", None, [frontmatter(current(SKILL + "SKILL.md"))]
    yield "bridge", [bridge(original("README.md"))], [bridge(current("README.md"))]
    for role in ROUTES:
        yield f"{role}, selected", old_route(role), new_route(role)
        yield f"{role}, old full file", old_route(role, full=True), new_route(role)
    for role in ("common", "planner"):
        new = new_route(role, recommend=True)
        yield f"{role} + manual recommendation", old_route(role, recommend=True), new
        yield f"{role} + suggest orchestration", old_route(role, suggest=True), new
    for adapter in ADAPTERS:
        yield f"orchestrator + {adapter}", old_route("orchestrator"), new_route("orchestrator", adapter=adapter)
    core = [SKILL + "SKILL.md"] + [reference(n) for n in ("record", "input", "plan", "review", "approval", "delivery")]
    # The old core holds the orchestration policy, which now lives in offer.md.
    yield "full core", [original("change-flow.md")], [current(p) for p in core + [reference("offer")]]
    yield (
        "full core + orchestration (old) / offer, agents, run, rex (new)",
        [original("change-flow.md"), original(ORCHESTRATION)],
        [current(p) for p in core] + [current(reference(n)) for n in ("offer", "agents", "run", "rex")],
    )
    for name, (references, templates, old) in CONDITIONAL.items():
        yield (
            f"conditional: {name}",
            [original(p) for p in old] or None,
            [current(reference(n)) for n in references] + [current(template(n)) for n in templates],
        )
    for name in ("input", "plan", "review", "implementation", "scoped-plan"):
        yield f"template: {name}", [original(f"change-flow/templates/{name}.md")], [current(template(name))]
    yield "resolver output, no settings", None, [resolver_output(None)]
    yield "resolver output, example settings", None, [resolver_output(EXAMPLE)]


def measure(texts, encoder):
    if texts is None:
        return None
    result = {"bytes": sum(len(t.encode("utf-8")) for t in texts)}
    if encoder:
        result["tokens"] = sum(len(encoder.encode(t, disallowed_special=())) for t in texts)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--no-tokens", action="store_true")
    args = parser.parse_args(argv)
    encoder = None
    if not args.no_tokens:
        try:
            import tiktoken

            encoder = tiktoken.get_encoding(ENCODING)
        except Exception as error:  # not installed, or encoding not downloadable
            sys.exit(f"tiktoken {ENCODING} unavailable ({type(error).__name__}); use --no-tokens for bytes only")

    results = [{"route": n, "old": measure(a, encoder), "new": measure(b, encoder)} for n, a, b in rows()]
    if args.json:
        print(json.dumps({"base": BASE, "encoding": encoder and ENCODING, "routes": results}, indent=2))
        return
    units = ["bytes"] + (["tokens"] if encoder else [])
    print(f"Baseline {BASE}; tokenizer {ENCODING if encoder else 'not used'}.\n")
    print("| Route | " + " | ".join(f"{u} old | {u} new | change" for u in units) + " |")
    print("| --- |" + " --- |" * (3 * len(units)))
    for row in results:
        cells = [row["route"]]
        for unit in units:
            old, new = ((row[k] or {}).get(unit) for k in ("old", "new"))
            change = f"{(new - old) / old:+.0%}" if old and new is not None else "-"
            cells += ["-" if old is None else str(old), "-" if new is None else str(new), change]
        print("| " + " | ".join(cells) + " |")
    print(
        "\nRole routes include the bridge, entry, references and templates an agent copies."
        "\nOrchestrator routes assume agent selection and execution; only rows naming an"
        "\nadapter include one."
        "\nNot measured, variable: change records and input, briefs, project instructions,"
        "\nexternal skills (rex, herdr) and tool help. Resolver source is never loaded;"
        "\nits output depends on local settings."
    )


if __name__ == "__main__":
    main()
