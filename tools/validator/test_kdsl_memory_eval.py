"""Cumulative memory fixture/runner regression. No external API use."""
import copy
import json
import unittest

import kdsl_memory_eval as ev


def fake_reply(text, status="completed"):
    return {"model":"fixture","status":status,"response":text,"finish_reason":"stop" if status=="completed" else "length",
            "input_tokens":100,"output_tokens":20,"elapsed_seconds":1.0}


class MemoryEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.case = ev.load_case()

    def run_fixture(self, corrupt=False, stop=False):
        rows = []
        calls = []
        def fake(system,user):
            calls.append((system,user))
            if system != ev.PROBE:
                if stop and len(calls) == 1:
                    return fake_reply("", "incomplete")
                # Synthetic memory marker, not a real world projection.
                return fake_reply("MODEL_MEMORY_" + str(len(calls)))
            point = next(s["point"] for s in self.case["stages"] if s["point"]+"のルノア所持金" in user)
            gold = {q["id"]:q["expected"] for s in self.case["stages"] if s["point"] == point for q in s["questions"]}
            if corrupt and point == "D08":
                gold["Q01"] = "720"
            return fake_reply(json.dumps(gold,ensure_ascii=False))
        ev.evaluate(fake,self.case,{"temperature":0},rows.append)
        return rows,calls

    def test_fixture_numeric_and_version_oracles(self):
        stages = self.case["stages"]
        self.assertEqual(["D01","D04","D06","D08"],[s["point"] for s in stages])
        self.assertEqual([13]*4,[len(s["questions"]) for s in stages])
        self.assertEqual(52,sum(len(s["questions"]) for s in stages))
        expected = [{q["id"]:q["expected"] for q in s["questions"]} for s in stages]
        self.assertEqual(["1200カル","840カル","720カル","720カル"],[e["Q01"] for e in expected])
        self.assertEqual(["12人日","18人日","15人日","14人日"],[e["Q02"] for e in expected])
        self.assertEqual("不明",expected[-1]["Q11"])
        self.assertEqual("はい",expected[-1]["Q12"])
        self.assertNotIn("world-memory@2.0",stages[2]["dictionary"])
        self.assertIn("world-memory@2.0",stages[3]["dictionary"])

    def test_carry_only_generated_memory(self):
        rows,calls = self.run_fixture()
        self.assertEqual(12,len(rows))
        self.assertEqual(24,len(calls))
        self.assertIn("MODEL_MEMORY_1",calls[2][1])
        self.assertNotIn(self.case["stages"][0]["event"],calls[2][1])
        self.assertNotIn('"Q01"',calls[2][1])
        self.assertEqual(ev.digest(rows[0]["update"]["response"]),rows[1]["previous_sha256"])
        self.assertEqual(ev.digest(""),rows[4]["previous_sha256"])
        self.assertNotIn("【参照辞書】",calls[0][1])
        self.assertIn("【参照辞書】",calls[16][1])
        self.assertNotIn("world-memory@2.0",calls[16][1])
        self.assertIn("world-memory@2.0",calls[22][1])

    def test_complete_synthetic_scores_and_costs(self):
        rows,_ = self.run_fixture()
        result = ev.score(rows,self.case)
        self.assertTrue(result["complete"])
        for mode in ev.MODES:
            m = result["by_mode"][mode]
            self.assertEqual(52,m["correct"])
            self.assertEqual(1.0,m["strict_accuracy"])
            self.assertEqual(4,m["valid_probes"])
            self.assertEqual(960,m["cost"]["total_tokens"]["sum"])
            self.assertEqual(8,m["cost"]["total_tokens"]["measured"])

    def test_late_unit_omission_not_rescued(self):
        rows,_ = self.run_fixture(corrupt=True)
        result = ev.score(rows,self.case)
        for m in result["by_mode"].values():
            self.assertEqual(51,m["correct"])
            self.assertEqual(12,m["by_generation"]["D08"]["correct"])
        late = next(o for o in result["outcomes"] if o["point"]=="D08")
        self.assertEqual("unit_missing",late["diagnostics"]["Q01"]["category"])

    def test_stopped_chain_not_counted_complete(self):
        rows,calls = self.run_fixture(stop=True)
        self.assertEqual(9,len(rows))
        self.assertEqual(17,len(calls))
        result = ev.score(rows,self.case)
        self.assertFalse(result["complete"])
        self.assertIsNone(result["by_mode"]["natural"]["strict_accuracy"])
        self.assertEqual(0,result["by_mode"]["natural"]["valid_probes"])
        self.assertEqual(1,result["by_mode"]["natural"]["cost"]["total_tokens"]["measured"])

    def test_tampering_and_order_rejected(self):
        rows,_ = self.run_fixture()
        for field in ("previous_sha256","memory_sha256"):
            bad = copy.deepcopy(rows)
            bad[1][field] = "invalid"
            with self.assertRaises(ValueError):
                ev.score(bad,self.case)
        bad = copy.deepcopy(rows)
        bad[1]["probe"]["prompt_sha256"] = "invalid"
        with self.assertRaises(ValueError):
            ev.score(bad,self.case)
        with self.assertRaises(ValueError):
            ev.score(rows[1:],self.case)
        with self.assertRaises(ValueError):
            ev.score(rows+[rows[0]],self.case)

    def test_reuse_costs_and_break_even(self):
        s = ev.reuse_sizes((1,2,8))["sizes"]["chars"]
        b = s["batch"]
        self.assertEqual(616,b["natural"])
        self.assertEqual(340,b["min"])
        self.assertEqual(58,b["dictionary"])
        self.assertEqual(211,b["reference_body"])
        for row in s["batches"]:
            k = row["count"]
            self.assertEqual(58+211*k,row["dict_saved_once"])
            self.assertEqual(269*k,row["dict_reinjected"])
            self.assertEqual(b["structure"]*k,row["structure"])
        self.assertEqual(1,s["break_even_vs_min"])
        self.assertIsNone(s["break_even_vs_structure"])


if __name__ == "__main__":
    unittest.main()
