# KDSL Lint — 簡潔チェック

## 必須

- 漢字圧縮が第一。KEY日本語化だけではなく本文も語幹化。
- 意味・数量・条件・否定の作用範囲・判断分岐を保持。
- 明示禁止／未確認／未実行／承認待／rollback・revert／data・public保護／RT:vを弱化しない。
- command／path／URL／branch／tag／API名／inline codeを変換しない。
- 入力外の承認gate／停止条件／Phase／architecture／hardeningを追加しない。
- 同義反復を統合。長値定義を繰り返さない。曖昧一字aliasは禁止。
- `→`の条件と手順、`/`の並列と選択を混同しない。
- min／denseの違いが本文の圧縮に現れている。
- denseの意味欠落を文字数減少だけで正当化しない。
- AI coding／Agent指示では`KDSL_PROMPT:`を先頭に置く。
- 標準・互換運用Agentは適用正本参照、指定KDSL回答保持。正本非参照の一般LLMへの直接読解性は別確認。
- RESULT本文も漢字圧縮。必須欄・変更path全件・未完／実機／検証状態・識別子を保持。
- R1で未実行を実行扱い、test成功をRT:v扱いしない。

## 辞書／構造／差分

- 共通主語・条件の作用範囲、例外保持。
- 辞書定義一意、参照版・scope解決、未知語推測確定なし。
- 差分基点／適用順／旧値／単位保持、重複適用なし。
- Data／静的定義／K1／Result責務分離。
- 辞書・基点・常設規則込み投入量を比較。

## 検査の限界

```text
形式lint pass != 意味同等
文字数削減 != token削減
概念marker保持 != 判断分岐完全保持
サンプル回帰pass != 任意LLM実効性
CI pass != U承認／RT:v
```

異常を見つけた場合は、依頼scope内の修正を優先し、未依頼の高負荷frameworkを増設しない。
