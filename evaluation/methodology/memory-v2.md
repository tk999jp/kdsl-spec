# memory-v2 — 5方式・Native ON/OFF比較

v1の4世代・13問・原事象を保持し、Q04/Q05/Q07/Q10〜Q13を明確化。全体再生成の natural / dense_attr / dense_delta に dense_struct_units（時点別行＋各値単位）と dense_append（初回基礎状態、以後新規事象のみ生成しプログラムが前記憶へ追記）を追加。5×4×13=260回答項目、最大40呼出/反復。既存記録のbyte列をそのまま接頭部として保持。追記出力の意味同等・重複排除は保証しない。汎用KDSL parserは追加しない。

strict採点は従来と同じ。value_correctはstrict＋数値/単位一致の文字列書式差＋v2 fixtureの限定許容値（関係名に正しい定義/版を付記した場合）。誤数値・異単位・単位欠落・未知と否定の混同・誤辞書版は救済しない。v1には許容値を追加しない。旧v1のcompleteは記憶更新完走、all_probes_validは独立probeの有効性。観測済みprobeの値一致率と全計画分母を分離。

## LM Studio Native

GET /api/v1/models で実ロードmodel instance・context_length・reasoning対応・量子化等確認。指定値不一致は実験開始前にエラー。POST /api/v1/chat に system_prompt / input / reasoning / context_length / max_output_tokens / temperature / stream=false / store=false。各呼出独立、過去response_id不使用。OFFは推論token=0かつreasoning item無しを確認、欠測または矛盾は未完了扱い。Native非stream応答に終了理由がないため、上限未満かつ非空messageを暫定completedとする（completion_basis=inferred_nonempty_below_limits）。境界一致は推定上限診断。providerのstop確認ではない。推論token欠測はnull。Chat Completions既定挙動維持。

公式仕様: https://lmstudio.ai/docs/developer/rest/chat / https://lmstudio.ai/docs/developer/rest/list

## 実行

PowerShell、認証環境変数 KDSL_MODEL_API_KEY、ロード済み16384、Qwen3.5 9B。まず従来memory-v1をNative OFFで実施し、次にv2をON/OFF同一条件で比較する。API方式が異なる従来結果との比較は参考値。ON/OFFは両条件Nativeで統一。

~~~powershell
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$out = "memory-v2-native-off-$stamp.jsonl"
python tools/validator/kdsl_memory_eval.py run --version v2 --api lmstudio --model qwen/qwen3.5-9b --thinking off --context-length 16384 --max-output-tokens 8192 --timeout 600 --out $out
if ($LASTEXITCODE -eq 0) {
    python tools/validator/kdsl_memory_eval.py score --version v2 --responses $out --out "memory-v2-native-off-$stamp-score.json"
}
~~~

ONは --thinking on、別名出力。v1は --version v1 で旧質問・方式を維持。layered-v2も kdsl_model_eval.py run --suite layered-v2 --case state-history --api lmstudio --thinking off --context-length 16384 --model qwen/qwen3.5-9b --temperature 0 --max-output-tokens 8192 --timeout 600 --out <new-file> で同様に制御。scoreは従来CLI。実機評価器経由Native OFF runは[実測済](../results/memory-native-off-20261206.md)。Native ON同条件は未実施。CIはmockのみ。
