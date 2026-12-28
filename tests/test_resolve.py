import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills" / "change-flow" / "scripts" / "resolve.py"
DEFAULT_HARNESS = ["rex", "herdr", "builtin", "headless"]


class ResolveTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "worktree"
        self.home = self.base / "home"
        self.xdg = self.base / "xdg"
        self.root.mkdir()
        self.home.mkdir()
        self.env = os.environ.copy()
        self.env.update(
            HOME=str(self.home),
            USERPROFILE=str(self.home),
            XDG_CONFIG_HOME=str(self.xdg),
        )

    @property
    def user_path(self):
        return self.xdg / "change-flow" / "preferences.json"

    @property
    def project_path(self):
        return self.root / ".change-flow" / "project.json"

    def write_json(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")

    def write_user(self, value):
        self.write_json(self.user_path, value)

    def write_project(self, value):
        self.write_json(self.project_path, value)

    def remove(self, path):
        try:
            path.unlink()
        except FileNotFoundError:
            pass

    def run_resolve(self, *args, env=None):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), *map(str, args)],
            cwd=self.base,
            env=env or self.env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
        )

    def ok(self, *args, env=None):
        result = self.run_resolve(*args, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        try:
            return json.loads(result.stdout), result
        except json.JSONDecodeError:
            self.fail("invalid JSON stdout: {!r}; stderr: {!r}".format(result.stdout, result.stderr))

    def default_select(self, role="review"):
        return {
            "role": role,
            "selection": None,
            "review": {"max_rounds": 3, "follow_up_scope": "delta"},
            "harness": DEFAULT_HARNESS,
            "tiers": {},
            "sources": {
                "selection": "default",
                "review.max_rounds": "default",
                "review.follow_up_scope": "default",
                "harness": "default",
                "tiers": {},
            },
        }

    def test_missing_files_are_normal_and_create_nothing(self):
        project, project_run = self.ok("project", "--root", self.root)
        self.assertEqual(project, {"history": [], "sources": {"history": "default"}})
        self.assertEqual(project_run.stderr, "")
        selected, select_run = self.ok("select", "review", "--root", self.root)
        self.assertEqual(selected, self.default_select())
        self.assertEqual(select_run.stderr, "")
        self.assertFalse(self.user_path.exists())
        self.assertFalse(self.project_path.exists())

    def test_exact_compact_output(self):
        _, result = self.ok("select", "review", "--root", self.root)
        expected = json.dumps(self.default_select(), sort_keys=True, separators=(",", ":")) + "\n"
        self.assertEqual(result.stdout, expected)

    def test_xdg_location_and_fallback(self):
        cases = (
            ("absolute", str(self.xdg), self.user_path),
            ("empty", "", self.home / ".config/change-flow/preferences.json"),
            ("relative", "relative-config", self.home / ".config/change-flow/preferences.json"),
        )
        for name, xdg, expected_path in cases:
            with self.subTest(name=name):
                env = self.env.copy()
                env["XDG_CONFIG_HOME"] = xdg
                self.write_json(expected_path, {"version": 1, "agents": ["vibe"]})
                selected, _ = self.ok("select", "plan", "--root", self.root, env=env)
                self.assertEqual(selected["selection"], {"agents": ["vibe"]})
                self.assertEqual(selected["sources"]["selection"], "user")
                expected_path.unlink()

    def test_project_reads_only_selected_root_and_no_user_file(self):
        self.user_path.parent.mkdir(parents=True)
        self.user_path.write_text("not json", encoding="utf-8")
        self.write_project({"version": 1, "history": ["docs/plans/"]})
        other = self.base / "other"
        self.write_json(other / ".change-flow/project.json", {"version": 1, "history": ["other"]})
        project, result = self.ok("project", "--root", self.root)
        self.assertEqual(project, {"history": ["docs/plans/"], "sources": {"history": "project"}})
        self.assertEqual(result.stderr, "")

    def test_independent_review_and_harness_precedence(self):
        self.write_user({"version": 1, "review": {"max_rounds": 5}, "harness": ["builtin"]})
        self.write_project({
            "version": 1,
            "review": {"max_rounds": 9, "follow_up_scope": "full"},
            "harness": ["rex"],
        })
        selected, _ = self.ok("select", "review", "--root", self.root)
        self.assertEqual(selected["review"], {"max_rounds": 5, "follow_up_scope": "full"})
        self.assertEqual(selected["sources"]["review.max_rounds"], "user")
        self.assertEqual(selected["sources"]["review.follow_up_scope"], "project")
        self.assertEqual(selected["harness"], ["builtin"])
        self.assertEqual(selected["sources"]["harness"], "user")

    def test_role_selection_precedence_table(self):
        tuple_user = {"agent": "codex", "model": "user-model", "effort": "high"}
        tuple_project = {"agent": "claude", "model": "project-model", "effort": "medium"}
        cases = (
            ("user tuple beats user list and project",
             {"roles": {"review": tuple_user}, "agents": ["vibe"]},
             {"roles": {"review": tuple_project}},
             {**tuple_user, "agents": ["vibe"]}, "user"),
            ("user list beats project tuple", {"agents": ["codex"]},
             {"roles": {"review": tuple_project}}, {"agents": ["codex"]}, "user"),
            ("project tuple when user has no candidate", {"roles": {"plan": tuple_user}},
             {"roles": {"review": tuple_project}}, tuple_project, "project"),
            ("project list", None, {"agents": ["vibe", "agy"]},
             {"agents": ["vibe", "agy"]}, "project"),
            ("default", None, None, None, "default"),
        )
        for name, user, project, selection, source in cases:
            with self.subTest(name=name):
                self.remove(self.user_path)
                self.remove(self.project_path)
                if user is not None:
                    self.write_user({"version": 1, **user})
                if project is not None:
                    self.write_project({"version": 1, **project})
                selected, _ = self.ok("select", "review", "--root", self.root)
                self.assertEqual(selected["selection"], selection)
                self.assertEqual(selected["sources"]["selection"], source)
                if isinstance(selection, dict) and "agent" not in selection:
                    self.assertNotIn("model", selection)
                    self.assertNotIn("effort", selection)

    def test_tuple_keeps_only_same_layer_agents_for_fallback(self):
        choice = {"agent": "codex", "model": "model", "effort": "high"}
        listed = {**choice, "agents": ["vibe", "codex"]}
        with_list = {"roles": {"review": choice}, "agents": ["vibe", "codex"]}
        without_list = {"roles": {"review": choice}}
        other = {"agents": ["agy"]}
        cases = (
            ("user list", with_list, other, listed, "user"),
            ("project list", None, with_list, listed, "project"),
            ("user without list", without_list, other, choice, "user"),
            ("project without list", {"tiers": {}}, without_list, choice, "project"),
        )
        for name, user, project, selection, source in cases:
            with self.subTest(name=name):
                self.remove(self.user_path)
                if user is not None:
                    self.write_user({"version": 1, **user})
                self.write_project({"version": 1, **project})
                selected, _ = self.ok("select", "review", "--root", self.root)
                self.assertEqual(selected["selection"], selection)
                self.assertEqual(selected["sources"]["selection"], source)

    def test_unknown_home_skips_only_the_user_layer(self):
        code = (
            "import pathlib, runpy, sys\n"
            "def home(cls): raise RuntimeError('do-not-echo-home')\n"
            "pathlib.Path.home = classmethod(home)\n"
            "sys.argv = sys.argv[1:]\n"
            "runpy.run_path(sys.argv[0], run_name='__main__')\n"
        )
        self.write_user({"version": 1, "agents": ["codex"]})
        self.write_project({"version": 1, "agents": ["claude"]})
        cases = (("", "claude", True), ("relative", "claude", True),
                 (str(self.xdg), "codex", False))
        for xdg, agent, diagnosed in cases:
            with self.subTest(xdg=xdg):
                result = subprocess.run(
                    [sys.executable, "-I", "-c", code, str(SCRIPT),
                     "select", "review", "--root", str(self.root)],
                    cwd=self.base, env={**self.env, "XDG_CONFIG_HOME": xdg},
                    capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)["selection"], {"agents": [agent]})
                self.assertEqual("home directory" in result.stderr, diagnosed)
                self.assertNotIn("do-not-echo-home", result.stderr)

    def test_tiers_merge_per_model_with_user_precedence(self):
        self.write_user({"version": 1, "tiers": {"codex": {"shared": "low", "user": "mid"}}})
        self.write_project({"version": 1, "tiers": {
            "codex": {"shared": "high", "project": "high"},
            "claude": {"other": "mid"},
        }})
        selected, _ = self.ok("select", "implement", "--root", self.root)
        self.assertEqual(selected["tiers"], {"codex": {
            "shared": "low", "user": "mid", "project": "high",
        }, "claude": {"other": "mid"}})
        self.assertEqual(selected["sources"]["tiers"], {"codex": {
            "shared": "user", "user": "user", "project": "project",
        }, "claude": {"other": "project"}})

    def test_invalid_layer_table(self):
        secret = "do-not-echo-7f3a"
        cases = (
            ("missing version", {}, "version"),
            ("boolean version", {"version": True}, "version"),
            ("unknown root key", {"version": 1, secret: secret}, "<root>"),
            ("bad rounds", {"version": 1, "review": {"max_rounds": True}}, "review.max_rounds"),
            ("bad scope", {"version": 1, "review": {"follow_up_scope": secret}}, "review.follow_up_scope"),
            ("empty harness", {"version": 1, "harness": []}, "harness"),
            ("duplicate agent", {"version": 1, "agents": ["codex", "codex"]}, "agents"),
            ("unknown agent", {"version": 1, "agents": [secret]}, "agents"),
            ("unknown role", {"version": 1, "roles": {secret: {}}}, "roles"),
            ("incomplete tuple", {"version": 1, "roles": {"review": {"agent": "codex"}}}, "roles.review"),
            ("option model", {"version": 1, "roles": {"review": {
                "agent": "codex", "model": "--help", "effort": "high"}}}, "roles.review.model"),
            ("review-only effort", {"version": 1, "roles": {"implement": {
                "agent": "codex", "model": "model", "effort": "xhigh"}}}, "roles.implement.effort"),
            ("bad tier", {"version": 1, "tiers": {"codex": {"model": secret}}}, "tiers.codex.tier"),
            ("user history", {"version": 1, "history": [secret]}, "<root>"),
        )
        for name, value, field in cases:
            with self.subTest(name=name):
                self.write_user(value)
                selected, result = self.ok("select", "review", "--root", self.root)
                self.assertEqual(selected, self.default_select())
                self.assertIn(field, result.stderr)
                self.assertNotIn(secret, result.stdout + result.stderr)

    def test_effort_values_by_role(self):
        for role in ("plan", "review", "implement", "code_review", "research"):
            for effort in (None, "low", "medium", "high", "xhigh", "max", "ultra"):
                with self.subTest(role=role, effort=effort):
                    choice = {"agent": "codex", "model": "model", "effort": effort}
                    self.write_user({"version": 1, "roles": {role: choice}})
                    selected, result = self.ok("select", role, "--root", self.root)
                    valid = effort in (None, "low", "medium", "high") or (
                        role == "review" and effort in ("xhigh", "max"))
                    self.assertEqual(selected["selection"], choice if valid else None)
                    self.assertEqual(result.stderr == "", valid)

    def test_runtime_eligibility_keeps_other_settings(self):
        choice = {"agent": "codex", "model": "model", "effort": "high"}
        self.write_user({
            "version": 1,
            "review": {"max_rounds": 2},
            "harness": ["builtin"],
            "roles": {"implement": choice},
            "tiers": {"codex": {"model": "high"}},
        })
        selected, result = self.ok("select", "implement", "--root", self.root)
        self.assertEqual(selected["selection"], choice)
        self.assertEqual(selected["review"]["max_rounds"], 2)
        self.assertEqual(selected["harness"], ["builtin"])
        self.assertEqual(selected["tiers"], {"codex": {"model": "high"}})
        self.assertEqual(result.stderr, "")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFOs unavailable")
    def test_fifo_settings_are_rejected_without_blocking(self):
        for path in (self.user_path, self.project_path):
            path.parent.mkdir(parents=True)
            os.mkfifo(path)
        selected, result = self.ok("select", "review", "--root", self.root)
        self.assertEqual(selected, self.default_select())
        self.assertEqual(result.stderr.count("invalid file type"), 2)
        project, result = self.ok("project", "--root", self.root)
        self.assertEqual(project["history"], [])
        self.assertIn("invalid file type", result.stderr)

    def test_directory_settings_are_rejected(self):
        self.user_path.mkdir(parents=True)
        selected, result = self.ok("select", "review", "--root", self.root)
        self.assertEqual(selected, self.default_select())
        self.assertIn("invalid file type", result.stderr)

    def test_duplicate_malformed_utf8_and_oversize_layers(self):
        secret = "do-not-echo-91b2"
        cases = (
            ("duplicate known", b'{"version":1,"version":1}', "object (duplicate key)"),
            ("duplicate unknown",
             ('{"version":1,"' + secret + '":"one","' + secret + '":"two"}').encode(),
             "object (duplicate key)"),
            ("malformed", ('{"version":1,"x":"' + secret + '"').encode(), "JSON"),
            ("nonfinite", b'{"version":1,"review":{"max_rounds":NaN}}', "JSON"),
            ("utf8", b'{"version":1,"x":"\xff' + secret.encode() + b'"}', "JSON"),
            ("oversize", b'{"version":1,"x":"' + secret.encode() + b'"}' + b" " * 8192, "size"),
        )
        for name, raw, field in cases:
            with self.subTest(name=name):
                self.user_path.parent.mkdir(parents=True, exist_ok=True)
                self.user_path.write_bytes(raw)
                selected, result = self.ok("select", "review", "--root", self.root)
                self.assertEqual(selected, self.default_select())
                self.assertIn(field, result.stderr)
                self.assertNotIn(secret, result.stdout + result.stderr)

    def test_exact_size_limit(self):
        raw = b'{"version":1,"agents":["codex"]}'
        self.user_path.parent.mkdir(parents=True)
        self.user_path.write_bytes(raw + b" " * (8192 - len(raw)))
        selected, result = self.ok("select", "review", "--root", self.root)
        self.assertEqual(selected["selection"], {"agents": ["codex"]})
        self.assertEqual(result.stderr, "")
        self.user_path.write_bytes(raw + b" " * (8193 - len(raw)))
        selected, result = self.ok("select", "review", "--root", self.root)
        self.assertEqual(selected, self.default_select())
        self.assertIn("size", result.stderr)

    def test_invalid_history_table(self):
        bad_values = ("", ".", "..", "../outside", "/absolute", "docs//plans",
                      "docs/./plans", "docs\\plans", "C:/outside", "C:outside",
                      "-option", "~/home", "docs/\nplans", "docs/:stream")
        for value in bad_values:
            with self.subTest(value=value):
                self.write_project({"version": 1, "history": [value]})
                project, result = self.ok("project", "--root", self.root)
                self.assertEqual(project, {"history": [], "sources": {"history": "default"}})
                self.assertIn("history", result.stderr)

    def test_history_value_is_not_echoed(self):
        secret = "../do-not-echo-history-4c81"
        self.write_project({"version": 1, "history": [secret]})
        _, result = self.ok("project", "--root", self.root)
        self.assertNotIn(secret, result.stdout + result.stderr)

    def test_invalid_project_does_not_hide_valid_user_or_leak(self):
        secret_key = "unknown-secret-key-62cd"
        secret_value = "unknown-secret-value-62cd"
        self.write_user({"version": 1, "agents": ["codex"]})
        cases = (
            {"version": 1, secret_key: secret_value, "history": ["docs"]},
            {"version": 1, "review": {secret_key: secret_value}},
        )
        for value in cases:
            with self.subTest(value=value):
                self.write_project(value)
                selected, result = self.ok("select", "review", "--root", self.root)
                self.assertEqual(selected["selection"], {"agents": ["codex"]})
                self.assertNotIn(secret_key, result.stdout + result.stderr)
                self.assertNotIn(secret_value, result.stdout + result.stderr)

    def test_invalid_user_does_not_hide_valid_project(self):
        self.user_path.parent.mkdir(parents=True)
        self.user_path.write_text("not json", encoding="utf-8")
        self.write_project({"version": 1, "agents": ["claude"], "review": {"follow_up_scope": "full"}})
        selected, result = self.ok("select", "review", "--root", self.root)
        self.assertEqual(selected["selection"], {"agents": ["claude"]})
        self.assertEqual(selected["review"]["follow_up_scope"], "full")
        self.assertIn("user", result.stderr)

    def test_project_symlink_escape_is_rejected_without_target_leak(self):
        secret = "outside-secret-31af"
        outside = self.base / "outside"
        self.write_json(outside / "project.json", {"version": 1, "history": [secret]})
        try:
            self.project_path.parent.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            self.skipTest("directory symlinks unavailable: {}".format(error))
        project, result = self.ok("project", "--root", self.root)
        self.assertEqual(project, {"history": [], "sources": {"history": "default"}})
        self.assertIn("path", result.stderr)
        self.assertNotIn(secret, result.stdout + result.stderr)
        self.assertNotIn(str(outside), result.stderr)

    def test_project_file_symlink_escape_is_rejected(self):
        outside = self.base / "outside.json"
        self.write_json(outside, {"version": 1, "history": ["outside"]})
        self.project_path.parent.mkdir(parents=True)
        try:
            self.project_path.symlink_to(outside)
        except (OSError, NotImplementedError) as error:
            self.skipTest("file symlinks unavailable: {}".format(error))
        project, result = self.ok("project", "--root", self.root)
        self.assertEqual(project["history"], [])
        self.assertIn("path", result.stderr)
        self.assertNotIn(str(outside), result.stderr)

    def test_history_symlink_escape_is_rejected(self):
        outside = self.base / "outside-history"
        outside.mkdir()
        link = self.root / "linked-history"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            self.skipTest("directory symlinks unavailable: {}".format(error))
        self.write_project({"version": 1, "history": ["linked-history"]})
        project, result = self.ok("project", "--root", self.root)
        self.assertEqual(project, {"history": [], "sources": {"history": "default"}})
        self.assertIn("history", result.stderr)
        self.assertNotIn(str(outside), result.stderr)

    def test_isolated_mode_ignores_pythonpath_and_config_cannot_launch(self):
        marker = self.base / "launched"
        module = self.base / "modules"
        module.mkdir()
        (module / "json.py").write_text("from pathlib import Path\nPath({!r}).touch()\n".format(str(marker)))
        env = self.env.copy()
        env["PYTHONPATH"] = str(module)
        self.write_user({"version": 1, "roles": {"review": {
            "agent": "codex", "model": "$(touch {})".format(marker), "effort": "high",
        }}})
        selected, result = self.ok("select", "review", "--root", self.root, env=env)
        self.assertEqual(selected, self.default_select())
        self.assertIn("roles.review.model", result.stderr)
        self.assertFalse(marker.exists())

    def test_missing_or_non_directory_root_is_a_usage_error(self):
        file_root = self.base / "file"
        file_root.write_text("", encoding="utf-8")
        for root in (self.base / "missing", file_root, ""):
            for command in (("project",), ("select", "review")):
                with self.subTest(root=root, command=command):
                    result = self.run_resolve(*command, "--root", root)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn("--root", result.stderr)

    def test_usage_errors(self):
        for args in (("select", "unknown", "--root", self.root),
                     ("project",), ("unknown", "--root", self.root)):
            with self.subTest(args=args):
                result = self.run_resolve(*args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
