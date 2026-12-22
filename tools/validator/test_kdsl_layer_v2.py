"""Regression for numeric diagnostics, v1 compatibility and v2 CLI (no live LLM)."""
import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch, MagicMock

import kdsl_layer_eval as ev
import kdsl_model_eval as cli
from test_kdsl_layer_eval import fixture_rows


class NumericDiagnosticsTests(unittest.TestCase):
    def test_numeric_unit_and_format(self):
        cases = [
            ("1200カル", "1200カル", "exact"),
            ("1200カル", "1200", "unit_missing"),
            ("1200カル", 1200, "unit_missing"),
            ("1200カル", "１，２００ カル", "format_only"),
            ("1200カル", "1200円", "unit_mismatch"),
            ("1200カル", "840カル", "numeric_mismatch"),
            ("14人日", "14 人日", "format_only"),
            ("14人日", "14.0人日", "unparsed_quantity"),
            ("14人日", True, "non_string"),
            ("はい", "いいえ", "value_mismatch"),
            ("1", 1, "format_only"),
        ]
        for expected, actual, category in cases:
            with self.subTest(expected=expected, actual=actual):
                d = ev.answer_diagnostic(expected, actual)
                self.assertEqual(category, d["category"])
                self.assertEqual(category == "exact", d["exact"])
        self.assertEqual("missing", ev.answer_diagnostic("14人日", None, False)["category"])
        self.assertTrue(ev.answer_diagnostic("14人日", "14")["numeric_match"])
        self.assertFalse(ev.answer_diagnostic("14人日", "14")["unit_match"])

    def test_request_diagnostic(self):
        self.assertEqual("output_limit", ev.request_diagnostic({"status": "incomplete", "finish_reason": "length"}, None))
        row = {"status": "incomplete", "output_tokens": 2048, "run_config": {"max_output_tokens": 2048}}
        self.assertEqual("suspected_output_limit", ev.request_diagnostic(row, None))
        self.assertEqual("incomplete_or_other", ev.request_diagnostic({**row, "finish_reason": "content_filter"}, None))
        self.assertEqual("invalid_json_or_keys", ev.request_diagnostic({"status": "completed"}, None))
        self.assertEqual("valid_json", ev.request_diagnostic({"status": "completed"}, {}))

    def test_strict_score_not_rescued(self):
        corpus = ev.load_corpus(ev.CORPUS_V2)
        requests = ev.make_requests(corpus=corpus)
        rows = fixture_rows(requests, corpus)
        row = next(r for r in rows if ":dense_struct:" in r["request_id"])
        obj = json.loads(row["response"])
        obj["Q01"] = 1200
        obj["Q02"] = "８４０カル"
        obj["Q03"] = "721カル"
        del obj["Q04"]
        row["response"] = json.dumps(obj, ensure_ascii=False)
        score = ev.score_rows(rows, requests, corpus)
        metric = score["by_mode"]["dense_struct"]
        self.assertEqual(6, metric["correct"])
        self.assertEqual(1, metric["partial_requests"])
        for category in ("unit_missing", "format_only", "numeric_mismatch", "missing"):
            self.assertEqual(1, metric["answer_diagnostics"][category])
        row["status"] = "incomplete"
        row["finish_reason"] = "length"
        score = ev.score_rows(rows, requests, corpus)
        self.assertEqual(1, score["by_mode"]["dense_struct"]["request_diagnostics"]["output_limit"])
        self.assertEqual({}, score["outcomes"][row["request_id"]]["answer_diagnostics"])

    def test_backend_finish_reason(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps({
            "model": "fixture", "choices": [{"finish_reason": "length", "message": {"content": ""}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 20}
        }).encode()
        with patch.object(cli.request, "urlopen", return_value=response):
            result = cli.call_model("fixture", "s", "u", None, api="chat",
                                    endpoint="http://127.0.0.1:1234/v1/chat/completions")
        self.assertEqual("length", result["finish_reason"])
        self.assertEqual("incomplete", result["status"])


class LayeredV2Tests(unittest.TestCase):
    def test_v1_requests_and_hashes_preserved(self):
        old = ev.make_requests(case_id="state-history")
        corpus = ev.load_corpus(ev.CORPUS_V2)
        new = ev.make_requests(corpus=corpus)
        self.assertEqual(8, len(new))
        by_mode = {r["mode"]: r for r in new}
        for row in old:
            self.assertEqual(row, by_mode[row["mode"]])
        self.assertEqual(10, len(corpus["cases"][0]["questions"]))
        self.assertEqual(27, len(ev.make_requests()))
        self.assertEqual(16, len(ev.make_requests(repeats=2, corpus=corpus)))

    def test_new_modes_and_sizes(self):
        corpus = ev.load_corpus(ev.CORPUS_V2)
        requests = ev.make_requests(corpus=corpus)
        sizes = ev.sizes(corpus=corpus)["state-history"]
        self.assertEqual(420, sizes["dense_struct_units"]["source_chars"])
        self.assertEqual(450, sizes["dense_attr"]["source_chars"])
        rows = fixture_rows(requests, corpus)
        scored = ev.score_rows(rows, requests, corpus)
        self.assertEqual(8, scored["received_requests"])
        self.assertEqual(10, scored["by_mode"]["dense_attr"]["correct"])
        self.assertEqual(1, scored["paired"]["dense_struct_units_vs_dense_attr"]["paired_expected"])

    def test_cli_prepare_and_score_v2(self):
        with TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            root = Path(directory)
            req, responses, summary = (root / name for name in ("req.jsonl", "responses.jsonl", "score.json"))
            self.assertEqual(0, cli.main(["prepare", "--suite", "layered-v2", "--out", str(req)]))
            requests = cli.load_jsonl(req)
            self.assertEqual(8, len(requests))
            corpus = ev.load_corpus(ev.CORPUS_V2)
            cli.write_jsonl(responses, fixture_rows(requests, corpus))
            self.assertEqual(0, cli.main(["score", "--suite", "layered-v2", "--responses", str(responses), "--out", str(summary)]))
            self.assertEqual("layered-v2", json.loads(summary.read_text(encoding="utf-8"))["corpus_version"])


if __name__ == "__main__":
    unittest.main()
