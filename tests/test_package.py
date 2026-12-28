"""Package structure, links, templates, header parsing and measurement routes."""

import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "change-flow"
TEMPLATES = SKILL / "assets" / "templates"

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("measure", ROOT / "scripts" / "measure.py")
measure = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(measure)

REFERENCES = (
    "record input plan review approval delivery offer run rex herdr builtin headless "
    "agents multi-repo recovery remote-sessions preferences"
).split()
TEMPLATE_NAMES = "input plan review implementation scoped-plan".split()
HEADER = ["Status", "Revision", "Approved", "Related", "Blocked on", "Planner"]


def read(path):
    return path.read_text(encoding="utf-8")


def prose(text):
    """Text without fenced blocks and inline code."""
    text = re.sub(r"(?ms)^[ \t>]*(```|~~~).*?^[ \t>]*\1[ \t]*$", "", text)
    return re.sub(r"`[^`\n]*`", "", text)


def links(path):
    return re.findall(r"\]\(\s*<?([^)\s>]+)", prose(read(path)))


def slugs(path):
    body = re.sub(r"(?ms)^```.*?^```", "", read(path))
    return {
        re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        for heading in re.findall(r"(?m)^#{1,6} +(.+?)\s*$", body)
    }


def markdown():
    return sorted(SKILL.rglob("*.md"))


class PackageTest(unittest.TestCase):
    def test_tree_is_exactly_the_planned_files(self):
        expected = {"SKILL.md", "scripts/resolve.py"}
        expected |= {f"references/{n}.md" for n in REFERENCES}
        expected |= {f"assets/templates/{n}.md" for n in TEMPLATE_NAMES}
        actual = {
            p.relative_to(SKILL).as_posix()
            for p in SKILL.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"
        }
        self.assertEqual(expected, actual)

    def test_frontmatter_and_release(self):
        text = read(SKILL / "SKILL.md")
        head = measure.frontmatter(text)
        self.assertRegex(head, r"(?m)^name: change-flow$")
        self.assertRegex(head, r"(?m)^description: \S")
        self.assertRegex(text, r"(?m)^Release: 2\.0\.0$")

    def test_relative_links_and_anchors_resolve(self):
        for source in markdown() + [ROOT / "README.md"]:
            for link in links(source):
                if re.match(r"[a-z]+:", link):
                    continue
                name, _, anchor = link.partition("#")
                target = (source.parent / name).resolve() if name else source
                with self.subTest(source=source.name, link=link):
                    self.assertTrue(target.exists())
                    if SKILL in source.parents:
                        self.assertIn(SKILL.resolve(), target.resolve().parents)
                    if anchor and target.suffix == ".md":
                        self.assertIn(anchor, slugs(target))

    def test_entry_links_every_reference_directly(self):
        entry = {link.partition("#")[0] for link in links(SKILL / "SKILL.md")}
        for name in REFERENCES:
            with self.subTest(name):
                self.assertIn(f"references/{name}.md", entry)

    def test_every_template_is_referenced(self):
        text = "".join(read(p) for p in markdown() if TEMPLATES not in p.parents)
        for name in TEMPLATE_NAMES:
            with self.subTest(name):
                self.assertIn(f"{name}.md", text)

    def test_no_legacy_cross_references(self):
        for path in markdown():
            with self.subTest(path.name):
                text = read(path)
                self.assertNotIn("§", text)
                self.assertNotIn("change-flow.md", text)
                self.assertNotRegex(text, r"\b[Ss]ections? \d")

    def test_bridge_is_the_single_readme_fence(self):
        bridge = measure.bridge(read(ROOT / "README.md"))
        self.assertIn("change-flow", bridge)
        self.assertIn("input.md", bridge)

    def test_readme_settings_are_accepted_by_the_resolver(self):
        examples = re.findall(r"(?ms)^```json\n(.*?)^```$", read(ROOT / "README.md"))
        self.assertEqual(2, len(examples))
        for text in examples:
            with self.subTest(text=text), tempfile.TemporaryDirectory() as tmp:
                if '"history"' in text:
                    settings, command = Path(tmp, ".change-flow", "project.json"), ["project"]
                else:
                    settings, command = Path(tmp, "change-flow", "preferences.json"), ["select", "review"]
                settings.parent.mkdir()
                settings.write_text(text, encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, "-I", str(SKILL / "scripts" / "resolve.py"), *command, "--root", tmp],
                    env={**os.environ, "XDG_CONFIG_HOME": tmp},
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertEqual("", result.stderr)


class TemplateTest(unittest.TestCase):
    def test_plan_header(self):
        lines = read(TEMPLATES / "plan.md").splitlines()
        self.assertTrue(lines[0].startswith("# CHG-"))
        self.assertEqual(HEADER, [line.split(":", 1)[0] for line in lines[1:7]])

    def test_header_example_is_retained(self):
        text = read(SKILL / "references" / "record.md")
        pattern = r"(?m)^# CHG-\d+ .*\n" + "".join(rf"{label}: .+\n" for label in HEADER)
        self.assertRegex(text, pattern)

    def test_header_grep_finds_one_line_per_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("CHG-001-a", "CHG-002-b"):
                folder = Path(tmp, "changes", name)
                folder.mkdir(parents=True)
                (folder / "plan.md").write_text(read(TEMPLATES / "plan.md"), encoding="utf-8")
            plans = sorted(Path(tmp, "changes").glob("*/plan.md"))
            for label in ("Status", "Blocked on"):
                with self.subTest(label):
                    found = [re.findall(rf"(?m)^{label}: (.*)$", read(p)) for p in plans]
                    expected = "Draft" if label == "Status" else "None"
                    self.assertEqual([[expected], [expected]], found)

    def test_only_the_plan_carries_status(self):
        for name in TEMPLATE_NAMES:
            if name != "plan":
                with self.subTest(name):
                    self.assertNotRegex(read(TEMPLATES / f"{name}.md"), r"(?m)^Status:")


class MeasureTest(unittest.TestCase):
    def test_routes_are_complete(self):
        used = set(measure.COMMON + measure.RECOMMENDATION + measure.ADAPTERS)
        templates = {"input"}  # offered to humans, never loaded by an agent
        for references in measure.ROUTES.values():
            used.update(references)
        for names in measure.TEMPLATES.values():
            templates.update(names)
        for references, names, _ in measure.CONDITIONAL.values():
            used.update(references)
            templates.update(names)
        self.assertEqual(set(REFERENCES), used)
        self.assertEqual(set(TEMPLATE_NAMES), templates)

    def test_routes_match_the_entry_role_map(self):
        rows = {
            "Planner": "planner",
            "Reviewer": "reviewer",
            "Implementer": "implementer",
            "Code reviewer": "code_review",
            "Researcher": "research",
            "Orchestrator": "orchestrator",
        }
        entry = read(SKILL / "SKILL.md")
        for label, role in rows.items():
            with self.subTest(role):
                cell = re.search(rf"(?m)^\| {label}(?: \([^)]*\))? \| (.*) \|$", entry).group(1)
                linked = set(re.findall(r"references/([\w-]+)\.md", cell)) - set(measure.ADAPTERS)
                expected = set(measure.ROUTES[role])
                if role == "orchestrator":
                    expected -= {"agents"}  # loaded by the "before or when" table
                self.assertEqual(expected, linked)

    def test_old_recommendation_and_suggestion_differ(self):
        try:
            companion = measure.original(measure.ORCHESTRATION)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest(f"Git history for {measure.BASE} is unavailable")
        for role in ("common", "planner"):
            with self.subTest(role):
                manual = measure.old_route(role, recommend=True)
                suggest = measure.old_route(role, suggest=True)
                self.assertNotIn(companion, manual)
                self.assertIn("## 9. ", manual[1])
                self.assertCountEqual(manual + [companion], suggest)

    def test_section_selection(self):
        text = "intro\n## 1. A\none\n```\n# x\n```\n## 2. B\ntwo\n## Other\n"
        self.assertEqual("## 1. A\none\n```\n# x\n```\n", measure.sections(text, [1]))
        self.assertEqual("## 2. B\ntwo\n", measure.sections(text, [2]))

    def test_bridge_requires_one_fence(self):
        fence = "```markdown\nrule\n```\n"
        self.assertEqual("rule\n", measure.bridge(fence))
        for text in ("", fence + fence):
            with self.assertRaises(ValueError):
                measure.bridge(text)

    def test_baseline_matches_the_plan(self):
        try:
            core = measure.original("change-flow.md")
            orchestration = measure.original(measure.ORCHESTRATION)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest(f"Git history for {measure.BASE} is unavailable")
        size = lambda text: len(text.encode("utf-8"))
        self.assertEqual(32250, size(core))
        self.assertEqual(22011, size(orchestration))
        for expected, numbers in ((8649, [1, 2, 8]), (16016, [1, 2, 4, 5, 8]), (20435, [1, 2, 3, 4, 5, 6, 8])):
            with self.subTest(numbers=numbers):
                self.assertEqual(expected, size(measure.sections(core, numbers)))

    def test_every_route_measures(self):
        try:
            measure.original("README.md")
        except (OSError, subprocess.CalledProcessError):
            self.skipTest(f"Git history for {measure.BASE} is unavailable")
        for name, old, new in measure.rows():
            with self.subTest(name):
                self.assertGreater(measure.measure(new, None)["bytes"], 0)
                if old is not None:
                    self.assertGreater(measure.measure(old, None)["bytes"], 0)


if __name__ == "__main__":
    unittest.main()
