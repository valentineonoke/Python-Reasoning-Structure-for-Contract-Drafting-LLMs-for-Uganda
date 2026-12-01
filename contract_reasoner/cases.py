"""Review-gated case ingestion and transparent, corpus-adaptive retrieval.

The IDF index is rebuilt from the reviewed corpus. No model weights or legal
rules are updated and similarity is not authority or a prediction.
"""
import json
import math
import re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from .coverage import TOPICS

REQUIRED = ("id", "title", "citation", "court", "decision_date", "source_url",
            "statute_version_date", "sections", "facts", "holding", "treatment",
            "review_status", "reviewer")


def validate_case(case):
    if not isinstance(case, dict):
        raise ValueError("each case must be an object")
    for key in REQUIRED:
        if key not in case:
            raise ValueError(f"missing case field: {key}")
    for key in REQUIRED:
        if key != "sections" and (not isinstance(case[key], str) or not case[key].strip()):
            raise ValueError(f"{key} must be a non-empty string")
    if "ai_input_permission" in case and not isinstance(case["ai_input_permission"], bool):
        raise ValueError("ai_input_permission must be a boolean")
    if case["review_status"] != "approved":
        raise ValueError("only human-approved cases can enter the index")
    version = case["statute_version_date"]
    if version not in ("2010-05-28", "2023-12-31"):
        raise ValueError("statute_version_date must be a supported version")
    sections = case["sections"]
    if not isinstance(sections, list) or not sections:
        raise ValueError("sections must be a non-empty list")
    for section in sections:
        if not isinstance(section, str):
            raise ValueError("section IDs must be strings")
        if version == "2010-05-28":
            if section != "10(1)":
                raise ValueError("only historical section 10(1) is indexed")
        else:
            # Syntax and parent-section existence only; subsection existence
            # and the judicial linkage must be independently reviewed.
            match = re.fullmatch(r"([1-9][0-9]{0,2})(?:\((?:[1-9][0-9]*|[a-z]+)\))*", section)
            if section != "Schedule" and (not match or int(match.group(1)) > len(TOPICS)):
                raise ValueError("invalid 2023 section ID")
    for key in ("decision_date", "statute_version_date"):
        try:
            parsed = date.fromisoformat(case[key])
            if parsed.isoformat() != case[key]:
                raise ValueError
        except ValueError as exc:
            raise ValueError(f"{key} must be an ISO date (YYYY-MM-DD)") from exc
    url = urlparse(case["source_url"])
    if url.scheme not in ("http", "https") or not url.netloc:
        raise ValueError("source_url must be an HTTP(S) URL")
    return dict(case)


def load_cases(path):
    path = Path(path)
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read case corpus {path}: {exc}") from exc
    if not isinstance(data, list):
        raise ValueError("case corpus must be a JSON array")
    cases = [validate_case(c) for c in data]
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case IDs in corpus")
    return cases


def import_cases(path, incoming):
    if not isinstance(incoming, list) or not incoming:
        raise ValueError("input must be a non-empty JSON array")
    # Validate the entire batch before touching the corpus.
    existing = load_cases(path)
    batch = [validate_case(c) for c in incoming]
    ids = [c["id"] for c in existing + batch]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case ID; no cases imported")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Replace atomically so a failed write does not leave a partial corpus.
    import os
    import tempfile
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as temp:
            temp_name = temp.name
            json.dump(existing + batch, temp, indent=2, ensure_ascii=False)
            temp.write("\n")
        os.replace(temp_name, path)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)
    return len(batch)


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def retrieve(query, cases, limit=5):
    if not isinstance(query, str):
        raise ValueError("query must be a string")
    if limit < 1:
        raise ValueError("limit must be positive")
    # Defensively validate even when called directly, not only via load_cases.
    cases = [validate_case(case) for case in cases]
    documents = [Counter(tokens(" ".join([c["title"], c["citation"], c["facts"], c["holding"], " ".join(c["sections"]) ]))) for c in cases]
    q = Counter(tokens(query))
    if not q or not documents:
        return []
    df = Counter(term for doc in documents for term in doc)
    def idf(term):
        return math.log((len(documents) + 1) / (df[term] + 1)) + 1
    qv = {term: count * idf(term) for term, count in q.items()}
    qnorm = math.sqrt(sum(v*v for v in qv.values()))
    results = []
    for case, doc in zip(cases, documents):
        dv = {term: count * idf(term) for term, count in doc.items()}
        norm = math.sqrt(sum(v*v for v in dv.values()))
        score = sum(value * dv.get(term, 0) for term, value in qv.items()) / (qnorm * norm) if norm else 0
        if score > 0:
            results.append({"score": round(score, 6), "case": case})
    return sorted(results, key=lambda item: (-item["score"], item["case"]["id"]))[:limit]


def cases_for_section(cases, version, section):
    """Never silently mix renumbered editions or other sections."""
    result = []
    for case in cases:
        validate_case(case)
        if case["statute_version_date"] == version and section in case["sections"]:
            result.append(case)
    return result
