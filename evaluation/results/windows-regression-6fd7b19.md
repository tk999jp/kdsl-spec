# Windows回帰記録

対象: 6fd7b190466bf356f5defe9459854d1a5e381470
branch: rebuild/kanji-core-identity
根拠: ユーザー提示PowerShell実行ログ。2026-11-29 JST。

| 実行 | 結果 |
|---|---|
| python -m unittest discover -s tools/validator -p "test_*.py" -v | 37/37 OK、0.084s |
| python tools/validator/kdsl_agent_operational_regression.py | PASS scenarios=4 normal=1 approval=1 resume=1 run_changed=1 runtime=unverified |
| python tools/validator/kdsl_run_changed_git_regression.py | PASS git_repository=1 candidates=11 changed=9 excluded=4 clean=1 dirty_changed=1 dirty_unchanged=1 untracked=2 create=1 delete=1 rename=1 restored=1 test_edited=1 test_executed_only=1 committed=1 |

git pull --ff-only は d85a5a2→6fd7b19 で成功。ローカルHEADとorigin追跡HEAD一致。追跡fileの変更なし。未追跡 tools/validator/__pycache__/ あり。認証情報なしのAPI呼出拒否は意図した負例試験。

この記録は当該HEADでのWindows回帰確認であり、後続HEADの試験結果・実モデル精度・Agent実run・RT:vを証明しない。
