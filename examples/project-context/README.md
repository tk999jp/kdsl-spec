# project-context 導入例

人工例。実製品の適合／実Agent再開成功の証明ではない。

- AGENTS.md: 運用入口・適合範囲・正本所在。実pathへ変更。
- SKILL.md: 必要時の再開手順。既存Skillへの統合可。
- Docs/index.md / Docs/cleanup.kdsl: 設計契約・検証条件。
- State/current.kdsl: 中断後照合済みという仮定の状態例。
- recovery-cases.json: 7件の観測／期待判断の閉じた人工例。
- midfd-mapping.md: 既存MidFDの記録例との対応候補（実file未確認）。
- state-natural.txt / docs-natural.txt: State／Docs例と同一情報の自然文対照。

最小導入は既存AGENTS.mdに正本とState/Docs入口を追加し、必要な記録の責務を対応付ける。全file移動・改名・一括圧縮不要。製品側の既存契約・ID・権限・testを維持。Basic/Standard/Advancedは単一Profileの適合範囲。

## 静的サイズ

State例（LF、末尾LF、KDSL header込み）:
| 表現 | 文字数 | UTF-8 byte |
|---|---:|---:|
| 自然文 | 318 | 724 |
| KDSL min | 295 | 459 |

文字削減7.23%、byte削減36.60%。ID/pathが多い短文ではheader固定費の影響が大きい。token・意味読解・実Agent再開は未実測。正本・参照先読込費は別計測。

Docs例（同じ計測条件、header込み）:
| 表現 | 文字数 | UTF-8 byte |
|---|---:|---:|
| 自然文 | 567 | 1169 |
| KDSL min | 530 | 784 |

文字削減6.53%、byte削減32.93%。関連実装／試験は既存ai-exchangeの意図的不具合baselineを参照する。Stateの観測は別の人工仮定であり、baselineの修正済み実績ではない。

[共通仕様](../../spec/profiles/kdsl-profile-project-context.md)／[評価手順](../../evaluation/methodology/project-context.md)。
