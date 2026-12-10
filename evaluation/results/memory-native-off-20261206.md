# Native OFF 累積記憶実測（応用評価）

根拠: ユーザー提示2026-12-06 JSTのPowerShell/score JSON（HEAD efd1916）、2026-12-11 JSTのmemory-v2 3方式12件のupdate.response/probe.response抜粋。Qwen3.5 9B Q4_K_M / llama.cpp、Native、実ロード16384、temperature 0、max output 8192、parallel 4、各方式1回。v1 24/24、v2 40/40呼出完走、全64推論token=0、全probe有効。Native finish_reason=null、completion_basis=inferred_nonempty_below_limits。

| fixture | mode | strict/52 | value/52 | input | output | total | 秒 |
|---|---|---:|---:|---:|---:|---:|---:|
| v1 | natural | 22 | 31 | 3121 | 1042 | 4163 | 16.469 |
| v1 | dense_attr | 24 | 32 | 3152 | 998 | 4150 | 15.031 |
| v1 | dense_delta | 33 | 34 | 4152 | 1228 | 5380 | 18.484 |
| v2 | natural | 24 | 33 | 3453 | 1033 | 4486 | 16.282 |
| v2 | dense_attr | 29 | 37 | 3484 | 997 | 4481 | 14.906 |
| v2 | dense_delta | 36 | 37 | 4484 | 1231 | 5715 | 18.218 |
| v2 | dense_struct_units | 35 | 35 | 3987 | 1271 | 5258 | 18.813 |
| v2 | dense_append | 42 | 42 | 5278 | 1072 | 6350 | 16.750 |

v2 appendはnatural比value +9/52、入力+1825、総+1864。圧縮性能の優位ではない。世代別valueはnatural 10/10/7/6、attr 12/9/9/7、delta 12/9/9/7、units 12/9/8/6、append 12/11/10/9。

生成本文確認: delta/unitsは基礎・差分／時点別行の指定形式を守らず最新状態要約。両方式の所持金は1200→600→480→479、正値1200→840→720→720。D04で初期値・補給原因が消失。appendの基礎数値と変化量は正しいがD01根拠ID E01/S01をE02/S02に変更、読解所持金1200→2400→1080→960、食料12→18→9→9。10誤答=数値5、辞書未定義と否定3、根拠ID1、指定回答「いいえ」対「未発生明記」1。最後の表記差は採点変更なし。実生成抜粋は3方式のみ、全生JSONL未回収。記憶生成と読解の誤りを区別できたが、正本非供給下の生成指示比較でありKDSL仕様準拠生成の性能証明ではない。従来Chat ONとの比較はAPI差あり。Native ON同条件未実施。

位置づけ: 永続データ応用の成果として保存。追加記憶engine・memory-v3は保留。主要研究を正本参照下のAI間指示／結果の漢字圧縮へ戻す。
