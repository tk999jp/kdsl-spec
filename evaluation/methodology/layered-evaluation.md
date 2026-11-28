# layered-v1 比較手順

## 方式

| mode | 内容 |
|---|---|
| natural | 自然文 |
| min | 自己完結型漢字圧縮 |
| dense_old | 旧方式を模した表記圧縮対照（新規作成。過去実測そのものではない） |
| dense_struct | 共通主語・条件・意味束等の自己完結構造圧縮 |
| dense_dict | 構造＋明示辞書参照（辞書を毎回投入） |
| dense_delta | 辞書＋確定基点＋差分（基点も毎回投入） |

固定ケース: transport-contract（10問）、relation-memory（9問）、state-history（10問）、agent-skill（9問）、contract-revision（10問）。MidPlayer等に着想を得た人工資料であり過去の長文A/B全文や実作品記憶そのものではない。

全5ケース×基本5方式＋基点有2ケース×差分1方式=27リクエスト/反復。質問48項目を基本5方式で評価、差分20項目。回答項目総数260。1ケース・1方式につき質問を一括し、API呼出毎に独立context。反復時は方式順を回転。差分は適用可能なstate-historyとcontract-revisionのみ。全ケース集計と差分2ケース集計を直接比較しない。pairedは同一ケース・同一反復・同一質問だけで比較。

辞書・基点・本文・共通system・質問を毎回供給。参照先未供給の仮想的token削減を計上しない。source_chars=本文＋辞書＋基点（区切り追加前）、input_chars=実際のsystem＋user文字数（API/chat templateの付加分を含まない）。UTF-8 bytesも同様。API input/output usageを実測し、欠測は欠測として記録。保存一回／キャッシュ利用の費用効果は別実験。

## 実行

PowerShellでリポジトリrootから（YOUR_MODELはサーバーで実ロードしたmodel IDへ置換）。

~~~powershell
python tools/validator/kdsl_layer_eval.py
python tools/validator/kdsl_model_eval.py prepare --suite layered --out layered-requests.jsonl
python tools/validator/kdsl_model_eval.py run --suite layered --case state-history --api chat --endpoint http://127.0.0.1:1234/v1/chat/completions --model YOUR_MODEL --temperature 0 --max-output-tokens 2048 --out layered-state-responses.jsonl
python tools/validator/kdsl_model_eval.py score --suite layered --case state-history --responses layered-state-responses.jsonl --out layered-state-score.json
~~~

全ケースはrun/scoreの --case を両方省略し、別出力名を使う。--repeats 3 等はprepare/run/scoreで一致させる。--full は旧legacy専用。Thinkingはprovider対応の --extra-body またはサーバー設定で統一し、サーバー側の設定やモデルrevisionは実験記録へ明記。実モデルは利用者が明示runした時だけ呼ぶ。

prepareには正解欄を入れない。手動チャット比較は各requestのsystemとuserを独立chatに投入し、response原文、request_id、prompt_sha256、model、status（completed/incomplete）、run_config（同一実行設定）、利用可能なinput_tokens/output_tokens/elapsed_secondsをJSONLに保存してscoreできる。手動の設定・prompt実投入の一致は採点器だけでは証明できない。

## 採点

各Qの指定短文字列と一致で正答（前後空白のみ除去、単一JSON fenceは許容）。JSON不正、重複/未知キー、非完了応答はそのrequestを無効。不足キー・非文字列値は未回答として不正答。応答全件受領時のみaccuracyを確定。欠測時はobserved_accuracyと受領件数を区別。モデル名・設定混在、request ID重複、prompt hash不一致は比較拒否。

出力: by_mode/by_case、paired（natural/min等からの正答劣化/改善件数と同一ケースtoken比較）、outcomes（質問別成否）、sizes。token削減はpaired_measuredとcompleteを確認し、未計測をゼロ扱いしない。固定質問の合格は任意LLMでの意味同等・自由レビュー・コード実装・世代劣化耐性を保証しない。新方式が不利な結果も保存する。

## 補助診断とv2

従来のstrict採点を維持したまま、数値・単位・書式・未完了の補助診断を追加。別コーパスlayered-v2の詳細は [layered-v2.md](layered-v2.md)。v1実測は結果記録参照。
