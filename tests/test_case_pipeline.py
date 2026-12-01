import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from contract_reasoner.case_pipeline import extract_pdf, process_batch, search_drafts, validate_manifest
from contract_reasoner.cases import import_cases

try:
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
except ImportError:
    PdfWriter = None


def manifest_item(id="test-1"):
    return {"id": id, "title": "Synthetic fixture", "citation": "TEST ONLY", "court": "Supreme Court of Uganda",
            "decision_date": "2024-01-01", "source_url": "https://example.org/judgment/1",
            "pdf_url": "https://example.org/judgment/1/source", "pdf_path": "sample.pdf",
            "rights_confirmed": True, "rights_note": "Synthetic test document"}


def make_pdf(path, text=True):
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    if text:
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
        font_ref = writer._add_object(font)
        resources = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_ref})})
        page[NameObject("/Resources")] = resources
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 72 700 Td (Synthetic contract consent text. This is a test only and is not a judgment or legal authority.) Tj ET")
        page[NameObject("/Contents")] = writer._add_object(stream)
    with open(path, "wb") as f:
        writer.write(f)


class ManifestTests(unittest.TestCase):
    def test_security_and_permissions(self):
        with tempfile.TemporaryDirectory() as d:
            for changes in ({"rights_confirmed": False}, {"rights_note": ""},
                            {"pdf_path": "../secrets.pdf"}, {"pdf_path": "/tmp/secret.pdf"},
                            {"pdf_url": "https://example.org/a?signature=expires"},
                            {"source_url": "http://example.org/a"}, {"id": "../evil"},
                            {"decision_date": "2024-1-1"}):
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    validate_manifest([dict(manifest_item(), **changes)], d)
            with self.assertRaises(ValueError):
                validate_manifest([manifest_item(), manifest_item()], d)

    def test_symlink_cannot_escape_root(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as outside:
            (Path(outside) / "other.pdf").write_bytes(b"fixture")
            (Path(d) / "sample.pdf").symlink_to(Path(outside) / "other.pdf")
            with self.assertRaises(ValueError):
                validate_manifest([manifest_item()], d)


@unittest.skipUnless(PdfWriter, "optional pypdf is not installed")
class PipelineTests(unittest.TestCase):
    def test_local_processing_concurrent_replay_search_and_review_gate(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            root, output = base / "pdfs", base / "drafts"
            root.mkdir()
            make_pdf(root / "sample.pdf")
            manifest = base / "manifest.json"
            manifest.write_text(json.dumps([manifest_item("a"), manifest_item("b")]))
            statuses = process_batch(manifest, root, output, workers=2)
            self.assertEqual([x["status"] for x in statuses], ["extracted_unreviewed", "extracted_unreviewed"])
            draft = json.loads((output / "a.json").read_text())
            self.assertEqual(draft["classification"], "supreme_court_interpretation_candidate")
            self.assertEqual(draft["review_status"], "draft")
            self.assertEqual(draft["source_url"], "https://example.org/judgment/1")
            self.assertEqual(draft["pdf_url"], "https://example.org/judgment/1/source")
            self.assertFalse(draft["ai_input_permission"])
            self.assertEqual(draft["pages"][0]["method"], "pdf_text")
            found = search_drafts(output, "contract consent")
            self.assertEqual(len(found), 2)
            self.assertEqual(found[0]["matches"][0]["page"], 1)
            self.assertEqual([x["status"] for x in process_batch(manifest, root, output)], ["unchanged", "unchanged"])
            with self.assertRaises(ValueError):
                import_cases(base / "corpus.json", [draft])

    def test_ocr_fallback_and_missing_tools_are_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "blank.pdf"
            make_pdf(path, text=False)
            with patch("contract_reasoner.case_pipeline.ocr_page", return_value=("recognized sample " * 8, None)):
                result = extract_pdf(path)
            self.assertEqual(result["pages"][0]["method"], "ocr")
            self.assertEqual(result["status"], "extracted_unreviewed")
            with patch("contract_reasoner.case_pipeline.ocr_page", return_value=(None, "missing OCR tools")):
                result = extract_pdf(path)
            self.assertEqual(result["pages"][0]["method"], "needs_manual_ocr")
            self.assertEqual(result["status"], "partial_manual_review")

    def test_partial_is_cached_but_can_be_retried(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            make_pdf(base / "sample.pdf", text=False)
            manifest = base / "manifest.json"
            manifest.write_text(json.dumps([manifest_item()]))
            with patch("contract_reasoner.case_pipeline.ocr_page", return_value=(None, "missing OCR tools")) as mock:
                first = process_batch(manifest, base, base / "out")
                second = process_batch(manifest, base, base / "out")
                third = process_batch(manifest, base, base / "out", retry_partial=True)
                self.assertEqual(first[0]["status"], "partial_manual_review")
                self.assertEqual(second[0]["status"], "unchanged")
                self.assertEqual(third[0]["status"], "partial_manual_review")
                self.assertEqual(mock.call_count, 2)

    def test_missing_pdf_fails_one_job_not_whole_batch(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            make_pdf(base / "sample.pdf")
            manifest = base / "manifest.json"
            manifest.write_text(json.dumps([manifest_item("ok"), dict(manifest_item("missing"), pdf_path="missing.pdf")]))
            results = process_batch(manifest, base, base / "out")
            self.assertEqual({r["id"]: r["status"] for r in results}, {"ok": "extracted_unreviewed", "missing": "error"})


if __name__ == "__main__":
    unittest.main()
