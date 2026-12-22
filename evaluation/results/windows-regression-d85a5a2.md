# Windows回帰記録

対象: d85a5a2942f92578a02ff36d2cf75bc69c23fc5d
branch: rebuild/kanji-core-identity
日付: 2026-11-29 JST
根拠: ユーザー提示 PowerShell実行ログ（G:\source\repos\kdsl-spec）。

~~~text
git log -1 --oneline
d85a5a2 (HEAD -> rebuild/kanji-core-identity, origin/rebuild/kanji-core-identity) Rebuild KDSL with layered semantic compression, dictionary and data profiles
~~~

| 実行 | 結果 |
|---|---|
| python -m unittest discover -s tools/validator -p "test_*.py" -v | 26/26 OK、0.026s |
| python tools/validator/kdsl_agent_operational_regression.py | PASS scenarios=4 normal=1 approval=1 resume=1 run_changed=1 runtime=unverified |
| python tools/validator/kdsl_run_changed_git_regression.py | PASS git_repository=1 candidates=11 changed=9 excluded=4 clean=1 dirty_changed=1 dirty_unchanged=1 untracked=2 create=1 delete=1 rename=1 restored=1 test_edited=1 test_executed_only=1 committed=1 |

認証情報なしのAPI呼出拒否は意図した負例試験でOK。Python/GitのWindows回帰確認であり、LLM実API・Agent実run・新layered評価の結果ではない。提示ログの範囲外のPython版・Git版・worktree状態は未確認。
