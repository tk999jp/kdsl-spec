# 開発Context導入例

~~~text
KDSL正本: /path/to/kdsl-spec/spec/manifest.md
適用: Core/dev-prompt/R1/project-context
適合範囲: Standard
Docs入口: Docs/index.md
State入口: State/current.kdsl
開始/再開: 正本→State→関連Docs→Source/Git/Test照合→残作業
異常中断: State単独信用禁止;dirty/untracked保持;既実装確認→不要再実装回避
更新: 承認済設計変更→Docs;状態変化→State;根拠不足→未確認
委譲: KDSL_PROMPT
報告: KDSL_RESULT必須;成果物指定形式保持
~~~

配置先の実pathへ変更。既存AGENTS.md／Skill・承認境界と統合。製品固有手順・test commandは製品側。上記は権限付与ではない。Profile本文を毎回複製しない。
