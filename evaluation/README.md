# KDSL Evaluation

仕様ではなく評価資産。過去の結果を新仕様の性能実測と混同しない。

- cases/semantic-data/relation-compression.json: 辞書込み12件の人工fixture。
- results/prior-model-evaluations.md: 以前の実モデル報告と長文A/Bレビューの集計。
- methodology/evaluation.md: 比較手順と限界。
- docs/reviews/kdsl-eval-pilot-01.md、docs/reviews/kdsl-compression-evaluation.md: mainから回収した過去評価。
- examples/kanji/behavior_cases.json: 旧8例を再現用に維持。

過去の実測について生ログ・モデルの正確なbuild・全入力の回収が未完のものは明記する。新しいdenseのLLM評価は未実施。

## 新方式比較（layered-v1）

- cases/layered/corpus.json: 5ケース、48採点項目、6方式（差分は基点のある2ケースのみ）。
- 1反復27独立リクエスト、260回答項目。旧評価は `--suite legacy`（既定）で維持。
- [比較手順](methodology/layered-evaluation.md)、[Windows回帰記録](results/windows-regression-d85a5a2.md)、[文字数初期計測](results/layered-v1-sizes.md)。
- 新方式の実モデル結果は未収録。
