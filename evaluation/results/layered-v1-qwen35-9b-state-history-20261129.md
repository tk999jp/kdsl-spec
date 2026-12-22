# Qwen3.5 9B — state-history 初回実モデル評価

対象: 6fd7b190466bf356f5defe9459854d1a5e381470 / layered-v1
日時: 2026-11-29 JST
根拠: ユーザー提示採点JSONおよびPowerShellログ。元response JSONL未回収。各方式1回、各10問。
共通条件: qwen/qwen3.5-9b、LM Studio Chat Completions、temperature=0、extra_body={}。Thinking実設定、context length、量子化、モデルrevision、サーバー版未確認。生成tokenはAPI usageの値。reasoning内訳未確認。

## 2048上限（timeout 120）

| mode | input | output | total | 正答/10 | 無効request | 秒 |
|---|---:|---:|---:|---:|---:|---:|
| natural | 773 | 1903 | 2676 | 10 | 0 | 38.344 |
| min | 724 | 2048 | 2772 | 0 | 1 | 30.765 |
| dense_old | 720 | 2048 | 2768 | 0 | 1 | 29.938 |
| dense_struct | 625 | 2048 | 2673 | 0 | 1 | 30.078 |
| dense_dict | 665 | 2048 | 2713 | 0 | 1 | 30.234 |
| dense_delta | 670 | 2048 | 2718 | 0 | 1 | 30.750 |

5圧縮方式は全てstatus=incomplete、出力上限と生成tokenが一致。min/old/dict/deltaはresponse長0、structはPowerShell表示上81文字（文字コード問題あり、正確な長さは未照合）。finish_reasonは旧評価器未記録。出力打切りが強く疑われるが終了理由の原値は未確認。無効を10件の意味誤答と解釈しない。

## 8192上限（timeout 600）

出力file名: layered-state-qwen35-9b-8192-20261129-083956.jsonl

| mode | input | output | total | 正答/10 | 無効request | 秒 |
|---|---:|---:|---:|---:|---:|---:|
| natural | 773 | 2062 | 2835 | 10 | 0 | 31.375 |
| min | 724 | 2362 | 3086 | 9 | 0 | 33.781 |
| dense_old | 720 | 2307 | 3027 | 9 | 0 | 33.579 |
| dense_struct | 625 | 2106 | 2731 | 6 | 0 | 30.516 |
| dense_dict | 665 | 3923 | 4588 | 6 | 0 | 56.890 |
| dense_delta | 670 | 2366 | 3036 | 10 | 0 | 34.594 |

全6方式有効JSON、全10回答あり。採点は短文字列完全一致（前後空白除く）。

| question | expected | natural | min | old | struct | dict | delta |
|---|---|---|---|---|---|---|---|
| Q01 | 1200カル | ○ | ○ | ○ | × | × | ○ |
| Q02 | 840カル | ○ | ○ | ○ | × | × | ○ |
| Q03 | 720カル | ○ | ○ | ○ | × | × | ○ |
| Q04 | 14人日 | ○ | × | × | × | × | ○ |
| Q05 | はい | ○ | ○ | ○ | ○ | ○ | ○ |
| Q06 | 実務信頼 | ○ | ○ | ○ | ○ | ○ | ○ |
| Q07 | はい | ○ | ○ | ○ | ○ | ○ | ○ |
| Q08 | V01_CH010#S02 | ○ | ○ | ○ | ○ | ○ | ○ |
| Q09 | はい | ○ | ○ | ○ | ○ | ○ | ○ |
| Q10 | いいえ | ○ | ○ | ○ | ○ | ○ | ○ |

入力削減（natural比）: min 6.34%、old 6.86%、struct 19.15%、dict 13.97%、delta 13.32%。
総token（natural比）: min +8.85%、old +6.77%、struct -3.67%、dict +61.83%、delta +7.09%。
deltaはmin比入力7.46%削減、総token1.62%削減、正答9→10。今回唯一自然文と同じ10/10の圧縮方式だが自然文より総tokenは増加。全般的優越の証明ではない。

## 解釈と追試

- struct/dict共通の位置依存表でQ01〜Q04不一致。単位欠落、書式差、実数値誤認を元応答未回収のため区別不能。辞書自体の意味保持失敗とは断定しない。
- 属性軸と位置依存＋単位明示を追加して比較する（layered-v2）。v1入力と正解は変更しない。
- 生成上限8192で現行Thinking維持と明示OFFを別実験。各方式同一設定で比較。モデルの設定が変わっていない保証はログだけでは得られない。反復で再現性確認。
- PowerShellのGet-Contentに -Encoding UTF8 を指定して元JSONL確認。採点器はUTF-8読込済み。
- 結果は固定質問の一回観測。意味同等・圧縮一般性能・実行能力の証明ではない。
