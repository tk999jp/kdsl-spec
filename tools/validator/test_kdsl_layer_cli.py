"""CLI integration regression; all model calls are mocked."""
import contextlib
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import kdsl_layer_eval as layered
import kdsl_model_eval as cli


class LayeredCLIIntegration(unittest.TestCase):
    def test_prepare_score_and_legacy_unchanged(self):
        with TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            root = Path(directory)
            req, legacy_req = root / "requests.jsonl", root / "legacy.jsonl"
            self.assertEqual(0, cli.main(["prepare", "--suite", "layered", "--case", "state-history", "--out", str(req)]))
            requests = cli.load_jsonl(req)
            self.assertEqual(6, len(requests))
            self.assertEqual(0, cli.main(["prepare", "--full", "--out", str(legacy_req)]))
            self.assertEqual(cli.make_requests(full=True), cli.load_jsonl(legacy_req))
            gold = {q["id"]: q["expected"] for c in layered.load_corpus()["cases"] if c["id"] == "state-history" for q in c["questions"]}
            responses, summary = root / "responses.jsonl", root / "score.json"
            cli.write_jsonl(responses, [{"request_id": r["request_id"], "prompt_sha256": r["prompt_sha256"],
                                        "status": "completed", "model": "fixture", "response": json.dumps(gold, ensure_ascii=False)}
                                       for r in requests])
            self.assertEqual(0, cli.main(["score", "--suite", "layered", "--case", "state-history", "--responses", str(responses), "--out", str(summary)]))
            scored = json.loads(summary.read_text(encoding="utf-8"))
            self.assertTrue(scored["complete"])
            self.assertEqual(10, scored["by_mode"]["dense_delta"]["correct"])

    def test_run_uses_shared_backend_and_records_configuration(self):
        gold = {q["id"]: q["expected"] for c in layered.load_corpus()["cases"] if c["id"] == "state-history" for q in c["questions"]}
        reply = {"status": "completed", "model": "fixture", "response": json.dumps(gold, ensure_ascii=False),
                 "input_tokens": 100, "output_tokens": 20, "elapsed_seconds": 0.5}
        with TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            dest = Path(directory) / "responses.jsonl"
            with patch.dict(os.environ, {"KDSL_MODEL_API_KEY": ""}), patch.object(cli, "call_model", side_effect=lambda *a, **k: dict(reply)) as call:
                self.assertEqual(0, cli.main(["run", "--suite", "layered", "--case", "state-history", "--api", "chat",
                                              "--endpoint", "http://127.0.0.1:1234/v1/chat/completions", "--model", "fixture",
                                              "--temperature", "0", "--max-output-tokens", "2048", "--out", str(dest)]))
                self.assertEqual(6, call.call_count)
                self.assertEqual(2048, call.call_args.kwargs["max_output_tokens"])
            rows = cli.load_jsonl(dest)
            self.assertTrue(all(r["run_config"]["suite"] == "layered" and r["run_config"]["case"] == "state-history" for r in rows))
            self.assertEqual(0, cli.main(["score", "--suite", "layered", "--case", "state-history", "--responses", str(dest)]))


if __name__ == "__main__":
    unittest.main()
