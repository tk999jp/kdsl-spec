# KDSL運用（配置例）

~~~text
正本: /path/to/kdsl-spec/spec/manifest.md
適用: Core/dev-prompt/R1;必要時Dictionary/Agent/Skill profile
受信: 適用正本参照→指示解釈→作業
委譲: 他AI/Agent向け指示→KDSL_PROMPT;既定min;dense指定時dense
報告: 最終KDSL_RESULT必須;本文漢字圧縮;受領側必須欄保持
成果物: 依頼指定形式
参照不能相手: 必要語義本文保持;直接読解;出力指定なし→回答KDSL化不要
~~~

`/path/to/kdsl-spec` は配置先の実際の正本checkout pathへ置換する。各Agentで正本・適用profileが読めるように配置する。この例は権限付与やAgent起動指定ではない。実行環境の既存AGENTS.md／Skillと統合して使用する。
