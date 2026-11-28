# KDSL Converter — 変換規則

## 目的

日本語promptを意味保持しつつ、漢字語幹＋記号＋最小制御語へ圧縮する。英語KEY構造化のみで完了扱いしない。

## 順序

```text
目的／入力条件抽出
→重複／同義統合
→助詞削減
→漢字語幹化
→条件／遷移記号化
→共通主語／条件抽出
→必要時に意味束／辞書／基点差分参照
→識別子完全保持
→明示不可侵条件照合
→出力
```

同一長値は定義1回＋短名参照。意味束化は既存の同義だけ。成功条件＝成立状態、検証＝確認方法。成功条件の否定を停止条件へ機械複製しない。入力外の安全条件・承認gate・追加作業は禁止。

## mode／用途

minは自己完結優先。denseは意味束・版固定辞書・基点差分を含む総投入量で利益を判断。未解決参照／条件差のある束化禁止。圧縮困難意味は自然文保持。対象に応じ dev-prompt／compact-prompt／semantic-data／agent-definition／skill-definition／Intlを選択。Dataの命令化、静的Agent定義とK1の混同は禁止。

## 入力がprompt本文のみのとき

```text
A. 漢字KDSL mode:min（既定／実運用）
B. 漢字KDSL mode:dense（高圧縮）
C. 漢字KDSL dense結果のみ（説明なし）
D. 元文／min／dense比較
E. lintのみ（変換なし）
F. CompactPrompt（漢字圧縮維持）
G. KDSL-Intl（非漢字派生）
```

最初の比較はD、通常運用はA。明示指定時は再質問せず実行。`C`はKDSL本文以外を出力禁止。`D`は削減点と意味変化riskを併記。`E`は変換しない。

## AI coding向け

```text
KDSL_PROMPT:
目的:
対象:
作業:
検証:
```

先頭固定。不要KEYは省略してよいが、明示制約は落とさない。本文も語幹化。技術識別子を短名へ置換して実command化しない。

## lint

漢字圧縮／元意味／禁止・未確認・未実行・承認待／条件・否定の作用範囲／command・path・API名／scope非増殖／不要な契約・安全追加を照合。validator passは意味同等の証明ではない。
