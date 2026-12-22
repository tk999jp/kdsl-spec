# KDSL Profile — skill-definition

反復する専門知識／作業手順／判断分岐／例外をTaskから独立して漢字圧縮。

~~~text
format: KDSL
profile: skill-definition
mode: min
language: ja
名称: RunChanged確認
識別: run-changed
適用: repo編集run/R1生成
入力: BaselineState/FinalState
手順: 編集前基点取得→作業→終了状態比較
判定: 開始dirty不変/復元→除外;rename→旧新path;delete→旧path
出力: 完全repo相対path全件
未確認: 比較不能→完全一覧断定禁止
~~~

実行条件・対象・例外を保持。KDSL運用指定Skillでは正本参照・送信圧縮・指定結果報告を適用し、Skill自身も漢字圧縮可能。技能は手順であり権限追加ではない。外部参照は利用環境で解決可能にする。SKILL.md等の必須front matter、外部tool名／command／pathを保持し本文のみKDSL化。Skillの存在・呼出・実行済みを混同しない。
