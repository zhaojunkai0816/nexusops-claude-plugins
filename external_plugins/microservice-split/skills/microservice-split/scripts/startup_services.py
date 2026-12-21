#!/usr/bin/env python3
"""
启动验证：打包目标工程，逐个启动业务服务并等待端口可连。

验收标准（按确认方案）：端口可连接即视为启动成功；common/port=0 跳过。
外部中间件由用户提供；缺失依赖导致启动失败时标记 blocked/failed，不伪造成功。
默认启动后结束进程；--keep-running 保留进程并返回 PID。

用法:
  python startup_services.py <targetRoot> <manifestPath> <resultDir>
      [--timeout 120] [--skip-build] [--keep-running] [--services a-service,b-service]
"""

import argparse
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def port_open(port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def find_jar(service_dir: Path) -> Path | None:
    target = service_dir / "target"
    if not target.is_dir():
        return None
    candidates = [
        p for p in target.glob("*.jar")
        if not p.name.startswith("original-")
        and not p.name.endswith(("-sources.jar", "-javadoc.jar"))
    ]
    return max(candidates, key=lambda p: p.stat().st_size) if candidates else None


def find_java() -> str:
    home = os.environ.get("JAVA_HOME")
    if home:
        exe = Path(home) / "bin" / ("java.exe" if os.name == "nt" else "java")
        if exe.exists():
            return str(exe)
    return shutil.which("java") or "java"


def find_mvn() -> str:
    return shutil.which("mvn") or shutil.which("mvn.cmd") or "mvn"


def tail(path: Path, lines: int = 20) -> str:
    try:
        content = path.read_text(encoding="utf-8", errors="replace").splitlines()
        return "\n".join(content[-lines:])
    except OSError:
        return ""


def run_build(target: Path, result_dir: Path) -> tuple:
    log = result_dir / "startup" / "build.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    mvn = find_mvn()
    cmd = [mvn, "-B", "-ntp", "-DskipTests", "package"]
    if os.name == "nt" and mvn.lower().endswith((".cmd", ".bat")):
        cmd = ["cmd.exe", "/c", *cmd]
    try:
        with log.open("w", encoding="utf-8", errors="replace") as f:
            proc = subprocess.run(cmd, cwd=target, stdout=f, stderr=subprocess.STDOUT)
        return proc.returncode == 0, log, proc.returncode
    except OSError as exc:
        log.write_text(f"{type(exc).__name__}: {exc}\n", encoding="utf-8")
        return False, log, -1


def load_values(path: Path) -> dict:
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("\"'")
    return values


def start_one(service: dict, target: Path, result_dir: Path, java: str,
              timeout: int, keep_running: bool, config_dir: Path | None,
              values: dict) -> dict:
    name = service["serviceName"]
    port = int(service.get("port") or 0)
    service_dir = target / name
    log_path = result_dir / "startup" / f"{name}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "serviceName": name,
        "port": port,
        "status": "failed",
        "pid": None,
        "jar": "",
        "logPath": str(log_path),
        "error": "",
    }

    if not service_dir.is_dir():
        record.update(status="blocked", error="service directory not found")
        return record
    jar = find_jar(service_dir)
    if jar is None:
        record.update(status="blocked", error="no executable jar; run package first")
        return record
    record["jar"] = str(jar)

    if port_open(port):
        record.update(status="port_in_use", error=f"port {port} already in use")
        return record

    env = os.environ.copy()
    env.update(values)
    kwargs = {"cwd": service_dir, "stdout": None, "stderr": subprocess.STDOUT, "env": env}
    log_handle = log_path.open("w", encoding="utf-8", errors="replace")
    proc = None
    try:
        kwargs["stdout"] = log_handle
        if os.name == "nt":
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        else:
            kwargs["start_new_session"] = True
        command = [java, "-jar", str(jar)]
        service_config = (config_dir / name) if config_dir else None
        if service_config and any((service_config / f).exists()
                                  for f in ("application.properties", "application.yml", "application.yaml")):
            location = service_config.resolve().as_uri().rstrip("/") + "/"
            command.append(f"--spring.config.additional-location={location}")
        proc = subprocess.Popen(command, **kwargs)
        record["pid"] = proc.pid
        deadline = time.time() + timeout
        while time.time() < deadline:
            if port_open(port):
                record["status"] = "started"
                break
            code = proc.poll()
            if code is not None:
                record.update(status="failed", error=f"process exited early (code {code})\n{tail(log_path)}")
                break
            time.sleep(0.5)
        else:
            record.update(status="timeout", error=f"port {port} not open after {timeout}s\n{tail(log_path)}")
    except OSError as exc:
        record.update(status="failed", error=f"{type(exc).__name__}: {exc}")
    finally:
        log_handle.close()
        if proc is not None and not keep_running and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
    return record


def main():
    parser = argparse.ArgumentParser(description="Startup validation for reconstructed services.")
    parser.add_argument("target_root")
    parser.add_argument("manifest")
    parser.add_argument("result_dir")
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument("--keep-running", action="store_true")
    parser.add_argument("--services", default="")
    parser.add_argument("--config-dir", default="")
    parser.add_argument("--values", default="")
    args = parser.parse_args()

    target = Path(args.target_root).resolve()
    manifest_path = Path(args.manifest).resolve()
    result_dir = Path(args.result_dir).resolve()
    if not target.is_dir():
        print(json.dumps({"status": "failed", "reason": "target_not_found",
                          "details": str(target)}, ensure_ascii=False))
        sys.exit(3)
    if not manifest_path.exists():
        print(json.dumps({"status": "failed", "reason": "manifest_not_found",
                          "details": str(manifest_path)}, ensure_ascii=False))
        sys.exit(3)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    services = [
        s for s in manifest.get("services", [])
        if int(s.get("port") or 0) > 0
    ]
    if args.services:
        wanted = {s.strip() for s in args.services.split(",") if s.strip()}
        services = [s for s in services if s["serviceName"] in wanted]

    report_path = result_dir / "startup-report.json"
    build = {"status": "skipped", "log": "", "exitCode": None}
    if not args.skip_build:
        ok, log, code = run_build(target, result_dir)
        build = {"status": "success" if ok else "failed", "log": str(log), "exitCode": code}
        if not ok:
            report = {
                "status": "failed",
                "targetRoot": str(target),
                "manifestPath": str(manifest_path),
                "build": build,
                "services": [],
                "summary": {"total": len(services), "started": 0, "blocked": 0, "failed": len(services)},
            }
            write_json(report_path, report)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            sys.exit(1)

    java = find_java()
    config_dir = Path(args.config_dir).resolve() if args.config_dir else result_dir / "startup-config"
    values_path = Path(args.values) if args.values else result_dir / "startup-values.env"
    values = load_values(values_path)
    records = [start_one(svc, target, result_dir, java, args.timeout, args.keep_running,
                         config_dir, values)
               for svc in services]
    started = sum(1 for r in records if r["status"] == "started")
    blocked = sum(1 for r in records if r["status"] in ("blocked", "port_in_use", "no_jar"))
    failed = len(records) - started - blocked
    if services and started == len(services):
        status = "success"
    elif started:
        status = "partial_success"
    else:
        status = "failed"
    report = {
        "status": status,
        "targetRoot": str(target),
        "manifestPath": str(manifest_path),
        "build": build,
        "keepRunning": args.keep_running,
        "timeoutSeconds": args.timeout,
        "configDir": str(config_dir),
        "valuesFile": str(values_path),
        "services": records,
        "summary": {
            "total": len(services),
            "started": started,
            "blocked": blocked,
            "failed": failed,
        },
    }
    write_json(report_path, report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
