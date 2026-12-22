# KDSL Evaluation

仕様ではなく評価資産。過去の結果を新仕様の性能実測と混同しない。

- cases/semantic-data/relation-compression.json: 辞書込み12件の人工fixture。
- results/prior-model-evaluations.md: 以前の実モデル報告と長文A/Bレビューの集計。
- methodology/evaluation.md: 比較手順と限界。
- docs/reviews/kdsl-eval-pilot-01.md、docs/reviews/kdsl-compression-evaluation.md: mainから回収した過去評価。
- examples/kanji/behavior_cases.json: 旧8例を再現用に維持。

過去の実測について生ログ・モデルの正確なbuild・全入力の回収が未完のものは明記する。layered-v1の一部は実モデル評価済み。layered-v2とmemory-v1の実モデル結果は下記参照。

## 主評価：AI間双方向伝達

[AI間指示・RESULT圧縮評価](methodology/ai-exchange.md)を主評価方針とする。送信側の正本参照生成／受信側の正本参照遂行／指定RESULT返却／統括判断／正本非参照直接読解を分離する。既存の固定質問型評価は補助診断として再利用。新規実Agent比較は未実施。

## 補助診断（layered-v1）

- cases/layered/corpus.json: 5ケース、48採点項目、6方式（差分は基点のある2ケースのみ）。
- 1反復27独立リクエスト、260回答項目。旧評価は `--suite legacy`（既定）で維持。
- [比較手順](methodology/layered-evaluation.md)、[Windows回帰記録](results/windows-regression-d85a5a2.md)、[文字数初期計測](results/layered-v1-sizes.md)。
- state-historyのQwen3.5 9B実測は下記結果参照。全5ケース実測は未収録。

## 属性軸比較（layered-v2）

- [state-history-v2.json](cases/layered/state-history-v2.json): 旧6方式を固定＋単位明示／属性軸の2方式。80回答項目/反復。
- [比較手順](methodology/layered-v2.md)
- [v1 Qwen3.5 9B実測](results/layered-v1-qwen35-9b-state-history-20261129.md)
- [Windows回帰37件](results/windows-regression-6fd7b19.md)

## 永続記憶・辞書反復（memory-v1）

- [累積記憶コーパス](cases/semantic-data/memory-v1.json)：3方式×4世代、156回答項目。
- [評価手順](methodology/memory-v1.md)／[辞書反復静的比較](results/reuse-v1-static.md)。
- memory-v1の実測結果は下記参照。既存layered試験の入力・strict採点は変更なし。

## Native・差分追記比較（memory-v2）

- [方法](methodology/memory-v2.md)／[コーパス](cases/semantic-data/memory-v2.json)。
- [layered-v2実測・書式補正](results/layered-v2-qwen35-9b-20261203.md)
- [memory-v1実測・Native OFF単発確認](results/memory-v1-qwen35-9b-20261203-05.md)
- [Native OFF実測・生成記憶診断](results/memory-native-off-20261206.md)。ON同API比較は未実施。
- 永続記憶は応用評価として保存。memory-v3／決定的状態投影の追加開発は保留。

## 製品開発Context（project-context）

[評価手順](methodology/project-context.md)。意味保持・選択読込・異種Agent継続・異常復元・運用負荷を分離計測。実製品採用／実Agent復元は未確認。
