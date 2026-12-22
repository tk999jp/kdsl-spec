# MidFD既存運用への対応付け（未適用）

根拠: U提示Task15 KDSL_RESULT、および既存KDSL repoの examples/midfd/docs_state_closeout.after.md。公開MidFD HEAD 8f284e2ee44020e5207c4605fbc3130a9db19730 のtreeでは .codex/state・Docs・AGENTS.md・SKILL.mdの該当fileを確認できなかった。MidPlayer repoは取得不能。ローカル製品の実内容／現状態は未確認。

| 既存記録例 | 管轄候補 |
|---|---|
| .codex/state/current_focus.md | State現在局面 |
| .codex/state/open_questions.md | State未解決／未決案 |
| .codex/state/phase_backlog.md | State残作業（承認済／提案区別） |
| .codex/state/decision_log.md | Docs判断知識への参照または同file内責務区分 |
| .codex/state/tasks/browser-shell-context-menu-integration/progress.md | State対象Task |
| Docs/07_change_log_for_ai.md | 履歴参照。内容の管轄を実file確認後決定 |

配置変更不要。実fileを読み、既存契約とIDを保持して対応付け。Advanced候補だが適合未判定。

## Task15の記述例（過去報告の抜粋、現状態ではない）

~~~text
format: KDSL
profile: project-context
mode: min
種別: State
対象: MidFD Task15 Shell ContextMenu統合
状態: 実機受入待（報告上）
契約基点: 742e3f087c837d739b4d3c6a52f15ca4393ef7dd
完了（報告）:
  F15-01: desktopFolder誤代用廃止
  F15-02: PIDL/COM/HMENU解放是正
  F15-03: 表示/実行/終了要求分離
  F15-04: Shell階層限定転送/選択照合
検証（報告）:
  BrowserShellContextMenuIntegrationTests: 7 PASS
  影響範囲回帰: 161 PASS/0 FAIL/0 SKIP
  dotnet build MidFD.csproj -c Release -r win-x64 -m:1 --no-restore: 0 warning/0 error
未完:
  AC15-1〜5: 実アプリUI/第三者Shell拡張/.lnk実起動等
  BrowserBlankContextMenuCommandTests.Blank_context_copy_current_path_dispatches_and_tracks_busy_state: 20s timeout記録保持
実機: 未確認（STA内Windows Shell API/.lnk生成読取確認報告とは分離）
根拠: U提示Task15 KDSL_RESULT
現Source/Log照合: 未実施
次: AC15-1〜5実機確認候補
~~~

実運用移行では報告の全条件・関連Docs・現在の実状態を確認して確定する。この抜粋を完全移行済としない。
