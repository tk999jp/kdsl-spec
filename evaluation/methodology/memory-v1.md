# memory-v1 — 累積記憶・辞書反復評価

## 対象

架空世界4世代 D01/D04/D06/D08。natural、dense_attr（属性軸漢字圧縮）、dense_delta（基点＋差分＋版固定辞書）の3条件。各世代13問、最大24 API呼出（更新12＋独立読解12）、156回答項目/反復。

生成手順:
~~~text
初期事象→記憶生成→独立probe
前世代の実生成記憶＋今回事象→更新→独立probe
次世代へ:=実生成記憶のみ
~~~

過去の元事象全文・正解・probe応答は次世代へ渡さない。各呼出は独立Chat Completions。辞書方式は各時点で利用可能な辞書を更新とprobe双方に投入し全費用を計上。v2辞書はD08より前に供給しない。全方式へ同一の今回事象を与えるため、その中の辞書定義と参照辞書に重複が生じることがある。辞書の効果を単独で分離する設計ではなく、表記方式＋辞書利用の比較。

固定質問: 現在所持金/食料/健康/関係/客観経路/主体認識/他者認識/過去所持金/過去因果/今回根拠/旧辞書の未知/新辞書の確定/未発生認識更新。正答は厳密文字列一致、数値・単位診断併記。未更新・未完了時はその世代以降を補完せず停止（他方式は継続）。既存のlayered-v1/v2読解試験とは別実験。

モデルの記憶出力を自然文/属性軸/差分へ指定するが、任意KDSL parserによる形式保証は行わない。出力が指定方式に沿うかは原文で確認する。probe正答は記憶と読取能力の合成結果であり、記憶欠落と読解失敗を完全分離するものではない。生記憶を保存するので誤答時に照合可能。13問は有限の観測であり全意味保持の証明ではない。

## 費用

更新・probeの全入力/生成/総token・時間を別測定、欠測件数を保持。各世代の記憶・辞書文字数/byteを保存（その世代の保存容量候補）。途中停止の低tokenを正常完走と比較しない。静的反復batch試験は保存費と辞書再投入を区別し、LLM token・料金と混同しない。

## 実行

PowerShell / repo root / LM Studio認証済み。Thinkingは実設定を確認して指定（未確認ならunknown）。--thinkingは記録欄でありサーバー設定を変更しない。実行中にモデル・設定を変更しない。

~~~powershell
python tools/validator/kdsl_memory_eval.py sizes
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$out = "memory-v1-$stamp.jsonl"
python tools/validator/kdsl_memory_eval.py run --model qwen/qwen3.5-9b --thinking unknown --out $out
python tools/validator/kdsl_memory_eval.py score --responses $out --out "memory-v1-$stamp-score.json"
~~~

loopbackのChat Completionsに限定、KDSL_MODEL_API_KEYを必要時使用。max output 8192、temperature 0、timeout 600秒が既定。--repeats 3 等はrunとscoreで一致。各世代の記憶/入力hash・更新/probe応答・終了理由をJSONLに保存。scoreは連鎖hash、順序、モデル/設定混在を検査。JSONLの上書き不可。既存実験から独立。CIは合成応答による配線と採点回帰のみで実LLMを呼び出さない。
