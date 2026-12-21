"""commit-scope-guard 单测：观测日志解析、最后编辑会话归因、拦截 / 放行路径。

单测用合成日志文本验证纯函数；集成测在临时 git 仓库里真跑脚本
（经 NEXUSOPS_COMMIT_SCOPE_LOG 指向合成日志、CLAUDE_CODE_SESSION_ID 控制会话身份）。
"""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "commit-scope-guard.py"

_spec = importlib.util.spec_from_file_location("commit_scope_guard", SCRIPT)
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)


def _write_log(path: Path, repo: str) -> None:
    """写一份合成观测日志：aaa 建旧文件、bbb 后改走 a.py、夹噪声行与异仓行。"""
    path.write_text(
        "\n".join(
            [
                f"2026-11-28 10:00:00 | edit-post | aaaaaaaa | {repo} | Edit | {repo}/src/a.py | err=-",
                f"2026-11-28 11:00:00 | edit-post | bbbbbbbb | {repo} | Write | {repo}/src/a.py | err=-",
                f"2026-11-27 09:00:00 | edit-post | aaaaaaaa | /other/repo | Edit | {repo}/src/a.py | err=-",
                f"2026-11-28 12:00:00 | bash-post | aaaaaaaa | {repo} | Bash | irrelevant",
                "malformed line",
                f"2026-11-28 09:00:00 | edit-post | aaaaaaaa | {repo} | Edit | {repo}/src/old.py | err=-",
                "",
            ]
        ),
        encoding="utf-8",
    )


class BuildOwnershipTest(unittest.TestCase):
    """build_ownership：只收本仓 edit-post、同文件取最新、坏行跳过。"""

    def test_last_writer_wins_and_filters(self):
        log = self.enterContext(tempfile.TemporaryDirectory())
        log_path = Path(log) / "events.log"
        _write_log(log_path, "/tmp/x")
        owner = guard.build_ownership([log_path], "/tmp/x")
        self.assertEqual(owner["/tmp/x/src/a.py"], ("2026-11-28 11:00:00", "bbbbbbbb"))
        self.assertEqual(owner["/tmp/x/src/old.py"], ("2026-11-28 09:00:00", "aaaaaaaa"))
        self.assertEqual(len(owner), 2)

    def test_missing_log_is_tolerated(self):
        self.assertEqual(guard.build_ownership([Path("/nonexistent/events.log")], "/tmp/x"), {})


class ForeignFilesTest(unittest.TestCase):
    """foreign_files：异会话文件分组返回，未归因与本会话文件放行。"""

    def setUp(self):
        self.owner = {
            "/tmp/x/src/a.py": ("2026-11-28 11:00:00", "bbbbbbbb"),
            "/tmp/x/src/old.py": ("2026-11-28 09:00:00", "aaaaaaaa"),
        }

    def test_foreign_grouped_by_session(self):
        foreign = guard.foreign_files(["src/a.py", "src/old.py", "src/untracked.py"], self.owner, "/tmp/x", "aaaaaaaa")
        self.assertEqual(foreign, {"bbbbbbbb": [("src/a.py", "2026-11-28 11:00:00")]})

    def test_same_session_passes(self):
        self.assertEqual(guard.foreign_files(["src/a.py"], self.owner, "/tmp/x", "bbbbbbbb"), {})

    def test_attribution_stale_when_rewritten_after_event(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "gen.md"
            f.write_text("x", encoding="utf-8")
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            old = "2020-01-01 00:00:00"
            os.utime(f, (0, 0))
            self.assertFalse(guard._attribution_stale(str(f), now))  # mtime 早于事件：归因有效
            os.utime(f, None)  # mtime 变为现在，晚于旧事件：归因被后续写入覆盖
            self.assertTrue(guard._attribution_stale(str(f), old))


class GuardIntegrationTest(unittest.TestCase):
    """临时 git 仓库里真跑脚本：拦异会话、放行同会话 / 人工 / 未归因 / 显式连带。"""

    def _run(self, cwd: Path, sid: str | None, allow: str | None = None) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        env["NEXUSOPS_COMMIT_SCOPE_LOG"] = str(cwd / "fake-events.log")
        env.pop("NEXUSOPS_ALLOW_CROSS_SESSION", None)
        if allow is not None:
            env["NEXUSOPS_ALLOW_CROSS_SESSION"] = allow
        if sid is None:
            env.pop("CLAUDE_CODE_SESSION_ID", None)
        else:
            env["CLAUDE_CODE_SESSION_ID"] = sid
        return subprocess.run(
            [sys.executable, str(SCRIPT)], cwd=cwd, env=env, capture_output=True, text=True, check=False
        )

    def test_commit_gate_paths(self):
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td).resolve() / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            (repo / "src_a.py").write_text("x", encoding="utf-8")
            (repo / "mine.py").write_text("x", encoding="utf-8")
            (repo / "ghost.py").write_text("x", encoding="utf-8")
            subprocess.run(["git", "add", "src_a.py", "mine.py", "ghost.py"], cwd=repo, check=True)
            fake_log = repo / "fake-events.log"
            sid = "cccccccc-1111-2222-3333-444444444444"
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            fake_log.write_text(
                "\n".join(
                    [
                        f"{now} | edit-post | aaaaaaaa | {repo} | Edit | {repo}/src_a.py | err=-",
                        f"{now} | edit-post | cccccccc | {repo} | Edit | {repo}/mine.py | err=-",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            blocked = self._run(repo, sid)
            self.assertEqual(blocked.returncode, 1, blocked.stderr)
            self.assertIn("src_a.py", blocked.stderr)
            self.assertNotIn("mine.py", blocked.stderr)
            self.assertIn("git restore --staged", blocked.stderr)

            fake_log.write_text(
                f"{now} | edit-post | cccccccc | {repo} | Edit | {repo}/src_a.py | err=-\n",
                encoding="utf-8",
            )
            mine = self._run(repo, sid)
            self.assertEqual(mine.returncode, 0, mine.stderr)

            deliberate = self._run(repo, "dddddddd-1111-2222-3333-444444444444", allow="1")
            self.assertEqual(deliberate.returncode, 0, deliberate.stderr)
            self.assertIn("显式放行", deliberate.stderr)

            # 归因被后续写入覆盖（生成文件场景）：旧会话事件之后文件被 bash/CLI 再生 → 放行
            (repo / "src_a.py").write_text("regenerated", encoding="utf-8")
            stale = self._run(repo, sid)
            self.assertEqual(stale.returncode, 0, stale.stderr)

            human = self._run(repo, None)
            self.assertEqual(human.returncode, 0, human.stderr)


if __name__ == "__main__":
    unittest.main()
