"""Offline regression: synthetic answers are not LLM results."""
import copy
import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import kdsl_layer_eval as ev


def small_corpus():
    def case(cid, delta):
        modes = ev.MODES if delta else ev.MODES[:-1]
        return {"id": cid, "questions": [
            {"id": "Q01", "question": "数値（半角）", "expected": "42"},
            {"id": "Q02", "question": "確認済みか（はい/いいえ）", "expected": "いいえ"}],
            "representations": {m: {"body": "値:42/未確認", "dictionary": "辞書:定義" if m in ("dense_dict", "dense_delta") else "",
                                    "baseline": "基点:初期" if m == "dense_delta" else ""} for m in modes}}
    return {"version": "fixture", "modes": list(ev.MODES), "cases": [case("static", False), case("history", True)]}


def fixture_rows(requests, corpus):
    gold = {c["id"]: {q["id"]: q["expected"] for q in c["questions"]} for c in corpus["cases"]}
    return [{"request_id": r["request_id"], "prompt_sha256": r["prompt_sha256"],
             "model": "fixture", "run_config": {"temperature": 0}, "status": "completed",
             "response": json.dumps(gold[r["case_id"]], ensure_ascii=False),
             "input_tokens": 100 if r["mode"] == "natural" else 80,
             "output_tokens": 20, "elapsed_seconds": 1.0} for r in requests]


class LayerEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.corpus = small_corpus()
        self.reqs = ev.make_requests(corpus=self.corpus)
        self.rows = fixture_rows(self.reqs, self.corpus)

    def score(self, rows=None):
        return ev.score_rows(self.rows if rows is None else rows, self.reqs, self.corpus)

    def test_request_scope_repeats_and_hash(self):
        self.assertEqual(11, len(self.reqs))
        self.assertEqual(5, len(ev.make_requests(case_id="static", corpus=self.corpus)))
        repeat = ev.make_requests(2, "history", self.corpus)
        self.assertEqual(12, len(repeat))
        self.assertNotEqual(repeat[0]["mode"], repeat[6]["mode"])
        for r in self.reqs:
            self.assertNotIn("expected", r)
            self.assertEqual(hashlib.sha256((r["system"] + "\x1f" + r["user"]).encode("utf-8")).hexdigest(), r["prompt_sha256"])
        with self.assertRaises(ValueError):
            ev.make_requests(case_id="missing", corpus=self.corpus)
        with self.assertRaises(ValueError):
            ev.make_requests(0, corpus=self.corpus)

    def test_dictionary_and_base_are_charged(self):
        size = ev.sizes(corpus=self.corpus)["history"]["dense_delta"]
        req = next(r for r in self.reqs if r["mode"] == "dense_delta")
        self.assertIn("【参照辞書】\n辞書:定義", req["user"])
        self.assertIn("【基礎資料】\n基点:初期", req["user"])
        self.assertEqual(size["source_chars"], size["body_chars"] + size["dictionary_chars"] + size["baseline_chars"])
        self.assertEqual(size["input_chars"], len(req["system"]) + len(req["user"]))
        self.assertGreater(size["input_utf8_bytes"], size["input_chars"])

    def test_matched_scoring_and_token_totals(self):
        s = self.score()
        self.assertTrue(s["complete"])
        self.assertEqual(1.0, s["by_mode"]["natural"]["accuracy"])
        self.assertEqual(4, s["by_mode"]["natural"]["answers_expected"])
        self.assertEqual(2, s["by_mode"]["dense_delta"]["answers_expected"])
        self.assertEqual(240, s["by_mode"]["natural"]["total_tokens"]["sum"])
        pair = s["paired"]["natural_vs_dense_delta"]
        self.assertEqual(1, pair["paired_expected"])
        self.assertEqual(100, pair["input_tokens"]["base"])
        self.assertEqual(80, pair["input_tokens"]["alt"])
        self.assertEqual(0.2, pair["input_tokens"]["reduction"])
        self.assertEqual(0, pair["base_correct_alt_wrong"])

    def test_incomplete_coverage_and_missing_usage(self):
        rows = copy.deepcopy(self.rows)
        idx = next(i for i, r in enumerate(rows) if ":dense_delta:" in r["request_id"])
        rows[idx].pop("output_tokens")
        summary = self.score(rows)
        self.assertIsNone(summary["by_mode"]["dense_delta"]["total_tokens"]["sum"])
        self.assertFalse(summary["paired"]["natural_vs_dense_delta"]["total_tokens"]["complete"])
        rows.pop(idx)
        summary = self.score(rows)
        self.assertFalse(summary["complete"])
        self.assertIsNone(summary["by_mode"]["dense_delta"]["accuracy"])
        self.assertEqual(0, summary["paired"]["natural_vs_dense_delta"]["paired_received"])

    def test_partial_invalid_and_semantic_loss(self):
        rows = copy.deepcopy(self.rows)
        idx = next(i for i, r in enumerate(rows) if ":dense_delta:" in r["request_id"])
        rows[idx]["response"] = '{"Q01":"42"}'
        s = self.score(rows)
        self.assertEqual(1, s["by_mode"]["dense_delta"]["partial_requests"])
        self.assertEqual(0.5, s["by_mode"]["dense_delta"]["accuracy"])
        self.assertEqual(1, s["paired"]["natural_vs_dense_delta"]["base_correct_alt_wrong"])
        rows[idx]["status"] = "incomplete"
        s = self.score(rows)
        self.assertEqual(1, s["by_mode"]["dense_delta"]["invalid_requests"])
        self.assertEqual(0, s["by_mode"]["dense_delta"]["correct"])

    def test_json_answer_shape(self):
        ids = ["Q01", "Q02"]
        self.assertEqual({"Q01": "42"}, ev.parse_answers('{"Q01":" 42 "}', ids))
        ticks = chr(96) * 3
        self.assertEqual({"Q01": "42"}, ev.parse_answers(ticks + 'json\n{"Q01":"42"}\n' + ticks, ids))
        for raw in ('{"Q01":"42","Q01":"43"}', '{"Q99":"はい"}', '[]', 'explanation {"Q01":"42"}', None):
            self.assertIsNone(ev.parse_answers(raw, ids))
        self.assertEqual({}, ev.parse_answers('{"Q01":42}', ids))

    def test_bad_identity_and_settings_rejected(self):
        for key, value in (("prompt_sha256", "0" * 64), ("model", "different"), ("run_config", {"temperature": 1}), ("model", None), ("request_id", "unknown")):
            rows = copy.deepcopy(self.rows)
            rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.score(rows)
        with self.assertRaises(ValueError):
            self.score(self.rows + self.rows[:1])

    def test_corpus_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "corpus.json"
            path.write_text(json.dumps(self.corpus), encoding="utf-8")
            self.assertEqual(self.corpus, ev.load_corpus(path))
            bad = copy.deepcopy(self.corpus)
            bad["cases"][1]["representations"]["dense_delta"]["baseline"] = ""
            path.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                ev.load_corpus(path)


class LayerCorpusTests(unittest.TestCase):
    def test_repository_corpus_coverage(self):
        corpus = ev.load_corpus()
        reqs = ev.make_requests(corpus=corpus)
        self.assertEqual(5, len(corpus["cases"]))
        self.assertEqual(27, len(reqs))
        self.assertEqual(48, sum(len(c["questions"]) for c in corpus["cases"]))
        self.assertEqual({"state-history", "contract-revision"}, {r["case_id"] for r in reqs if r["mode"] == "dense_delta"})
        summary = ev.score_rows(fixture_rows(reqs, corpus), reqs, corpus)
        self.assertEqual(48, summary["by_mode"]["natural"]["correct"])
        self.assertEqual(20, summary["by_mode"]["dense_delta"]["correct"])
        self.assertEqual(2, summary["paired"]["min_vs_dense_delta"]["paired_expected"])
        # Do not require that a reference mode be shorter on every case.
        sizes = ev.sizes(corpus=corpus)
        self.assertGreater(sizes["transport-contract"]["dense_dict"]["dictionary_chars"], 0)
        self.assertGreater(sizes["state-history"]["dense_delta"]["baseline_chars"], 0)


if __name__ == "__main__":
    unittest.main()
