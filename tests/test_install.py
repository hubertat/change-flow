import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
MANIFEST = ".change-flow-install.json"


class InstallTest(unittest.TestCase):
    """Runs a copy of the installer against a fixture bundle in an isolated home."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "home dir"
        self.home.mkdir()
        repo = self.root / "repo"
        self.script = repo / "scripts" / "install.sh"
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(REPO / "scripts" / "install.sh", self.script)
        self.source = repo / "skills" / "change-flow"
        (self.source / "references").mkdir(parents=True)
        self.write_release("2.0.0")
        (self.source / "references" / "run.md").write_text("run\n")
        self.dest = self.home / ".codex" / "skills" / "change-flow"

    def write_release(self, release):
        (self.source / "SKILL.md").write_text(
            f"---\nname: change-flow\n---\n\nRelease: {release}\n"
        )

    def run_install(self, *args, target="codex", env=None):
        return subprocess.run(
            ["sh", str(self.script), "--target", target, *args],
            env={"PATH": os.environ["PATH"], "HOME": str(self.home), **(env or {})},
            cwd=self.root,
            capture_output=True,
            text=True,
        )

    def ok(self, *args, **kwargs):
        result = self.run_install(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def refused(self, *args, **kwargs):
        result = self.run_install(*args, **kwargs)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        return result.stderr

    def tree(self):
        return {
            str(p.relative_to(self.home)): p.read_bytes() if p.is_file() else None
            for p in self.home.rglob("*")
        }

    def test_default_locations(self):
        for target in ("codex", "claude"):
            self.ok(target=target)
            skill = self.home / f".{target}" / "skills" / "change-flow"
            self.assertIn("Release: 2.0.0", (skill / "SKILL.md").read_text())
            self.assertTrue((skill / "references" / "run.md").is_file())
            self.assertEqual(os.listdir(skill.parent), ["change-flow"])

    def test_configured_locations(self):
        for target, variable in (("codex", "CODEX_HOME"), ("claude", "CLAUDE_CONFIG_DIR")):
            base = self.root / target
            self.ok(target=target, env={variable: str(base)})
            self.assertTrue((base / "skills" / "change-flow" / "SKILL.md").is_file())
        self.assertEqual(self.tree(), {})
        self.ok(env={"CODEX_HOME": ""})
        self.assertTrue(self.dest.is_dir())
        self.refused(env={"CODEX_HOME": "relative"})
        self.assertFalse((self.root / "relative").exists())

    def test_dry_run_writes_nothing(self):
        self.assertIn("would install", self.ok("--dry-run"))
        self.assertEqual(self.tree(), {})
        self.ok()
        before = self.tree()
        self.assertIn("would remove", self.ok("--remove", "--dry-run"))
        self.write_release("2.0.1")
        self.assertIn("would install", self.ok("--replace", "--dry-run"))
        self.assertEqual(self.tree(), before)

    def test_upgrade_needs_replace(self):
        self.ok()
        self.assertIn("already installed", self.ok())
        self.write_release("2.0.1")
        (self.source / "references" / "run.md").unlink()
        self.assertIn("--replace", self.refused())
        self.ok("--replace")
        self.assertIn("2.0.1", (self.dest / "SKILL.md").read_text())
        self.assertFalse((self.dest / "references" / "run.md").exists())
        self.assertEqual(os.listdir(self.dest.parent), ["change-flow"])

    def test_remove_keeps_neighbours_preferences_and_records(self):
        kept = [
            self.home / ".config" / "change-flow" / "preferences.json",
            self.home / ".codex" / "skills" / "other" / "SKILL.md",
            self.home / "project" / "changes" / "CHG-001" / "plan.md",
        ]
        for path in kept:
            path.parent.mkdir(parents=True)
            path.write_text("keep")
        self.ok()
        self.ok("--remove")
        self.assertFalse(self.dest.exists())
        self.assertEqual([p.read_text() for p in kept], ["keep"] * 3)
        self.assertIn("nothing to remove", self.ok("--remove"))

    def assert_protected(self):
        before = self.tree()
        for args in ((), ("--replace",), ("--remove",), ("--replace", "--dry-run")):
            self.refused(*args)
        self.assertEqual(self.tree(), before)

    def test_unmanaged_copy_is_protected(self):
        self.dest.mkdir(parents=True)
        (self.dest / "SKILL.md").write_text("mine")
        self.assert_protected()
        for manifest in ("not json", "[]", '{"name": "other", "files": {}}'):
            (self.dest / MANIFEST).write_text(manifest)
            self.assert_protected()

    def test_modified_copy_is_protected(self):
        changes = {
            "edit": lambda: (self.dest / "SKILL.md").write_text("edited"),
            "add": lambda: (self.dest / "notes.md").write_text("mine"),
            "delete": lambda: (self.dest / "references" / "run.md").unlink(),
            "empty directory": lambda: (self.dest / "mine").mkdir(),
        }
        for name, change in changes.items():
            with self.subTest(name):
                shutil.rmtree(self.dest, ignore_errors=True)
                self.ok()
                change()
                self.assert_protected()

    def test_generated_caches_are_not_a_modification(self):
        (self.source / "tool.py").write_text("pass\n")
        self.ok()
        (self.dest / ".DS_Store").write_bytes(b"\0\0\0\1Bud1finder")
        cache = self.dest / "__pycache__"
        cache.mkdir()
        (cache / "tool.cpython-312.pyc").write_bytes(b"compiled")
        (cache / "tool.cpython-312.opt-1.pyc").write_bytes(b"compiled")
        self.ok("--remove")
        self.assertFalse(self.dest.exists())

    def test_cache_names_do_not_hide_user_content(self):
        def put(relative):
            path = self.dest / relative
            path.parent.mkdir(exist_ok=True)
            path.write_text("mine")

        changes = {
            "text .DS_Store": lambda: put(".DS_Store"),
            ".DS_Store directory": lambda: put(".DS_Store/notes.md"),
            "__pycache__ file": lambda: put("__pycache__"),
            "note in cache": lambda: put("__pycache__/notes.md"),
            "pyc without source": lambda: put("__pycache__/mine.cpython-312.pyc"),
            "cache symlink": lambda: (self.dest / "__pycache__").symlink_to(self.root),
        }
        for name, change in changes.items():
            with self.subTest(name):
                shutil.rmtree(self.dest, ignore_errors=True)
                self.ok()
                change()
                self.assert_protected()

    def test_symlinked_skills_directory_is_refused(self):
        outside = self.root / "outside"
        outside.mkdir()
        skills = self.dest.parent
        skills.parent.mkdir()
        skills.symlink_to(outside, target_is_directory=True)
        self.assert_protected()
        self.assertEqual(os.listdir(outside), [])

        skills.unlink()
        self.ok()
        skills.rename(outside / "skills")
        skills.symlink_to(outside / "skills", target_is_directory=True)
        self.assert_protected()
        self.assertTrue((outside / "skills" / "change-flow" / "SKILL.md").is_file())

    def test_script_runs_directly(self):
        script = REPO / "scripts" / "install.sh"
        self.assertTrue(os.access(script, os.X_OK))
        result = subprocess.run(
            [str(script), "--target", "codex", "--dry-run"],
            env={"PATH": os.environ["PATH"], "HOME": str(self.home)},
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_destination_symlink_is_not_followed(self):
        self.ok(env={"CODEX_HOME": str(self.root / "elsewhere")})
        managed = self.root / "elsewhere" / "skills" / "change-flow"
        self.dest.parent.mkdir(parents=True)
        self.dest.symlink_to(managed, target_is_directory=True)
        self.assert_protected()
        self.assertTrue((managed / "SKILL.md").is_file())
        self.dest.unlink()
        self.dest.symlink_to(self.root / "missing")
        self.assert_protected()

    def test_symlink_inside_installed_copy_is_protected(self):
        outside = self.root / "outside"
        outside.write_text("run\n")
        self.ok()
        installed = self.dest / "references" / "run.md"
        installed.unlink()
        installed.symlink_to(outside)
        self.assert_protected()
        self.assertEqual(outside.read_text(), "run\n")

    def test_bad_source_installs_nothing(self):
        link = self.source / "link"
        link.symlink_to(self.root)
        self.refused()
        link.unlink()
        (self.source / "SKILL.md").write_text("no release\n")
        self.refused()
        (self.source / "SKILL.md").unlink()
        self.refused()
        self.assertEqual(self.tree(), {})

    def test_argument_errors(self):
        self.refused(target="other")
        self.refused("--replace", "--remove")
        self.refused("--rem")
        self.assertEqual(self.tree(), {})

    def git(self, *args, cwd=None):
        isolated = ["user.name=t", "user.email=t@example.invalid", "commit.gpgsign=false",
                    "tag.gpgsign=false", f"core.hooksPath={os.devnull}"]
        result = subprocess.run(
            ["git", *(part for setting in isolated for part in ("-c", setting)), *args],
            cwd=cwd or self.source.parents[1],
            env={"PATH": os.environ["PATH"], "HOME": str(self.home),
                 "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull},
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def commit(self, cwd=None):
        self.git("init", "-q", cwd=cwd)
        self.git("add", "-A", cwd=cwd)
        self.git("commit", "-qm", "fixture", cwd=cwd)

    def installed_source(self, *args):
        result = self.run_install(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((self.dest / MANIFEST).read_text())
        return manifest["source"], result.stderr

    def test_standalone_bundle_ignores_enclosing_repository(self):
        self.commit(cwd=self.root)
        source, warnings = self.installed_source()
        self.assertEqual(source, {"revision": None, "tag": None, "dirty": None})
        self.assertEqual(warnings, "")

    def test_source_revision_tag_and_dirty_flag(self):
        self.commit()
        head = self.git("rev-parse", "HEAD")
        source, warnings = self.installed_source()
        self.assertEqual(source, {"revision": head, "tag": None, "dirty": False})
        self.assertIn("not tagged v2.0.0", warnings)
        self.assertNotIn("uncommitted", warnings)

        self.git("tag", "v1.0.0")
        self.git("tag", "v2.0.0")
        self.assertIn("already installed", self.ok())
        source, warnings = self.installed_source("--replace")
        self.assertEqual(source, {"revision": head, "tag": "v2.0.0", "dirty": False})
        self.assertEqual(warnings, "")

        (self.source / "references" / "run.md").write_text("edited\n")
        source, warnings = self.installed_source("--replace")
        self.assertEqual(source, {"revision": head, "tag": "v2.0.0", "dirty": True})
        self.assertIn("uncommitted", warnings)

    def test_only_copied_files_make_the_source_dirty(self):
        repo = self.source.parents[1]
        (repo / ".gitignore").write_text("*.pyc\nlocal.md\n")
        (self.source / "tool.py").write_text("pass\n")
        self.commit()
        (repo / "notes.md").write_text("outside the skill\n")
        cache = self.source / "__pycache__"
        cache.mkdir()
        (cache / "tool.cpython-312.pyc").write_bytes(b"compiled")
        self.assertFalse(self.installed_source()[0]["dirty"])
        for name in ("untracked.md", "local.md"):
            with self.subTest(name):
                (self.source / name).write_text("copied\n")
                self.assertTrue(self.installed_source("--replace")[0]["dirty"])
                (self.source / name).unlink()

    def test_unreadable_checkout_still_installs(self):
        (self.source.parents[1] / ".git").write_text("gitdir: missing\n")
        source, warnings = self.installed_source()
        self.assertIsNone(source["revision"])
        self.assertIn("cannot read the source revision", warnings)

    def test_executable_flag_is_preserved(self):
        tool = self.source / "tool.sh"
        tool.write_text("true\n")
        tool.chmod(0o755)
        self.ok()
        installed = self.dest / "tool.sh"
        self.assertTrue(os.access(installed, os.X_OK))
        self.assertFalse(os.access(self.dest / "SKILL.md", os.X_OK))
        installed.chmod(0o644)
        self.assert_protected()

    def load_installer(self):
        text = (REPO / "scripts" / "install.sh").read_text("utf-8")
        module = {"__name__": "installer"}
        exec(text.split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0], module)
        return module

    def test_failed_cleanup_names_the_leftover(self):
        module = self.load_installer()
        files = module["snapshot"](self.source)

        def install(wanted):
            module["install"](self.source, self.dest, wanted, "2.0.0", {})

        def assert_named(label, errors):
            left = list(self.dest.parent.glob(f".change-flow-{label}-*"))
            self.assertTrue(any(str(p) in errors.getvalue() for p in left), errors.getvalue())

        stuck = mock.patch.object(module["shutil"], "rmtree", side_effect=OSError("busy"))
        with stuck, contextlib.redirect_stderr(io.StringIO()) as errors:
            install(files)
            install(files)  # replaces, so the backup cannot be deleted
        assert_named("old", errors)

        with stuck, contextlib.redirect_stderr(io.StringIO()) as errors:
            with self.assertRaises(FileNotFoundError):
                install(dict(files, missing="0"))
        assert_named("new", errors)

        argv = ["-", str(self.script.parent), "--target", "codex", "--remove"]
        home = mock.patch.dict(os.environ, {"CODEX_HOME": str(self.home / ".codex")})
        with stuck, home, mock.patch.object(module["sys"], "argv", argv):
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                with contextlib.redirect_stdout(io.StringIO()):
                    module["main"]()
        self.assertFalse(self.dest.exists())
        assert_named("old", errors)

    def test_repository_bundle(self):
        self.script = REPO / "scripts" / "install.sh"
        for target in ("codex", "claude"):
            self.assertIn("release 2.0.0", self.ok(target=target))
            skill = self.home / f".{target}" / "skills" / "change-flow"
            self.assertIn("\nname: change-flow\n", (skill / "SKILL.md").read_text("utf-8"))
            self.ok("--remove", target=target)


class ShellExampleTest(unittest.TestCase):
    def test_reference_shell_blocks_parse(self):
        for name in ("herdr", "remote-sessions", "headless"):
            path = REPO / "skills" / "change-flow" / "references" / f"{name}.md"
            blocks = re.findall(r"(?ms)^```sh\n(.*?)^```$", path.read_text("utf-8"))
            self.assertTrue(blocks, name)
            for block in blocks:
                nested = re.findall(r"(?s)sh -c '(.*?)'", block)
                for script in [block, *nested]:
                    with self.subTest(name, script=script):
                        self.assertNotRegex(script, r"<[a-z][\w -]*>")
                        result = subprocess.run(
                            ["sh", "-n"], input=script, capture_output=True, text=True
                        )
                        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
