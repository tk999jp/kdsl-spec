"""Native API and append-memory regressions (mock only, no actual model calls)."""
import contextlib
import io
import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

import kdsl_lmstudio as native
import kdsl_memory_eval as mem
import kdsl_model_eval as cli
import kdsl_layer_eval as layer

MODEL = "qwen/qwen3.5-9b"
ENDPOINT = native.DEFAULT_ENDPOINT

def result(text="東京", i=20, o=2, r=0):
    return {"model_instance_id":MODEL,"output":[{"type":"message","content":text}],
            "stats":{"input_tokens":i,"total_output_tokens":o,"reasoning_output_tokens":r}}

def model_list(ctx=16384):
    return {"models":[{"key":MODEL,"quantization":{"name":"Q4_K_M"},
                       "capabilities":{"reasoning":{"allowed_options":["on","off"]}},
                       "loaded_instances":[{"id":MODEL,"config":{"context_length":ctx},"engine":"llama.cpp"}]}]}

class NativeTests(unittest.TestCase):
    def test_preflight_context_and_reasoning(self):
        with patch.object(native,"fetch_json",return_value=model_list()) as fetch:
            info = native.preflight(MODEL,None,ENDPOINT,16384,"off",10)
            self.assertEqual(16384,info["config"]["context_length"])
            self.assertTrue(fetch.call_args.args[0].endswith("/api/v1/models"))
            with self.assertRaises(ValueError):
                native.preflight(MODEL,None,ENDPOINT,8192,"off",10)
        with patch.object(native,"fetch_json",return_value={"models":[]}):
            with self.assertRaises(ValueError):
                native.preflight(MODEL,None,ENDPOINT,16384,"off",10)
        with self.assertRaises(ValueError):
            native.preflight(MODEL,None,"https://example.com/api/v1/chat",16384,"off",10)

    def test_native_payload_and_off_verification(self):
        with patch.object(native,"fetch_json",return_value=result()) as fetch:
            row = native.call_model(MODEL,"SYSTEM","USER","fixture",thinking="off",context_length=16384)
        payload = fetch.call_args.args[3]
        self.assertEqual("SYSTEM",payload["system_prompt"])
        self.assertEqual("USER",payload["input"])
        self.assertEqual("off",payload["reasoning"])
        self.assertFalse(payload["store"])
        self.assertNotIn("previous_response_id",payload)
        self.assertEqual(16384,payload["context_length"])
        self.assertEqual("completed",row["status"])
        self.assertIsNone(row["finish_reason"])
        self.assertTrue(row["thinking_off_verified"])
        self.assertEqual(0,row["reasoning_tokens"])
        self.assertEqual(2,row["non_reasoning_tokens"])
        self.assertEqual("inferred_nonempty_below_limits",row["completion_basis"])

    def test_off_not_verified_when_missing_or_positive(self):
        for r in (None,1):
            row = native.parse_native(result(r=r),MODEL,16384,8192,"off")
            self.assertFalse(row["thinking_off_verified"])
            self.assertEqual("incomplete",row["status"])
        x = result()
        x["output"].insert(0,{"type":"reasoning","content":"test"})
        self.assertEqual("incomplete",native.parse_native(x,MODEL,16384,8192,"off")["status"])

    def test_native_boundaries(self):
        for i,o,ctx,category in [(607,7585,8192,"suspected_context_limit"),
                                 (607,8192,16384,"suspected_output_limit"),
                                 (0,8192,8192,"suspected_both_limits")]:
            row = native.parse_native(result(i=i,o=o,r=o-1),MODEL,ctx,8192,"on")
            self.assertEqual("incomplete",row["status"])
            self.assertEqual(category,row["limit_diagnostic"])
            self.assertEqual(category,layer.request_diagnostic(row,None))

    def test_native_model_cli(self):
        with TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            p = Path(d)/"out.jsonl"
            with patch.object(native,"preflight",return_value={"config":{"context_length":16384}}), patch.object(native,"call_model",return_value=native.parse_native(result(),MODEL,16384,8192,"off")) as call:
                self.assertEqual(0,cli.main(["run","--suite","layered-v2","--case","state-history","--api","lmstudio","--model",MODEL,"--thinking","off","--context-length","16384","--out",str(p)]))
            rows = cli.load_jsonl(p)
            self.assertEqual(8,len(rows))
            self.assertEqual(8,call.call_count)
            self.assertEqual("off",rows[0]["run_config"]["thinking_requested"])

class MemoryV2Tests(unittest.TestCase):
    def test_fixture_and_append_chain(self):
        old,new = mem.load_case(),mem.load_case("v2")
        self.assertEqual(5,len(new["modes"]))
        self.assertEqual([s["event"] for s in old["stages"]],[s["event"] for s in new["stages"]])
        rows=[]
        def fake(system,user):
            # Return an independent marker for updates and fixed synthetic answers for probes.
            if system == mem.PROBE:
                point = next(s["point"] for s in new["stages"] if s["point"]+"のルノア所持金" in user)
                obj = {q["id"]:q["expected"] for s in new["stages"] if s["point"]==point for q in s["questions"]}
                obj["Q01"]=obj["Q01"].replace("カル"," カル")
                return {"model":MODEL,"status":"completed","response":json.dumps(obj,ensure_ascii=False),"input_tokens":10,"output_tokens":20,"reasoning_tokens":0}
            return {"model":MODEL,"status":"completed","response":"record-"+str(len(rows)),"input_tokens":10,"output_tokens":20,"reasoning_tokens":0}
        mem.evaluate(fake,new,{"temperature":0},rows.append)
        self.assertEqual(20,len(rows))
        app=[r for r in rows if r["mode"]=="dense_append"]
        accumulated=""
        for row in app:
            self.assertEqual(mem.digest(accumulated),row["previous_sha256"])
            accumulated=mem.merge_memory("dense_append",accumulated,row["update"])
            self.assertEqual(mem.digest(accumulated),row["memory_sha256"])
        self.assertEqual("\n\n".join(r["update"]["response"] for r in app),accumulated)
        scored=mem.score(rows,new)
        self.assertTrue(scored["complete"])
        self.assertTrue(scored["all_probes_valid"])
        for mode in new["modes"]:
            self.assertEqual(48,scored["by_mode"][mode]["correct"])
            self.assertEqual(52,scored["by_mode"][mode]["value_correct"])

    def test_no_semantic_rescue_of_wrong_numeric_or_unit(self):
        for actual in ("840カル","1200円","1200","不明"):
            self.assertNotEqual("format_only",layer.answer_diagnostic("1200カル",actual)["category"])

    def test_memory_native_cli(self):
        with TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            p=Path(d)/"out.jsonl"
            with patch.object(native,"preflight",return_value={"config":{"context_length":16384}}), patch.object(native,"call_model",return_value=native.parse_native(result(),MODEL,16384,8192,"off")) as call:
                self.assertEqual(0,mem.main(["run","--api","lmstudio","--version","v2","--model",MODEL,"--thinking","off","--context-length","16384","--out",str(p)]))
            self.assertEqual(40,call.call_count)
            self.assertEqual(20,len(cli.load_jsonl(p)))

if __name__=="__main__":
    unittest.main()
