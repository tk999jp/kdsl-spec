"""Closed-scope checks for examples only; not a general KDSL parser."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "examples/semantic-data"
DICT = ROOT / "examples/dictionary"


def read(path):
    return path.read_text(encoding="utf-8")


def top(text, key):
    hits = re.findall(r"^" + re.escape(key) + r": (.+)$", text, re.M)
    if len(hits) != 1:
        raise ValueError("missing or ambiguous " + key)
    return hits[0]


def block(text, key, sep=": "):
    lines = text.splitlines()
    i = lines.index(key + ":") + 1
    out = {}
    for line in lines[i:]:
        if not line.startswith("  "):
            break
        k, v = line.strip().split(sep, 1)
        if k in out:
            raise ValueError("duplicate " + k)
        out[k] = v
    return out


def concepts(text, expected_version):
    if top(text, "辞書") != expected_version:
        raise ValueError("wrong dictionary version")
    return block(text, "概念", "=")


def project(base, events):
    state = block(base, "状態")
    version = top(base, "辞書参照")
    point = top(base, "時点")
    seen = set()
    for event in events:
        event_id = top(event, "事象ID")
        if event_id in seen:
            raise ValueError("duplicate event")
        if top(event, "基点") != point or top(event, "辞書参照") != version:
            raise ValueError("wrong base or version")
        next_point = top(event, "時点")
        if not re.fullmatch(r"D[0-9]+", point) or not re.fullmatch(r"D[0-9]+", next_point) or int(next_point[1:]) <= int(point[1:]):
            raise ValueError("unsupported time order")
        changes = block(event, "変化")
        updated = dict(state)
        for key, change in changes.items():
            if key not in state:
                raise ValueError("unknown field")
            if "→" in change:
                before, after = change.split("→", 1)
                if before != state[key]:
                    raise ValueError("old value mismatch")
                updated[key] = after
            else:
                n = re.fullmatch(r"([+-][0-9]+)(.+)", change)
                v = re.fullmatch(r"(-?[0-9]+)(.+)", state[key])
                if not n or not v or n[2] != v[2]:
                    raise ValueError("unit mismatch")
                updated[key] = str(int(v[1]) + int(n[1])) + v[2]
        state, point = updated, next_point
        seen.add(event_id)
    return point, state


class SemanticDataExamples(unittest.TestCase):
    def setUp(self):
        self.base = read(DATA / "base.kdsl")
        self.event = read(DATA / "event.kdsl")

    def test_dictionary_version_and_old_meaning(self):
        v1 = concepts(read(DICT / "world-v1.kdsl"), "world@1.0")
        v2 = concepts(read(DICT / "world-v2.kdsl"), "world@2.0")
        self.assertEqual(v1["実務信頼"], "能力承認/判断委任可")
        self.assertNotEqual(v1["実務信頼"], v2["実務信頼"])
        with self.assertRaises(ValueError):
            concepts(read(DICT / "world-v2.kdsl"), top(self.base, "辞書参照"))
        with self.assertRaises(KeyError):
            _ = v1["未定義"]

    def test_projection_preserves_unchanged_state(self):
        point, state = project(self.base, [self.event])
        expected = read(DATA / "projection.kdsl")
        self.assertEqual(point, top(expected, "時点"))
        self.assertEqual(state, block(expected, "状態"))
        self.assertEqual(state["ルノア.所持金"], "840カル")
        self.assertEqual(state["一行.食料"], "18人日")
        self.assertEqual(state["ルノア.健康"], "古傷有/活動可")

    def test_invalid_events_rejected(self):
        for bad in (self.event.replace("基点: D01", "基点: D00"),
                    self.event.replace("-360カル", "-360人日"),
                    self.event.replace("依頼関係→", "敵対→"),
                    self.event.replace("world@1.0", "world@2.0"),
                    self.event.replace("時点: D04", "時点: D01")):
            with self.subTest(event=bad), self.assertRaises(ValueError):
                project(self.base, [bad])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            project(self.base, [self.event, self.event])

    def test_dictionary_compression_including_definition(self):
        case = json.loads(read(ROOT / "evaluation/cases/semantic-data/relation-compression.json"))
        d = case["dictionary"]
        defs = concepts(d, top(case["dense"], "辞書参照"))
        expanded = []
        for line in case["dense"].splitlines()[1:]:
            subject, term = line.split(": ", 1)
            expanded.append(subject + ": " + defs[term])
        self.assertEqual(expanded, case["expected"])
        self.assertEqual(expanded, case["min"].splitlines())
        self.assertLess(len(d) + len(case["dense"]), len(case["min"]))
        self.assertLess(len(case["min"]), len(case["natural"]))


if __name__ == "__main__":
    unittest.main()
