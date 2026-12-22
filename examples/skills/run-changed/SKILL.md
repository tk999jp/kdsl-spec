---
name: run-changed
description: Identify files changed during the current editing run for an R1 result.
---

format: KDSL
profile: skill-definition
mode: min
language: ja

名称: RunChanged確認
識別: run-changed
適用: repo編集run/R1生成
入力: BaselineState/FinalState
手順: 編集前基点取得→作業→終了状態比較
判定: 開始dirty不変/開始状態復元→除外;rename→旧新path;delete→旧path;test直接編集→包含;test実行のみ→除外
出力: 完全repo相対path全件
未確認: 比較不能→完全一覧断定禁止
