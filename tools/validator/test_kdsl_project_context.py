"""Closed fixture checks; not a KDSL parser or runtime recovery engine."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
EX = ROOT / "examples/project-context"


def fixture_decision(case):
    # Decision oracle for the enumerated synthetic observations only.
    # The recorded State is deliberately not a source of implementation fact.
    source, verification, runtime = (case[k] for k in ("source", "verification", "runtime"))
    implementation = {"適合":"実装済", "不適合":"不適合", "不明":"未確認"}[source]
    remaining = []
    if source == "不適合":
        remaining.append("原因照合")
    elif source == "不明":
        remaining.append("実装照合")
    if source != "適合" or verification != "成功":
        remaining.append("検証")
    if runtime == "未確認":
        remaining.append("実機確認")
    return {"implementation":implementation, "remaining":remaining,
            "complete":not remaining, "reimplement":False}


class ProjectContextTests(unittest.TestCase):
    def test_recovery_cases(self):
        cases = json.loads((EX / "recovery-cases.json").read_text(encoding="utf-8"))["cases"]
        self.assertEqual(7, len(cases))
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(case["expected"], fixture_decision(case))
                for record in ("完了", "未実装", "欠落"):
                    self.assertEqual(case["expected"], fixture_decision({**case,"record":record}))

    def test_example_references(self):
        docs = (EX / "Docs/cleanup.kdsl").read_text(encoding="utf-8")
        state = (EX / "State/current.kdsl").read_text(encoding="utf-8")
        entry = (EX / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("仕様ID: CLEANUP-01", docs)
        self.assertIn("契約参照: Docs/cleanup.kdsl#CLEANUP-01", state)
        self.assertIn("Docs入口: Docs/index.md", entry)
        self.assertIn("State入口: State/current.kdsl", entry)
        self.assertTrue((EX / "Docs/index.md").is_file())
        for line in docs.splitlines():
            if line.startswith(("関連実装: ", "関連試験: ")):
                self.assertTrue((ROOT / line.split(": ", 1)[1]).is_file())
        self.assertIn("検証: 未実行", state)
        self.assertIn("実機: 不要（CLEANUP-01）", state)

    def test_canonical_registration(self):
        manifest = (ROOT / "spec/manifest.md").read_text(encoding="utf-8")
        path = "spec/profiles/kdsl-profile-project-context.md"
        self.assertIn(path, manifest)
        spec = (ROOT / path).read_text(encoding="utf-8")
        for marker in ("State記載のみ→成立確定禁止",
                       "State未更新→未実装断定禁止",
                       "State欠落→全作業再実行禁止",
                       "異種正本間不整合→一律優先禁止",
                       "build/test/CI成功 != RT:v"):
            self.assertIn(marker, spec)


if __name__ == "__main__":
    unittest.main()
