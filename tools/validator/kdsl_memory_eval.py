"""Closed-fixture cumulative memory evaluation; no live model calls unless run is selected."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from collections import Counter
from urllib.parse import urlparse

import kdsl_model_eval as backend
from kdsl_layer_eval import parse_answer_object, answer_diagnostic, request_diagnostic

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / "evaluation/cases/semantic-data/memory-v1.json"
RELATION = ROOT / "evaluation/cases/semantic-data/relation-compression.json"
MODES = ("natural", "dense_attr", "dense_delta")
UPDATE = "資料は架空世界の記憶です。前世代記憶と今回事象だけから累積記憶を更新してください。旧時点の状態・根拠・因果・認識・未知・辞書版を保持し、未発生を事実化せず、今回の変更を一度だけ反映。出力は更新済み記憶本文のみ。"
STYLE = {
    "natural": "自然な日本語で自己完結した記憶を記述。",
    "dense_attr": "漢字語幹・記号・主体→属性→時点=値（単位付き）で自己完結した記憶を圧縮。",
    "dense_delta": "漢字語幹・記号・辞書版参照・基礎状態＋順序付き事象差分で累積記憶を圧縮。辞書参照は版を明記。",
}
PROBE = "資料だけに基づき、質問IDをキー、指定形式の短い文字列を値とするJSON objectのみ出力。未記録・根拠不足は不明。"

def load_case():
    c = json.loads(CASE.read_text(encoding="utf-8"))
    if tuple(c["modes"]) != MODES or len(c["stages"]) != 4:
        raise ValueError("unexpected memory fixture")
    return c

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def prompt_hash(system, user):
    return digest(system + "\x1f" + user)

def dictionary(mode, stage):
    return stage["dictionary"] if mode == "dense_delta" else ""

def update_prompt(mode, stage, previous):
    d = dictionary(mode, stage)
    user = ("【参照辞書】\n" + d + "\n" if d else "")
    user += "【前世代記憶】\n" + (previous or "記録なし") + "\n【今回事象】\n" + stage["event"]
    return UPDATE + STYLE[mode], user

def probe_prompt(mode, stage, memory):
    d = dictionary(mode, stage)
    user = ("【参照辞書】\n" + d + "\n" if d else "")
    user += "【更新済み記憶】\n" + memory + "\n【質問】\n"
    user += "\n".join(q["id"] + ": " + q["question"] for q in stage["questions"])
    return PROBE, user

def valid_memory(reply):
    return reply.get("status") == "completed" and isinstance(reply.get("response"), str) and bool(reply["response"].strip())

def call_record(call, system, user):
    result = dict(call(system, user))
    result["prompt_sha256"] = prompt_hash(system, user)
    result["input_chars"] = len(system) + len(user)
    result["input_utf8_bytes"] = len(system.encode("utf-8")) + len(user.encode("utf-8"))
    return result

def evaluate(call, case, config, emit, repeats=1):
    """Only the previous model-generated memory (not source history or probe answers) is carried."""
    for repeat in range(1, repeats + 1):
        shift = (repeat - 1) % len(MODES)
        for mode in MODES[shift:] + MODES[:shift]:
            previous = ""
            for stage in case["stages"]:
                update = call_record(call, *update_prompt(mode, stage, previous))
                memory = update["response"] if valid_memory(update) else None
                row = {"mode": mode, "repeat": repeat, "point": stage["point"],
                       "previous_sha256": digest(previous), "run_config": config,
                       "update": update, "memory_sha256": digest(memory) if memory is not None else None,
                       "probe": None}
                if memory is not None:
                    row["probe"] = call_record(call, *probe_prompt(mode, stage, memory))
                emit(row)
                if memory is None:
                    break
                previous = memory

def score(rows, case, repeats=1):
    stages = case["stages"]
    chains = {}
    configs = set()
    models = set()
    outcomes = []
    for row in rows:
        mode, repeat, point = row["mode"], row["repeat"], row["point"]
        if mode not in MODES or type(repeat) is not int or not 1 <= repeat <= repeats:
            raise ValueError("unexpected mode/repeat")
        key = (mode, repeat)
        index, previous = chains.get(key, (0, ""))
        if index >= len(stages) or previous is None or point != stages[index]["point"]:
            raise ValueError("duplicate, out of order, or stopped chain")
        stage = stages[index]
        update, probe = row["update"], row["probe"]
        if row["previous_sha256"] != digest(previous) or update["prompt_sha256"] != prompt_hash(*update_prompt(mode, stage, previous)):
            raise ValueError("update provenance mismatch")
        memory = update["response"] if valid_memory(update) else None
        if row["memory_sha256"] != (digest(memory) if memory is not None else None):
            raise ValueError("memory checksum mismatch")
        if (memory is None) != (probe is None):
            raise ValueError("probe/memory mismatch")
        if probe is not None and probe["prompt_sha256"] != prompt_hash(*probe_prompt(mode, stage, memory)):
            raise ValueError("probe provenance mismatch")
        configs.add(json.dumps(row["run_config"], sort_keys=True, ensure_ascii=False))
        calls = [update] + ([probe] if probe is not None else [])
        for call in calls:
            if not isinstance(call.get("model"), str) or not call["model"]:
                raise ValueError("missing model")
            models.add(call["model"])
        gold = {q["id"]: q["expected"] for q in stage["questions"]}
        obj = parse_answer_object(probe.get("response"), gold) if probe is not None and probe.get("status") == "completed" else None
        diag = {k: answer_diagnostic(v, (obj or {}).get(k), k in (obj or {})) for k,v in gold.items()} if obj is not None else {}
        outcomes.append({"mode": mode, "repeat": repeat, "point": point, "update_valid": memory is not None,
                         "probe_status": request_diagnostic(probe, obj) if probe is not None else "not_run",
                         "correct": sum(d["exact"] for d in diag.values()), "expected": len(gold),
                         "diagnostics": diag, "memory_chars": len(memory) if memory is not None else None,
                         "memory_utf8_bytes": len(memory.encode("utf-8")) if memory is not None else None,
                         "dictionary_chars": len(dictionary(mode, stage)), "dictionary_utf8_bytes": len(dictionary(mode, stage).encode("utf-8")),
                         "calls": [{k: call.get(k) for k in ("input_tokens","output_tokens","elapsed_seconds","input_chars","input_utf8_bytes")} for call in calls]})
        chains[key] = (index + 1, memory)
    if len(configs) > 1 or len(models) > 1:
        raise ValueError("mixed configurations or models")
    summary = {}
    expected_stages = repeats * len(stages)
    expected_answers = repeats * sum(len(s["questions"]) for s in stages)
    for mode in MODES:
        obs = [o for o in outcomes if o["mode"] == mode]
        calls = [c for o in obs for c in o["calls"]]
        correct = sum(o["correct"] for o in obs)
        returned = sum(o["probe_status"] == "valid_json" for o in obs)
        complete = len(obs) == expected_stages and all(o["update_valid"] for o in obs)
        totals = {}
        for field in ("input_tokens", "output_tokens", "elapsed_seconds"):
            values = [c[field] for c in calls if type(c[field]) in ((int,float) if field == "elapsed_seconds" else (int,)) and c[field] >= 0]
            totals[field] = {"sum": sum(values) if values else None, "measured": len(values), "expected": expected_stages*2}
        paired_tokens = [c["input_tokens"]+c["output_tokens"] for c in calls if type(c["input_tokens"]) is int and type(c["output_tokens"]) is int and min(c["input_tokens"],c["output_tokens"]) >= 0]
        totals["total_tokens"] = {"sum":sum(paired_tokens) if paired_tokens else None,"measured":len(paired_tokens),"expected":expected_stages*2}
        summary[mode] = {"stages_expected":expected_stages,"stages_observed":len(obs),"completed_chain":complete,
                         "valid_probes":returned,"correct":correct,"answers_expected":expected_answers,
                         "strict_accuracy":correct/expected_answers if complete else None,
                         "cost":totals,"by_generation":{s["point"]:{"correct":sum(o["correct"] for o in obs if o["point"]==s["point"]),
                             "expected":len(s["questions"])*repeats,"observed":sum(o["point"]==s["point"] for o in obs)} for s in stages}}
    return {"kind":"cumulative memory evaluation (curated, not semantic proof)","fixture":case["version"],
            "models":sorted(models),"run_config":json.loads(next(iter(configs))) if configs else None,
            "complete":all(x["completed_chain"] for x in summary.values()),"by_mode":summary,"outcomes":outcomes}

def reuse_sizes(counts=(1,2,4,8,16,32)):
    """Repeated 12-record batches; dictionary saved once vs charged per independent request."""
    case = json.loads(RELATION.read_text(encoding="utf-8"))
    # All fixture min rows share one meaning; group by shared value without external dictionary.
    pairs = [line.split(": ",1) for line in case["min"].splitlines()]
    meanings = {v for _,v in pairs}
    if len(meanings) != 1:
        raise ValueError("expected one shared meaning")
    struct = next(iter(meanings)) + ":\n" + "".join("  "+k+"\n" for k,_ in pairs)
    out = {}
    for name, measure in (("chars",len),("utf8_bytes",lambda x:len(x.encode("utf-8")))):
        n,m,s,d,b = map(measure,(case["natural"],case["min"],struct,case["dictionary"],case["dense"]))
        out[name] = {"batch":{"natural":n,"min":m,"structure":s,"dictionary":d,"reference_body":b},
                     "batches":[{"count":k,"natural":k*n,"min":k*m,"structure":k*s,
                                 "dict_saved_once":d+k*b,"dict_reinjected":k*(d+b)} for k in counts],
                     "break_even_vs_min":d//(m-b)+1 if m>b else None,
                     "break_even_vs_structure":d//(s-b)+1 if s>b else None}
    return {"kind":"static repeated-batch sizes; no measured model tokens/cache savings","sizes":out}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    sub.add_parser("sizes")
    run = sub.add_parser("run")
    run.add_argument("--model",required=True)
    run.add_argument("--endpoint",default="http://127.0.0.1:1234/v1/chat/completions")
    run.add_argument("--thinking",choices=("on","off","unknown"),default="unknown",help="observed server setting, not an API switch")
    run.add_argument("--max-output-tokens",type=int,default=8192)
    run.add_argument("--timeout",type=float,default=600)
    run.add_argument("--repeats",type=int,default=1)
    run.add_argument("--out",required=True)
    sc = sub.add_parser("score")
    sc.add_argument("--responses",required=True)
    sc.add_argument("--repeats",type=int,default=1)
    sc.add_argument("--out")
    args = parser.parse_args(argv)
    if args.command == "sizes":
        print(json.dumps(reuse_sizes(),ensure_ascii=False,indent=2))
        return 0
    if not 1 <= args.repeats <= 20:
        parser.error("repeats must be 1..20")
    case = load_case()
    if args.command == "run":
        url = urlparse(args.endpoint)
        if url.scheme not in ("http","https") or url.hostname not in ("localhost","127.0.0.1","::1") or url.username or url.password or url.query or url.fragment:
            parser.error("memory-v1 run expects explicit local Chat Completions endpoint")
        if args.max_output_tokens <= 0 or args.timeout <= 0:
            parser.error("positive output limit and timeout required")
        config = {"fixture":case["version"],"model":args.model,"endpoint":args.endpoint,"temperature":0,
                  "thinking_observed":args.thinking,"max_output_tokens":args.max_output_tokens,"timeout":args.timeout}
        key = os.environ.get("KDSL_MODEL_API_KEY")
        out = Path(args.out)
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open("x",encoding="utf-8") as f:
            def emit(row):
                f.write(json.dumps(row,ensure_ascii=False)+"\n")
                f.flush()
                print(row["mode"],row["repeat"],row["point"],flush=True)
            def call(system,user):
                reply = backend.call_model(args.model,system,user,key,api="chat",endpoint=args.endpoint,
                                          max_output_tokens=args.max_output_tokens,temperature=0,timeout=args.timeout)
                reply["run_config"] = config
                return reply
            evaluate(call,case,config,emit,args.repeats)
        return 0
    result = score(backend.load_jsonl(args.responses),case,args.repeats)
    serialized = json.dumps(result,ensure_ascii=False,indent=2)
    if args.out:
        with Path(args.out).open("x",encoding="utf-8") as f:
            f.write(serialized+"\n")
    print(serialized)
    return 0 if result["complete"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
