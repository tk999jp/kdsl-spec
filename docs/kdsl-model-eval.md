# KDSL 実モデル比較 — 小規模の実験手順

この追加ツールは既存の8例から、条件・承認・実機状態の4系統20問を作り、同一のモデル・同一質問で自然文／`min`／`dense`を比較する。

- quick: 各系統から正例／負例を1つずつ選択、8問×3モード＝24回。
- full: 20問×3モード＝60回。`--repeats 3`なら180回。
- 回答は「はい」「いいえ」の二値。正答率・未回答・同一問での劣化件数・APIのinput token実測を集計。
- テストコードのfixtureは**実モデルではない**。fixtureでの全問正解を実モデルの成績として報告しない。
- 今回の質問は引用promptの意味判断のみ。元promptの開発作業や削除操作を実行しない。

```bash
# 1. 実行なしで比較入力を作成（正解は入力JSONLに含めない）
python tools/validator/kdsl_model_eval.py prepare --out /tmp/kdsl_requests.jsonl

# 2. 実モデル呼出し。OPENAI_API_KEYを環境変数に設定した場合のみ可能
# API利用料金が発生。model名は実際に利用可能なモデルを指定すること
python tools/validator/kdsl_model_eval.py run --model YOUR_MODEL --out /tmp/kdsl_responses.jsonl

# 3. 採点
python tools/validator/kdsl_model_eval.py score --responses /tmp/kdsl_responses.jsonl \
  --out /tmp/kdsl_score.json

# 全問: prepare/run/score のすべてに --full を付ける
# 3回反復: prepare/run/score のすべてに --repeats 3 を付ける

# 4. 評価器そのものの回帰テスト（API不要）
python -m unittest discover -s tools/validator -p 'test_*.py' -v
```

**境界・注意:** 既存4系統の二値解釈評価。過去実測の記録は evaluation/results/ を参照。新実装のlive接続は未確認。モデル側の未完了・予期しない回答は正答にしない。JSONLに欠落・異モデル混入・重複・プロンプトのハッシュ不一致があれば、完全な比較成績は出さない。APIのtoken使用量が報告されなければtokenは未計測。比較対象は4例の二値解釈能力に限定され、コード改修品質、全8例の意味同等性、実機検証を証明しない。

## OpenAI互換サーバー（LM Studio／llama.cpp等）

~~~bash
python tools/validator/kdsl_model_eval.py run --full --api chat --endpoint http://127.0.0.1:1234/v1/chat/completions --model YOUR_MODEL --temperature 0 --max-output-tokens 2048 --out results.jsonl
python tools/validator/kdsl_model_eval.py score --full --responses results.jsonl
~~~

サーバーが受ける場合のみ --extra-body でThinking等のprovider固有JSONを指定する。UIでのThinking設定は別途記録し、汎用ON/OFFを仮定しない。loopback以外はAPI key環境変数必須。評価器は生成token・総token・経過秒も集計（欠測件数併記）。reasoning本文は回答に混ぜない。max tokens到達等の未完了は正答扱いしない。過去8例と質問hashは維持。実モデルAPIは自動試験から呼ばない。

## layered評価

新旧dense／構造／辞書／差分を別条件で測る場合は `--suite layered`。旧 `--full` とは別コーパス。詳細は `evaluation/methodology/layered-evaluation.md`。

`--suite layered-v2` はstate-historyの8方式比較。既存 `--suite layered` は旧27request／260回答項目を維持。終了理由を新規ログへ保存し、layered採点で数値・単位診断を追加する。PowerShellでJSONLを読む場合は `Get-Content -Encoding UTF8`。詳細は `evaluation/methodology/layered-v2.md`。

LM Studio Native v1: `run --api lmstudio --thinking on|off --context-length 16384`。実ロード設定を事前取得し、推論tokenを保存。既存API経路を維持。Native終了理由は未提供時に推定扱い。詳細は evaluation/methodology/memory-v2.md。
