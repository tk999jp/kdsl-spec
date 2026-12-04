# layered-v2 Qwen3.5 9B — state-history

根拠: ユーザー提示実行ログ（2026-12-03 JST、layered-v2-state-20261203-062242.jsonlとscore JSONの診断表示）。commit 5f3cb29時点の評価器、各方式1回、Chat Completions、temperature 0、max output 8192、timeout 600。Thinking実設定は当該run未記録。元JSONL未回収。8方式全10項目回答、正常JSON。

| mode | strict/10 | 数値書式補正/10 | input | output | total | 秒 |
|---|---:|---:|---:|---:|---:|---:|
| natural | 10 | 10 | 773 | 1903 | 2676 | 27.141 |
| min | 9 | 10 | 724 | 2362 | 3086 | 33.000 |
| dense_old | 9 | 10 | 720 | 2307 | 3027 | 32.656 |
| dense_struct | 6 | 10 | 625 | 2106 | 2731 | 32.141 |
| dense_dict | 6 | 10 | 665 | 3923 | 4588 | 56.562 |
| dense_delta | 10 | 10 | 670 | 2366 | 3036 | 33.188 |
| dense_struct_units | 10 | 10 | 637 | 1953 | 2590 | 28.015 |
| dense_attr | 6 | 10 | 661 | 4564 | 5225 | 65.813 |

min/oldのQ04、struct/dict/attrのQ01〜Q04はすべて数値・単位一致、空白差のみ（1200 カル、840 カル、720 カル、14 人日）。v1の6/10を実数値誤認と解釈する根拠なし。v1生応答未回収なのでv1自体の再採点とは区別。v2で全80回答が数値書式補正後一致。単位明示型は自然文比input -17.59%、total -3.21%、min比total -16.07%。struct比入力+12、生成-153、総-141。正答率改善は書式一致の改善であり意味精度の改善とは断定しない。各方式1回、一般化不可。
