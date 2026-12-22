# Validator / evaluation

正本は spec/。validatorは補助。検査合格は意味同等・権限・任意LLMの実効性・RT:vの証明ではない。

~~~bash
python -m unittest discover -s tools/validator -p 'test_*.py' -v
python tools/validator/kdsl_agent_operational_regression.py
python tools/validator/kdsl_run_changed_git_regression.py
~~~

二値評価器: docs/kdsl-model-eval.md。外部モデルを自動試験から呼ばない。Agent/R1の個別lintは各scriptの --help を参照。新辞書・状態投影の試験は閉じた例示用であり、任意KDSLの汎用parserではない。

新方式比較: `python tools/validator/kdsl_layer_eval.py` で静的サイズ集計。`kdsl_model_eval.py prepare/run/score --suite layered` で固定質問の実モデル比較。`evaluation/methodology/layered-evaluation.md` 参照。

`kdsl_layer_eval.py --version v2` で属性軸比較サイズ、`kdsl_model_eval.py prepare/run/score --suite layered-v2` で新8方式比較。旧コーパスは変更なし。

## 再構築CI

`rebuild/kanji-core-identity` へのpushでLinux/WindowsのPython 3.12回帰を実行する。対象はcompile・unittest・Agentシナリオ・実Git帰属・v2静的サイズ。外部LLMへ接続しない。CI合格は実モデル評価・Agent実run・RT:vとは区別する。

`kdsl_memory_eval.py sizes` は辞書反復静的容量、`run/score` は4世代累積記憶の更新＋独立probe評価（明示run時のみLM Studio等loopback APIへ接続）。詳細は evaluation/methodology/memory-v1.md。

Native API: `kdsl_lmstudio.py`、`kdsl_model_eval.py run --api lmstudio --thinking off --context-length 16384`、`kdsl_memory_eval.py run --api lmstudio --version v2`。明示ON/OFF・実ロード設定確認・推論token計測。v1のCLI既定維持。詳細は evaluation/methodology/memory-v2.md。

project-contextの回帰は閉じた例の参照・語義・状態復元判定を検査。汎用parserや実製品の品質保証ではない。詳細は evaluation/methodology/project-context.md。
