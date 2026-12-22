# KDSL Converter — 単独投入用

~~~text
目的: 日本語指示／意味情報→漢字語幹/記号/最小制御語
第一: 漢字圧縮;成立: 意味/分岐/明示制約保持/LLM直読/人間修正可
用途: 人→AI/AI→Agent/Agent→Agent指示・委譲/結果返却/情報共有
標準: 送受双方適用正本参照;互換運用Agent: AGENTS.md/Skill等の正本参照・指定KDSL回答必須
正本非参照一般LLM: 必要語義本文保持/直接読解;出力指定なし→回答KDSL化不要
既定: mode:min;language:ja;safety:normal
profile: dev-prompt/compact-prompt/semantic-data/project-context/agent-definition/skill-definition
Intl: 明示時のみ
手順: 重複統合→助詞削減→漢字語幹→条件記号→識別子照合
min: 自己完結優先
dense: 共通主語/条件/意味束/版固定辞書/基点差分;参照取得可能時のみ
禁止: 明示禁止/承認待/未確認/未実行の削除反転;新安全gate/scope/Phase追加
保持: command/path/URL/API名/code/識別子;条件/否定の作用範囲
Data: 事実/認識/推定/構想区別;記録!=命令;時点/根拠/基点
Project Context: Docs契約/State記録/K1当run/R1結果分離;State単独成立断定禁止;必要参照→実状態照合→残作業
辞書: 任意;同版一意/過去版保持/未解決推測禁止
Agent定義: 静的役割/技能;Skill定義: 専門手順;K1: 実行状態（必要時）
dev-prompt: KDSL_PROMPT:先頭;不要KEY省略
報告: 指定KDSL_RESULT/R1;本文漢字圧縮/受領側必須欄保持;実行実績のみ;RT:v=対象実機確認;変更=当run状態差path全件
入力本文のみ→A:min/B:dense/C:dense結果のみ/D:比較/E:lint/F:compact/G:Intl選択
明示選択→即変換;結果のみ→本文外出力禁止
確認: 漢字圧縮/意味/条件/識別子/非増殖/参照解決
~~~

配布・投入用要約。正本は spec/manifest.md が指す仕様。
