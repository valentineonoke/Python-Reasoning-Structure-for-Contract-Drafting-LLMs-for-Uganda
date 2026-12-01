"""Local, permission-gated PDF processing. No network access or AI model calls.

Extracted documents are unreviewed draft evidence, never an approved case corpus.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 100 * 1024 * 1024
MAX_PAGES = 200
MAX_PAGE_CHARS = 500_000
EXTRACTOR_VERSION = 1


def stable_url(value, field):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a URL")
    url = urlsplit(value)
    if (url.scheme != "https" or not url.hostname or url.username or url.password
            or url.query or url.fragment):
        raise ValueError(f"{field} must be an HTTPS URL without credentials, query or fragment")
    return value  # never guess a file URL or strip an expiry token


def validate_manifest(data, root):
    if not isinstance(data, list):
        raise ValueError("manifest must be a JSON array")
    root = Path(root).resolve()
    seen = set()
    records = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("manifest entries must be objects")
        for field in ("id", "title", "citation", "court", "decision_date", "source_url", "pdf_url", "pdf_path"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"{field} must be a non-empty string")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", item["id"]):
            raise ValueError("id must contain only letters, numbers, underscore or hyphen")
        if item["id"] in seen:
            raise ValueError("duplicate manifest id")
        seen.add(item["id"])
        if item.get("rights_confirmed") is not True:
            raise ValueError(f"{item['id']}: rights_confirmed must be true before local processing")
        if not isinstance(item.get("rights_note"), str) or not item["rights_note"].strip():
            raise ValueError(f"{item['id']}: rights_note is required")
        try:
            if date.fromisoformat(item["decision_date"]).isoformat() != item["decision_date"]:
                raise ValueError
        except ValueError as exc:
            raise ValueError("decision_date must be YYYY-MM-DD") from exc
        stable_url(item["source_url"], "source_url")
        stable_url(item["pdf_url"], "pdf_url")
        relative = Path(item["pdf_path"])
        if relative.is_absolute():
            raise ValueError("pdf_path must be relative to the local PDF root")
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or path == root or path.suffix.lower() != ".pdf":
            raise ValueError("pdf_path must point to a PDF inside the local PDF root")
        records.append((dict(item), path))
    return records


def sha256_file(path):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("PDF exceeds 100 MB limit")
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def ocr_page(path, page_number):
    if not shutil.which("pdftoppm") or not shutil.which("tesseract"):
        return None, "OCR requires both pdftoppm and tesseract"
    try:
        with tempfile.TemporaryDirectory(prefix="case-ocr-") as tmp:
            image = str(Path(tmp) / "page")
            subprocess.run(["pdftoppm", "-f", str(page_number), "-l", str(page_number), "-singlefile", "-r", "200", "-png", str(path), image],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=60)
            result = subprocess.run(["tesseract", image + ".png", "stdout", "-l", "eng"],
                                    check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
            text = result.stdout.decode("utf-8", errors="replace")
            return text, None
    except (subprocess.SubprocessError, OSError) as exc:
        return None, f"OCR failed: {type(exc).__name__}"


def extract_pdf(path):
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise ValueError("pypdf is required; install requirements-case-pipeline.txt") from exc
    try:
        with path.open("rb") as stream:
            reader = PdfReader(stream)
            if reader.is_encrypted:
                raise ValueError("encrypted PDF requires manual handling")
            count = len(reader.pages)
            pages = []
            for index in range(min(count, MAX_PAGES)):
                error = None
                try:
                    text = reader.pages[index].extract_text() or ""
                except Exception:
                    text = ""
                method = "pdf_text"
                if len(re.findall(r"\w", text)) < 50:
                    ocr_text, error = ocr_page(path, index + 1)
                    if ocr_text and len(re.findall(r"\w", ocr_text)) >= 50:
                        text, method, error = ocr_text, "ocr", None
                    else:
                        method = "needs_manual_ocr"
                        error = error or "Insufficient OCR text; manual review required"
                truncated = len(text) > MAX_PAGE_CHARS
                pages.append({"page": index + 1, "method": method, "text": text[:MAX_PAGE_CHARS],
                              "truncated": truncated, "error": error})
            complete = count <= MAX_PAGES and all(p["method"] != "needs_manual_ocr" and not p["truncated"] for p in pages)
            return {"page_count": count, "pages": pages, "status": "extracted_unreviewed" if complete else "partial_manual_review"}
    except (OSError, ValueError):
        raise
    except Exception as exc:
        raise ValueError(f"could not read PDF ({type(exc).__name__})") from exc


def atomic_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            name = stream.name
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(name, path)
    finally:
        if name and os.path.exists(name):
            os.unlink(name)


def process_one(item, path, output, retry_partial=False):
    sha = sha256_file(path)
    ocr_available = bool(shutil.which("pdftoppm") and shutil.which("tesseract"))
    signature = hashlib.sha256(json.dumps({"metadata": item, "pdf_sha256": sha, "extractor_version": EXTRACTOR_VERSION,
                                           "ocr_available": ocr_available}, sort_keys=True).encode()).hexdigest()
    destination = output / (item["id"] + ".json")
    if destination.is_file():
        try:
            current = json.loads(destination.read_text(encoding="utf-8"))
            if current.get("input_fingerprint") == signature and (current.get("status") == "extracted_unreviewed" or (current.get("status") == "partial_manual_review" and not retry_partial)):
                return {"id": item["id"], "status": "unchanged"}
        except (OSError, ValueError, AttributeError):
            pass
    extraction = extract_pdf(path)
    supreme = item["court"].strip().casefold() == "supreme court of uganda"
    record = {"schema": "local-case-draft-v1", "id": item["id"], "metadata": item,
              "source_url": item["source_url"], "pdf_url": item["pdf_url"],
              "pdf_sha256": sha, "input_fingerprint": signature,
              "processed_at": datetime.now(timezone.utc).isoformat(),
              "classification": "supreme_court_interpretation_candidate" if supreme else "case_candidate",
              "classification_notice": "Court and source metadata are user supplied; interpretation, relevance, court, legal authority and subsequent treatment require human review.",
              "review_status": "draft", "ai_input_permission": False, "training_permission": False,
              **extraction}
    atomic_json(destination, record)
    return {"id": item["id"], "status": record["status"]}


def process_batch(manifest, root, output, workers=2, retry_partial=False):
    if not 1 <= workers <= 4:
        raise ValueError("workers must be between 1 and 4")
    try:
        data = json.loads(Path(manifest).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read manifest: {exc}") from exc
    records = validate_manifest(data, root)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    results = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(process_one, item, path, output, retry_partial): item["id"] for item, path in records}
        for future in as_completed(futures):
            try:
                results.append(future.result())
            except (ValueError, OSError) as exc:
                results.append({"id": futures[future], "status": "error", "error": str(exc)})
    return sorted(results, key=lambda x: x["id"])


def search_drafts(output, query):
    if not query.strip():
        raise ValueError("query cannot be empty")
    results = []
    for path in sorted(Path(output).glob("*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
            if record.get("schema") != "local-case-draft-v1":
                continue
            matches = []
            for page in record.get("pages", []):
                text = page.get("text", "")
                at = text.casefold().find(query.casefold())
                if at >= 0:
                    matches.append({"page": page["page"], "method": page["method"],
                                    "excerpt": text[max(0, at - 100):at + len(query) + 100]})
            if matches:
                results.append({"id": record["id"], "source_url": record["source_url"],
                                "pdf_url": record["pdf_url"], "classification": record["classification"],
                                "status": record["status"], "matches": matches})
        except (ValueError, OSError, KeyError, TypeError):
            continue
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description="Local case PDF draft processing (no web crawling)")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="process a locally supplied, permission-verified PDF manifest")
    run.add_argument("--manifest", required=True)
    run.add_argument("--root", required=True)
    run.add_argument("--output", required=True)
    run.add_argument("--workers", type=int, default=2)
    run.add_argument("--watch", action="store_true", help="repeat after each poll interval")
    run.add_argument("--retry-partial", action="store_true", help="retry partial OCR once; cannot be combined with watch")
    run.add_argument("--poll", type=int, default=60)
    search = commands.add_parser("search", help="search extracted draft text locally")
    search.add_argument("--output", required=True)
    search.add_argument("--query", required=True)
    args = parser.parse_args(argv)
    if args.command == "search":
        try:
            print(json.dumps({"notice": "Unreviewed local text matches are not interpretations, holdings or legal advice.",
                              "results": search_drafts(args.output, args.query)}, ensure_ascii=False, indent=2))
            return 0
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if args.watch and args.retry_partial:
        print("error: --retry-partial cannot be combined with --watch", file=sys.stderr)
        return 2
    if args.poll < 60 or not 1 <= args.workers <= 4:
        print("error: poll must be at least 60 seconds and workers must be between 1 and 4", file=sys.stderr)
        return 2
    try:
        while True:
            try:
                results = process_batch(args.manifest, args.root, args.output, args.workers, args.retry_partial)
                print(json.dumps({"results": results}), flush=True)
                if not args.watch:
                    return 1 if any(r["status"] == "error" for r in results) else 0
            except ValueError as exc:
                print(f"error: {exc}", file=sys.stderr, flush=True)
                if not args.watch:
                    return 2
            if not args.watch:
                break
            time.sleep(args.poll)
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
