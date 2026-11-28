# layered-v2 — 数値・単位結合の比較

対象は state-history のみ。v1の6方式／共通system／10質問／正解／request ID／prompt SHAを維持し、2方式追加。v1全5ケースは従来の --suite layered で再現可能。

| 方式 | 変更点（構造dense比） |
|---|---|
| dense_struct_units | 元の位置依存行にカル／人日を各値へ復元。それ以外同一 |
| dense_attr | 同じ全状態を主体→属性→時点=値（単位付き）へ転置。期間短縮はせず4時点明示 |

8request/反復、80回答項目。比較は同一ケース、同一設定。dense_struct→dense_struct_units は単位明示の比較、dense_struct_units→dense_attr は属性軸の比較（表記差も伴う）。結果を一般化せず、事前に決めた厳密採点と補助診断で比較する。

## 数値診断

旧strict accuracyは変更しない。完全文字列一致のみ正答（前後空白除く）。追加フィールド request_diagnostic / answer_diagnostics に生回答値・期待値・カテゴリを出す。

- output_limit: provider終了理由 length/max_output_tokens。
- suspected_output_limit: 旧ログで理由なし、未完了かつ生成上限と一致。確定扱い禁止。
- incomplete_or_other / invalid_json_or_keys: その他の未完了・JSON形式不正等。
- numeric_mismatch: 認識数値が不一致。
- unit_missing / unit_mismatch: 数値一致だが単位欠落／異単位。
- format_only: 正規化後の整数・単位一致だがstrict不一致（全角、桁区切り、内部空白、JSON数値型等）。
- missing / non_string / unparsed_quantity / value_mismatch: その他。推測で救済採点しない。

補助診断の対象はこのコーパスの非負整数とカル／人日、単位なし整数。異単位の換算はしない。NFKC正規化は診断のみ。無効requestの全項目を意味誤答と分類しない。

## 実行

PowerShell、repo root、認証環境変数 KDSL_MODEL_API_KEY 設定済。model IDを実際のロード値と照合。Thinking設定はLM Studioで選択して記録し、8方式間で変更しない。

~~~powershell
python tools/validator/kdsl_layer_eval.py --version v2
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$model = "qwen/qwen3.5-9b"
$out = "layered-v2-state-$stamp.jsonl"
$score = "layered-v2-state-$stamp-score.json"
python tools/validator/kdsl_model_eval.py run --suite layered-v2 --case state-history --api chat --endpoint http://127.0.0.1:1234/v1/chat/completions --api-key-env KDSL_MODEL_API_KEY --model $model --temperature 0 --max-output-tokens 8192 --timeout 600 --out $out
python tools/validator/kdsl_model_eval.py score --suite layered-v2 --case state-history --responses $out --out $score
~~~

--repeats 3 で3反復（run/score同一値）。まず現行Thinking設定維持で比較、次に明示OFFで別名fileへ同条件実行。サーバーの実設定を確認できない場合はunknownと記録。--extra-bodyはproviderが対応する場合のみ。モデルAPIへの実接続・v2実測は未実施。

過去v1のJSONLは --suite layered で再採点すると新診断が得られる。新しい出力名を指定し既存scoreを上書きしない。
