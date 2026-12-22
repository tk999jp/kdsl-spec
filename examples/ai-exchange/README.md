# AI→Agent→AI 双方向圧縮例

状態: 査読用作成例／実Agent試験未実施。MidFDの条件・結果報告の構造を参考にした独立人工Task。実MidFDのコード・実績ではない。

## 同一意味の3表現

| 伝達 | 自然文 | min | dense |
|---|---|---|---|
| 指示 | [natural](prompt-natural.txt) | [min](prompt-min.kdsl) | [dense](prompt-dense.kdsl) |
| 結果（仮想報告） | [natural](result-natural.txt) | [min](result-min.kdsl) | [dense](result-dense.kdsl) |

結果例の10 PASS等は仮想報告であり、実行済み証跡ではない。実Agentの報告は実際の試験・変更に従う。

### 静的サイズ

保存本文全体（改行LF、末尾LF、header含む）。UTF-8。正本／AGENTS.md／Skill／API wrapperの量は含まない。token未計測。

| 伝達 | 方式 | 文字数 | UTF-8 byte | 文字削減（自然文比） | byte削減 |
|---|---|---:|---:|---:|---:|
| prompt | natural | 634 | 1452 | 0.00% | 0.00% |
| prompt | min | 437 | 719 | 31.07% | 50.48% |
| prompt | dense | 390 | 606 | 38.49% | 58.26% |
| result | natural | 444 | 1018 | 0.00% | 0.00% |
| result | min | 335 | 593 | 24.55% | 41.75% |
| result | dense | 325 | 543 | 26.80% | 46.66% |

denseは共通判定を一度定義し、各対象に固有の成立条件だけを残す。ANDをORへ変えない。成果物と報告の形式を分離し、報告は技術識別子・変更path・検証状態を保持する。上記は査読用の等価意図の例であり、任意LLM意味同等や実行成功を証明しない。

## 実行用baseline

[task/transfer_policy.py](task/transfer_policy.py) は意図的に不具合を含む2関数、[task/test_transfer_policy.py](task/test_transfer_policy.py) は既存2試験。独立scratch directoryへ両fileをコピー。実projectへ変更を混入させない。Python標準libraryのみ。

受信Agentには [AGENTS.md](AGENTS.md) の例を配置し、正本pathを実値へ置換する。各方式で同じ初期file、正本revision、常設指示、model/設定、tool権限を利用する。各方式のworkspaceを独立させる。実際の上位AI→下位Agentの送信を観測する場合は、下位Agentへ渡した指示と実際の結果を記録する。単なる手動貼付は実Agent委譲の証拠ではない。

手順・採点: [双方向伝達評価](../../evaluation/methodology/ai-exchange.md)。
