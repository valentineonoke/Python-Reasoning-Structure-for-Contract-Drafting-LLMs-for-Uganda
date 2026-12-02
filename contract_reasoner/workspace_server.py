"""Read-only workspace dashboard and supervised, opt-in workforce runner.

No browser endpoint starts work, changes configuration or exposes legal text.
"""
import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
from urllib.parse import urlsplit

from .act_workforce import MAX_CATALOG_BYTES, MAX_REQUESTS, MAX_WORKERS, ROLES
from .auto_continue import validate_endpoint

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS = Path(__file__).resolve().parent / "workspace_assets"
NOTICE = "Research prototype. All drafts require qualified human review; this is not legal advice."


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def short_text(value, limit=200):
    return value[:limit] if isinstance(value, str) else ""


def catalog_preview(path):
    """Expose only non-sensitive, bounded labels, never source text or rights notes."""
    try:
        with Path(path).open("rb") as stream:
            raw = stream.read(MAX_CATALOG_BYTES + 1)
        if len(raw) > MAX_CATALOG_BYTES:
            return {"state": "unreadable", "acts": []}
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict) or data.get("schema") != "contract-act-catalog-v1" or not isinstance(data.get("acts"), list) or len(data["acts"]) > 200:
            return {"state": "invalid", "acts": []}
        acts = []
        for item in data["acts"]:
            if not isinstance(item, dict) or not isinstance(item.get("enabled"), bool):
                return {"state": "invalid", "acts": []}
            acts.append({"id": short_text(item.get("id"), 80), "title": short_text(item.get("title")),
                         "citation": short_text(item.get("citation")), "version_date": short_text(item.get("version_date"), 10),
                         "enabled": item["enabled"]})
        return {"state": "available", "acts": acts}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {"state": "unreadable", "acts": []}


def provider_configuration_status(environ):
    """Report presence and syntax only; never reveal or contact the provider."""
    endpoint = environ.get("AUTO_CONTINUE_ENDPOINT", "")
    model = environ.get("AUTO_CONTINUE_MODEL", "")
    if not endpoint and not model:
        return "missing_endpoint_and_model"
    if not endpoint:
        return "missing_endpoint"
    if not model:
        return "missing_model"
    try:
        validate_endpoint(endpoint, model)
    except (ValueError, TypeError):
        return "invalid"
    return "configured_unverified"


def summarize_queue(result):
    """Whitelist aggregate status; no source text, credentials or draft content."""
    if not isinstance(result, dict) or result.get("schema") != "contract-act-workforce-queue-v1" or not isinstance(result.get("acts"), list):
        return None
    acts = []
    for entry in result["acts"][:200]:
        if not isinstance(entry, dict) or not isinstance(entry.get("act"), dict):
            return None
        meta = entry["act"]
        counts = {}
        for key in ("tasks", "draft_created", "errors", "invalid_artifacts", "pending"):
            value = entry.get(key)
            if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 5000:
                return None
            counts[key] = value
        allowed_statuses = {"draft_complete", "blocked_error", "pending"}
        if entry.get("status") not in allowed_statuses:
            return None
        acts.append({"id": short_text(meta.get("id"), 80), "title": short_text(meta.get("title")),
                     "citation": short_text(meta.get("citation")), "version_date": short_text(meta.get("version_date"), 10),
                     "status": entry["status"], **counts})
    attempts = result.get("requests_attempted")
    if not isinstance(attempts, int) or isinstance(attempts, bool) or not 0 <= attempts <= MAX_REQUESTS:
        return None
    return {"acts": acts, "requests_attempted": attempts}


def summarize_local_audit(result):
    """Only expose aggregate results from the local software audit."""
    if not isinstance(result, dict) or result.get("schema") != "contract-local-audit-v1":
        return None
    fields = ("tasks_attempted", "tasks_completed", "tasks_failed", "sections_indexed", "referenced_registered_rules",
              "referenced_registered_definitions", "indexed_only_provisions", "paraphrased_only_terms", "findings_count")
    summary = {}
    for field in fields:
        value = result.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 100000:
            return None
        summary[field] = value
    return summary


class AutoRunner:
    def __init__(self, catalog, root, output, workers=4, max_requests=20, poll=60, allow_send_data=False):
        if not 1 <= workers <= MAX_WORKERS or not 1 <= max_requests <= MAX_REQUESTS or poll < 60:
            raise ValueError("workers must be 1–200, max requests 1–5000 and poll at least 60 seconds")
        self.catalog, self.root, self.output = map(lambda p: str(Path(p).resolve()), (catalog, root, output))
        self.workers, self.max_requests, self.poll = workers, max_requests, poll
        self.allow_send_data = allow_send_data
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.child = None
        self.thread = None
        self.state = {"phase": "starting", "cycles": 0, "started_at": None, "finished_at": None,
                      "exit_code": None, "queue_fresh": False, "queue": None,
                      "local_audit": {"phase": "pending", "finished_at": None, "summary": None}}

    def command(self):
        command = [sys.executable, "-m", "contract_reasoner.auto_continue", "workforce",
                   "--catalog", self.catalog, "--root", self.root, "--output", self.output,
                   "--workers", str(self.workers), "--max-requests", str(self.max_requests), "--poll", str(self.poll)]
        if self.allow_send_data:
            command.append("--allow-send-data")
        return command

    def _run_child(self, command):
        child = subprocess.Popen(command, cwd=PROJECT_ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        with self.lock:
            self.child = child
            should_stop = self.stop_event.is_set()
        if should_stop and child.poll() is None:
            try:
                child.terminate()
            except ProcessLookupError:
                pass
        stdout, _ = child.communicate()
        with self.lock:
            self.child = None
        return child.returncode, stdout

    def cycle(self):
        with self.lock:
            self.state.update(phase="running", started_at=now(), queue_fresh=False)
            self.state["local_audit"] = {"phase": "running", "finished_at": None, "summary": None}
        try:
            local_command = [sys.executable, "-m", "contract_reasoner.local_audit", "--output", self.output,
                             "--workers", str(self.workers)]
            code, stdout = self._run_child(local_command)
            try:
                local = summarize_local_audit(json.loads(stdout.decode("utf-8"))) if code in (0, 1) else None
            except (UnicodeDecodeError, json.JSONDecodeError):
                local = None
            with self.lock:
                self.state["local_audit"] = {"phase": "complete" if local is not None else "error",
                                             "finished_at": now(), "summary": local}
        except OSError:
            with self.lock:
                self.state["local_audit"] = {"phase": "error", "finished_at": now(), "summary": None}
        if self.stop_event.is_set():
            return
        try:
            # Fresh child imports current code. Output contains queue metadata only;
            # error messages are not forwarded to the browser.
            code, stdout = self._run_child(self.command())
            try:
                parsed = summarize_queue(json.loads(stdout.decode("utf-8"))) if code in (0, 1) else None
            except (UnicodeDecodeError, json.JSONDecodeError):
                parsed = None
            with self.lock:
                self.state.update(phase="waiting" if parsed is not None else "error", cycles=self.state["cycles"] + 1,
                                  finished_at=now(), exit_code=code, queue_fresh=parsed is not None)
                if parsed is not None:
                    self.state["queue"] = parsed
        except OSError:
            with self.lock:
                self.state.update(phase="error", cycles=self.state["cycles"] + 1,
                                  finished_at=now(), exit_code=None, queue_fresh=False)

    def _loop(self):
        while not self.stop_event.is_set():
            self.cycle()
            if self.stop_event.wait(self.poll):
                break
        with self.lock:
            self.state["phase"] = "stopped"

    def start(self):
        if self.thread is not None:
            raise RuntimeError("runner already started")
        self.thread = threading.Thread(target=self._loop, name="workforce-auto-runner", daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        with self.lock:
            child = self.child
        if child is not None and child.poll() is None:
            try:
                child.terminate()
            except ProcessLookupError:
                pass
        if self.thread:
            self.thread.join(timeout=5)
        if child is not None and child.poll() is None:
            try:
                child.kill()
            except ProcessLookupError:
                pass
            if self.thread:
                self.thread.join(timeout=2)

    def snapshot(self):
        with self.lock:
            state = dict(self.state)
        state.update(workers_limit=self.workers, max_requests=self.max_requests, poll_seconds=self.poll,
                     sending_enabled=self.allow_send_data, roles=list(ROLES), catalog=catalog_preview(self.catalog),
                     provider_configuration=provider_configuration_status(os.environ), notice=NOTICE)
        return state


class WorkspaceHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, runner):
        self.runner = runner
        super().__init__(address, WorkspaceHandler)


class WorkspaceHandler(BaseHTTPRequestHandler):
    routes = {"/": ("index.html", "text/html; charset=utf-8"),
              "/styles.css": ("styles.css", "text/css; charset=utf-8"),
              "/app.js": ("app.js", "application/javascript; charset=utf-8")}

    def log_message(self, format, *args):
        pass  # Requests may include user-supplied URL strings; do not log them.

    def respond(self, status, data, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/status":
            data = json.dumps(self.server.runner.snapshot(), ensure_ascii=False).encode("utf-8")
            self.respond(200, data, "application/json; charset=utf-8")
        elif path in self.routes:
            filename, content_type = self.routes[path]
            try:
                data = (ASSETS / filename).read_bytes()
            except OSError:
                return self.respond(500, b"Workspace asset unavailable", "text/plain; charset=utf-8")
            self.respond(200, data, content_type)
        else:
            self.respond(404, b"Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        self.respond(405, b"Read-only dashboard", "text/plain; charset=utf-8")


def initialize_paths(catalog, root, output):
    Path(root).mkdir(parents=True, exist_ok=True)
    Path(output).mkdir(parents=True, exist_ok=True)
    catalog = Path(catalog)
    catalog.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation: never replace an existing user catalog.
    try:
        with catalog.open("x", encoding="utf-8") as stream:
            with (PROJECT_ROOT / "examples" / "act-workforce-catalog.json").open(encoding="utf-8") as template:
                shutil.copyfileobj(template, stream)
    except FileExistsError:
        pass


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only workspace dashboard with a supervised workforce auto-runner")
    parser.add_argument("--host", default="127.0.0.1", help="bind address; 0.0.0.0 exposes the dashboard")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--catalog", default="data/act-workforce/catalog.json")
    parser.add_argument("--root", default="data/act-text")
    parser.add_argument("--output", default="data/act-workforce/output")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-requests", type=int, default=20)
    parser.add_argument("--poll", type=int, default=60)
    parser.add_argument("--allow-send-data", action="store_true", help="opt in to provider requests; never set via the dashboard")
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535 or not 1 <= args.workers <= MAX_WORKERS or not 1 <= args.max_requests <= MAX_REQUESTS or args.poll < 60:
        parser.error("port must be 1–65535, workers 1–200, max-requests 1–5000 and poll at least 60 seconds")
    initialize_paths(args.catalog, args.root, args.output)
    runner = AutoRunner(args.catalog, args.root, args.output, args.workers, args.max_requests, args.poll, args.allow_send_data)
    server = WorkspaceHTTPServer((args.host, args.port), runner)
    def interrupted(signum, frame):
        raise KeyboardInterrupt
    old_handler = signal.signal(signal.SIGTERM, interrupted)
    try:
        runner.start()
        print(f"Workspace dashboard listening on {args.host}:{args.port}; model transmission {'enabled' if args.allow_send_data else 'disabled'}. Both the dashboard and runner stop with this process.", flush=True)
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        runner.stop()
        server.server_close()
        signal.signal(signal.SIGTERM, old_handler)
    return 0


if __name__ == "__main__":
    sys.exit(main())
