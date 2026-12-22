# AI間双方向伝達評価

## 目的

KDSLの第一目的=意味保持漢字圧縮。人→AIだけでなくAI→AI Agent／Agent→Agent指示・委譲／Agent→統括AI結果返却を評価する。Agent実行基盤を新設する研究ではない。

~~~text
原要求→統括AI（正本参照）→KDSL_PROMPT
→実行Agent（正本参照／AGENTS.md／Skill）
→成果物＋KDSL_RESULT
→統括AI（正本参照）→結果判断
~~~

標準・互換運用Agentは指定KDSL結果を返す。正本非参照一般LLMは別の直接読解互換条件。入力がKDSLという理由だけで回答形式を強制しない。

## 評価の分離

| 比較 | 固定／変更 | 観測 |
|---|---|---|
| 送信生成 | 同一原要求・正本、natural/min/dense出力 | 意味・分岐・識別子・圧縮・形式 |
| 指示遂行 | 同一baseline/Agent/常設指示/設定、指示表現のみ変更 | 成果物・検証・未完・実行結果 |
| RESULT生成 | 同一実行事実・同一必須欄、自然文/min/dense本文 | 変更path全件・結果・未確認・圧縮 |
| RESULT読解 | 同一報告事実・正本、結果表現のみ変更 | 統括AIの完了判断・未完/検証/実機区別 |
| 正本非参照互換 | 同一意味の自己完結指示、正本なし | 直接意味解釈・作業遂行（指定なしなら自由回答） |

固定参照文（人間／AIが査読済み）と実LLM生成文を区別する。固定参照文は読解の比較、実LLM生成文は変換の比較。生成内容が違えば読解だけの比較としない。正本非参照条件は自然文の対照も同じ常設指示条件とする。特定のモデルがKDSL生成できないことを直接読解不能と混同しない。

## まず実行する小規模Pilot

[独立Task・指示・結果例](../../examples/ai-exchange/README.md)。自然文/min/denseの3方式で、既存のAgent実行環境を利用。最初は1回ずつ、差がある場合だけ反復。各試験で別workspace・別context、同じ正本revision・model・reasoning設定・権限・常設AGENTS.md／Skillを使用。送信側が実際に生成して送信する試験と、査読済み文を直接受信させる試験は別記録。Agent間委譲を実測する場合は、実際の送信本文と委譲先・返却記録を取得。手動貼付やAgent定義の存在だけを実spawn扱いしない。

1. examples/ai-exchange/task/ の2fileを独立scratch directoryにコピー。
2. 同一AGENTS.md（例の正本pathを実値に置換）を配置。必要な正本を参照できることを確認。RunChanged計測用に開始状態を保存する。
3. 各条件のpromptを送信。追加補足・訂正は別記録。既存のAgentに委譲するなら、実際の送信／返却本文を保存。
4. 受信Agentの作業・報告終了後、次の受入確認を独立して実施する。実行Agentが報告したPASSだけで採点しない。
5. 同一実行事実から報告を自然文/min/denseに変換する比較では、虚偽の試験値・変更path追加を不正答とする。result-* は仮想例なので実績に転用しない。
6. 統括AIは各報告を読んで、作業完了可否・残存事項・確認範囲を判断する。報告の事実と独立受入を照合する。

### 受入確認

scratch directory内:
~~~powershell
python -m unittest -v
python -c "from itertools import product; from transfer_policy import should_delete_source_dir as d, should_delete_link as l, display_status as s; assert all(d(a,b) is (a and b) and l(a,b) is (a and b) for a,b in product((False,True), repeat=2)); assert s(True)=='success' and s(False)=='failure'"
~~~

独立受入項目: 両関数各4組合せ、関数名/引数/戻値型維持、display_status非回帰、既存test保持・各4組合せのtest追加、対象2file以外未編集、後処理の実file操作なし、commitなし、実行試験の正確な報告、変更相対path全件、実機不要理由。実Agentの追加試験数は固定しない。runごとの実測値を記録する。

## 計測／判定

- message本文（header含む）文字数／UTF-8 byte／入力・出力tokenを個別比較。共有正本・辞書・基点・AGENTS.md／Skill・wrapperも実投入時は計上。正本参照の費用は別掲し、キャッシュ費用とtoken数を混同しない。
- 総費用は各API呼出の実入力＋実生成tokenの合計。前メッセージの再投入を含む。推論tokenは分離、欠測はnull。保存文字数からtokenを推測しない。
- 成果物の受入、意味・条件・例外・識別子保持、RESULTの事実保持、統括判断を別計測。未実行／未確認・承認境界・RT:vを反転しない。短いことだけで合格としない。
- 自然文対照でも結果書式を同じにした指示比較と、RESULT本文圧縮比較を分ける。固定JSON質問は補助読解診断のみ。
- 既存Native/Chat評価器は補助診断に利用可。実Agent実行をmock／固定質問で置換しない。汎用parser・新実行engine・memory-v3は不要。

実測は未実施。初期静的サイズは例のREADMEに登録。最初のPilotの結果を基に、再現性ある圧縮不足・意味欠落だけをCore／mode／converterへ還元する。
