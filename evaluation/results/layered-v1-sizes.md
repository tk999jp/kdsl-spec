# layered-v1 静的サイズ初期計測

対象: layered-v1 corpus blob 0e71de757d36db3543ed093ab95bdbbcde7a6ed8。候補treeの保存内容をJavaScriptで読み戻し、同一rendererで計数。本文・辞書・基点はUnicode code point、UTF-8 bytesも別計測。LLM tokenや正答率の実測ではない。

## 参照費込み文字数

| case | natural | min | dense_old | dense_struct | dense_dict | dense_delta |
|---|---:|---:|---:|---:|---:|---:|
| transport-contract | 562 | 380 | 372 | 374 | 443 | — |
| relation-memory | 837 | 485 | 469 | 293 | 432 | — |
| state-history | 691 | 530 | 522 | 404 | 451 | 455 |
| agent-skill | 498 | 373 | 365 | 345 | 403 | — |
| contract-revision | 894 | 655 | 642 | 657 | 743 | 773 |

基本5方式（5ケース合計）: natural=3482 / min=2423 / dense_old=2370 / dense_struct=2073 / dense_dict=2472。
差分対応2ケースだけの合計: natural=1585 / min=1185 / dense_old=1164 / dense_struct=1061 / dense_dict=1194 / dense_delta=1228。
差分2ケースを基本5ケース合計と比較しない。

## system・質問・区切り込み文字数

| case | natural | min | dense_old | dense_struct | dense_dict | dense_delta |
|---|---:|---:|---:|---:|---:|---:|
| transport-contract | 1087 | 905 | 897 | 899 | 976 | — |
| relation-memory | 1318 | 966 | 950 | 774 | 921 | — |
| state-history | 1098 | 937 | 929 | 811 | 866 | 878 |
| agent-skill | 967 | 842 | 834 | 814 | 880 | — |
| contract-revision | 1388 | 1149 | 1136 | 1151 | 1245 | 1283 |

## 参照費込みUTF-8 bytes

| case | natural | min | dense_old | dense_struct | dense_dict | dense_delta |
|---|---:|---:|---:|---:|---:|---:|
| transport-contract | 1520 | 816 | 808 | 754 | 895 | — |
| relation-memory | 2453 | 1263 | 1247 | 723 | 1012 | — |
| state-history | 1841 | 1188 | 1180 | 824 | 895 | 941 |
| agent-skill | 1206 | 711 | 703 | 643 | 749 | — |
| contract-revision | 2424 | 1411 | 1398 | 1393 | 1559 | 1625 |

## system・質問・区切り込みUTF-8 bytes

| case | natural | min | dense_old | dense_struct | dense_dict | dense_delta |
|---|---:|---:|---:|---:|---:|---:|
| transport-contract | 2769 | 2065 | 2057 | 2003 | 2164 | — |
| relation-memory | 3654 | 2464 | 2448 | 1924 | 2233 | — |
| state-history | 2790 | 2137 | 2129 | 1773 | 1864 | 1930 |
| agent-skill | 2309 | 1814 | 1806 | 1746 | 1872 | — |
| contract-revision | 3560 | 2547 | 2534 | 2529 | 2715 | 2801 |

各denseの採否は同一モデルの意味保持・実投入tokenで判断。単発投入では辞書や基点費のためdense_dict/dense_deltaがminや構造圧縮より長くなり得る。上記ケースは全方式の意味保持をLLMで実証したものではなく、辞書圧縮を常に採用すべきという根拠でもない。

検査: 保存された5ケース/48質問/27request/260回答項目の構造、辞書・基点の明示、ローカルで試験した評価器/試験ファイルのGit blob SHA一致を確認。ローカルPythonの評価器合成fixture試験8件はPASS。実コーパスを含むPython全回帰、実API接続、新方式の実モデル評価はこの時点で未実施。
