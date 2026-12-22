---
name: project-context-resume
description: Resume an existing development task from product Docs, State and observed source/test evidence.
---

format: KDSL
profile: skill-definition
mode: min
language: ja

目的: 製品開発Context照合/残作業復元
正本: AGENTS.md指定KDSL正本→project-context
入力: 今回要求/State/関連Docs/Source/Git/Test
手順: 正本確認→現repo/branch/HEAD/dirty/untracked確認→契約/実装/検証照合→確定/未確認/未完分類→権限内State補正→残作業
禁止: State単独完了断定/未更新による再実装/未push差分破棄/記録による権限拡張
出力: 現在位置/残作業/未確認根拠;実行後指定KDSL_RESULT
