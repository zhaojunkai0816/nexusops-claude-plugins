"""scaffold.py 的单元测试（stdlib unittest，零第三方依赖）。

运行：python3 -m unittest discover -s plugins/project/scripts/tests -v
"""

from __future__ import annotations

import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scaffold.py"
spec = importlib.util.spec_from_file_location("scaffold", SCRIPT)
scaffold = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(scaffold)


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def make_project_template(root: Path) -> Path:
    _write(
        root / "template.yaml",
        """schema: 1
version: 0.1.0
kind: project
vars:
  project_name:
    required: true
  group_id:
    required: false
    default: com.nexusops
derived:
  artifact_id: "{{project_name}}"
  module_prefix: "strip_suffix:project_name:service|backend"
  java_package: "{{group_id}}.{{module_prefix}}"
  package_path: "path:java_package"
  image_name: "{{project_name}}"
  db_name: "snake:project_name"
  class_prefix: "pascal:project_name"
stacks:
  java:
    baseline: baseline.yaml
    parts:
      backend:
        path: files
        target: "{{project_name}}-backend"
        managed: false
        smoke:
          - ["python3", "-c", "print('ok')"]
""",
    )
    _write(root / "baseline.yaml", "spring_boot_version: 4.1.2\njava_major: 25\n")
    _write(
        root / "files" / "pom.xml",
        "<artifactId>{{artifact_id}}</artifactId>\n<version>{{spring_boot_version}}</version>\n",
    )
    _write(
        root / "files" / "{{module_prefix}}-common" / "pom.xml", "<artifactId>{{module_prefix}}-common</artifactId>\n"
    )
    _write(
        root / "files" / "src" / "main" / "java" / "{{package_path}}" / "App.java",
        "package {{java_package}};\npublic class {{class_prefix}}Application {}\n",
    )
    return root


def make_collection_template(root: Path) -> Path:
    _write(
        root / "template.yaml",
        """schema: 1
version: 0.1.0
kind: collection
vars:
  project_name:
    required: true
  app_name:
    required: false
    derive: "snake:project_name"
  java_major:
    required: false
    default: "25"
items:
  docker-java:
    path: docker/files
    target: "deploy"
    managed: true
    smoke:
      - ["python3", "-c", "print('ok')"]
""",
    )
    _write(root / "docker" / "files" / "Dockerfile", "FROM eclipse-temurin:{{java_major}}-jre\n")
    _write(root / "docker" / "files" / "deploy" / "app.env", "APP={{app_name}}\n")
    return root


class ScaffoldRenderTest(unittest.TestCase):
    """项目模板渲染：部件选择 / 变量替换 / manifest 与 dry-run 行为。"""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="scaffold-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.template = make_project_template(self.tmp / "tpl")
        self.out = self.tmp / "out"

    def render(self, *extra: str) -> int:
        return scaffold.main(
            [
                "render",
                "--source",
                str(self.template),
                "--stack",
                "java",
                "--parts",
                "backend",
                "--project-name",
                "order-service",
                "--out",
                str(self.out),
                *extra,
            ]
        )

    def test_render_project(self) -> None:
        self.assertEqual(0, self.render())
        base = self.out / "order-service-backend"
        self.assertTrue((base / "pom.xml").is_file())
        self.assertIn("<artifactId>order-service</artifactId>", (base / "pom.xml").read_text())
        self.assertIn("4.1.2", (base / "pom.xml").read_text())
        self.assertTrue((base / "order-common" / "pom.xml").is_file())
        app = base / "src" / "main" / "java" / "com" / "nexusops" / "order" / "App.java"
        self.assertTrue(app.is_file())
        self.assertIn("package com.nexusops.order;", app.read_text())
        self.assertIn("OrderServiceApplication", app.read_text())
        manifest = json.loads((self.out / ".scaffold.json").read_text())
        self.assertIn("order-service-backend/pom.xml", manifest["files"])
        self.assertEqual("java:backend", manifest["files"]["order-service-backend/pom.xml"]["item"])

    def test_dry_run_does_not_write(self) -> None:
        self.assertEqual(0, self.render("--dry-run"))
        self.assertFalse(self.out.exists())

    def test_missing_required_var(self) -> None:
        code = scaffold.main(
            [
                "render",
                "--source",
                str(self.template),
                "--stack",
                "java",
                "--parts",
                "backend",
                "--out",
                str(self.out),
            ]
        )
        self.assertEqual(2, code)

    def test_unknown_var_rejected(self) -> None:
        code = self.render("--set", "nope=1")
        self.assertEqual(2, code)

    def test_invalid_module_prefix(self) -> None:
        code = self.render("--module-prefix", "Order-Service")
        self.assertEqual(2, code)

    def test_non_empty_out_rejected(self) -> None:
        self.out.mkdir(parents=True)
        _write(self.out / "keep.txt", "x")
        self.assertEqual(2, self.render())

    def test_residual_placeholder_rejected(self) -> None:
        _write(self.template / "files" / "bad.txt", "{{undeclared_var}}\n")
        self.assertEqual(2, self.render())

    def test_manifest_records_template_version(self) -> None:
        self.assertEqual(0, self.render())
        manifest = json.loads((self.out / ".scaffold.json").read_text())
        self.assertEqual("0.1.0", manifest["sources"]["project"]["version"])

    def test_missing_template_version_rejected(self) -> None:
        meta_path = self.template / "template.yaml"
        meta = scaffold._load_yaml(meta_path)
        meta.pop("version")
        meta_path.write_text(scaffold.yaml.safe_dump(meta), encoding="utf-8")
        self.assertEqual(3, self.render())

    def test_invalid_template_version_rejected(self) -> None:
        meta_path = self.template / "template.yaml"
        meta = scaffold._load_yaml(meta_path)
        meta["version"] = "v1"
        meta_path.write_text(scaffold.yaml.safe_dump(meta), encoding="utf-8")
        self.assertEqual(3, self.render())

    def test_junk_files_not_rendered(self) -> None:
        _write(self.template / "files" / "__pycache__" / "x.pyc", "junk")
        _write(self.template / "files" / ".DS_Store", "junk")
        _write(self.template / "files" / ".venv" / "lib.py", "junk")
        self.assertEqual(0, self.render())
        manifest = json.loads((self.out / ".scaffold.json").read_text())
        junk = [rel for rel in manifest["files"] if "__pycache__" in rel or ".DS_Store" in rel or ".venv" in rel]
        self.assertEqual([], junk)

    def test_dry_run_prints_without_residuals(self) -> None:
        _write(self.template / "files" / "ok.txt", "plain\n")
        self.assertEqual(0, self.render("--dry-run"))

    def test_add_collection_item_to_existing_project(self) -> None:
        self.assertEqual(0, self.render())
        lib = make_collection_template(self.tmp / "lib")
        self.assertEqual(
            0,
            scaffold.main(
                [
                    "render",
                    "--source",
                    str(lib),
                    "--item",
                    "docker-java",
                    "--project-name",
                    "order-service",
                    "--set",
                    "java_major=25",
                    "--out",
                    str(self.out),
                ]
            ),
        )
        manifest = json.loads((self.out / ".scaffold.json").read_text())
        self.assertEqual({"project", "templates"}, set(manifest["sources"]))
        self.assertTrue((self.out / "deploy" / "Dockerfile").is_file())
        self.assertEqual("docker-java", manifest["files"]["deploy/Dockerfile"]["item"])

    def test_update_rejects_unmanaged(self) -> None:
        self.assertEqual(0, self.render())
        self.assertEqual(
            2,
            scaffold.main(
                [
                    "update",
                    "--item",
                    "java:backend",
                    "--dir",
                    str(self.out),
                    "--source",
                    str(self.template),
                ]
            ),
        )

    def test_update_requires_manifest(self) -> None:
        self.out.mkdir(parents=True)
        self.assertEqual(
            2,
            scaffold.main(
                [
                    "update",
                    "--item",
                    "java:backend",
                    "--dir",
                    str(self.out),
                    "--source",
                    str(self.template),
                ]
            ),
        )


class ScaffoldCollectionTest(unittest.TestCase):
    """收录库条目渲染与 diff/update 行为。"""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="scaffold-collection-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.template = make_collection_template(self.tmp / "lib")
        self.out = self.tmp / "project"

    def render(self) -> int:
        return scaffold.main(
            [
                "render",
                "--source",
                str(self.template),
                "--item",
                "docker-java",
                "--project-name",
                "order-service",
                "--set",
                "java_major=25",
                "--out",
                str(self.out),
            ]
        )

    def test_render_item(self) -> None:
        self.assertEqual(0, self.render())
        dockerfile = self.out / "deploy" / "Dockerfile"
        self.assertTrue(dockerfile.is_file())
        self.assertIn("temurin:25-jre", dockerfile.read_text())
        self.assertIn("APP=order_service", (self.out / "deploy" / "deploy" / "app.env").read_text())

    def test_update_flow(self) -> None:
        self.assertEqual(0, self.render())
        dockerfile = self.out / "deploy" / "Dockerfile"
        env = self.out / "deploy" / "deploy" / "app.env"
        _write(self.template / "docker" / "files" / "Dockerfile", "FROM eclipse-temurin:{{java_major}}-jre\n# v2\n")
        env.write_text("APP=local-change\n", encoding="utf-8")
        self.assertEqual(
            0,
            scaffold.main(
                [
                    "diff",
                    "--item",
                    "docker-java",
                    "--dir",
                    str(self.out),
                    "--source",
                    str(self.template),
                    "--json",
                ]
            ),
        )
        self.assertEqual(
            0,
            scaffold.main(
                [
                    "update",
                    "--item",
                    "docker-java",
                    "--dir",
                    str(self.out),
                    "--source",
                    str(self.template),
                ]
            ),
        )
        self.assertIn("# v2", dockerfile.read_text())
        self.assertEqual("APP=local-change\n", env.read_text())
        manifest = json.loads((self.out / ".scaffold.json").read_text())
        self.assertEqual(scaffold._sha256_file(dockerfile), manifest["files"]["deploy/Dockerfile"]["sha256"])
        # 项目改过的文件不覆盖，manifest 保留旧 hash
        self.assertNotEqual(scaffold._sha256_file(env), manifest["files"]["deploy/deploy/app.env"]["sha256"])

    def test_diff_reports_template_version(self) -> None:
        self.assertEqual(0, self.render())
        meta_path = self.template / "template.yaml"
        meta = scaffold._load_yaml(meta_path)
        meta["version"] = "0.2.0"
        meta_path.write_text(scaffold.yaml.safe_dump(meta), encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = scaffold.main(
                [
                    "diff",
                    "--item",
                    "docker-java",
                    "--dir",
                    str(self.out),
                    "--source",
                    str(self.template),
                    "--json",
                ]
            )
        self.assertEqual(0, code)
        payload = json.loads(buf.getvalue())
        self.assertEqual("0.1.0", payload["recorded_version"])
        self.assertEqual("0.2.0", payload["source_version"])

    def test_update_records_template_version(self) -> None:
        self.assertEqual(0, self.render())
        meta_path = self.template / "template.yaml"
        meta = scaffold._load_yaml(meta_path)
        meta["version"] = "0.2.0"
        meta_path.write_text(scaffold.yaml.safe_dump(meta), encoding="utf-8")
        self.assertEqual(
            0,
            scaffold.main(
                [
                    "update",
                    "--item",
                    "docker-java",
                    "--dir",
                    str(self.out),
                    "--source",
                    str(self.template),
                ]
            ),
        )
        manifest = json.loads((self.out / ".scaffold.json").read_text())
        self.assertEqual("0.2.0", manifest["sources"]["templates"]["version"])

    def test_conflict_same_path(self) -> None:
        meta = {
            "schema": 1,
            "version": "0.1.0",
            "kind": "collection",
            "items": {
                "a": {"path": "a", "target": "same"},
                "b": {"path": "b", "target": "same"},
            },
        }
        _write(self.tmp / "conflict" / "template.yaml", scaffold.yaml.safe_dump(meta))
        _write(self.tmp / "conflict" / "a" / "x.txt", "a\n")
        _write(self.tmp / "conflict" / "b" / "x.txt", "b\n")
        code = scaffold.main(
            [
                "render",
                "--source",
                str(self.tmp / "conflict"),
                "--item",
                "a",
                "--item",
                "b",
                "--out",
                str(self.tmp / "conflict-out"),
            ]
        )
        self.assertEqual(2, code)


if __name__ == "__main__":
    unittest.main()
