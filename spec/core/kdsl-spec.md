# KDSL Specification — 漢字圧縮Core再構築候補

## 定義

```text
KDSL:=日本語の指示／意味情報を漢字語幹／記号／最小制御語へ再構成するLLM直投入可能な漢字圧縮DSL
自然文=>助詞削減＋重複統合＋漢字語幹化＋条件／遷移記号化＋最小制御語化
```

第一目的は**漢字圧縮**。英語KEY化、汎用安全framework化、schema化、証跡管理を目的としない。

```text
第一目的:=漢字圧縮
成立条件:=意味保持／判断分岐保持／明示制約保持／LLM直投入／人間修正可能
最適化:=成立条件内で圧縮を高める
```

「第一目的」は成立条件を破ってよいという意味ではない。

## 利用主体／双方向伝達

KDSLは人→AIに限定しない。AI→AI／AI→Agent／Agent→Agentの作業指示・委譲・情報共有と、Agent→統括AI／人への結果伝達を主要用途とする。送受は固定役割ではなく、各メッセージで交替する。

~~~text
人→AI: 要求／判断／指示
AI→AI／Agent: KDSL圧縮指示／知識
Agent→Agent: 局所Task／委譲／引継情報
Agent→統括AI: KDSL_RESULT／成果物参照
AI↔Data: 圧縮意味情報
~~~

Agent間通信はKDSL本体の用途。Agentの起動・配置・権限・状態管理は外部実行層の責務で、KDSL成立条件ではない。

## 正本参照／受信互換

~~~text
標準運用: 送受双方→適用KDSL正本参照
互換運用Agent: AGENTS.md／Skill等→KDSL正本参照＋指定KDSL回答必須
正本非参照受信: KDSL圧縮文→直接意味解釈
~~~

互換運用Agentとは既存AI／Agent環境にKDSL運用を組み込んだ受信主体。正本を参照できない一般LLMとは区別する。正本・適用profile・辞書等の共有値は実際に参照可能な場合だけ共有済みと扱う。指示／結果をKDSLで送信する側は適用正本に従って漢字圧縮する。受信側は次の委譲・報告時に送信側となる。

正本非参照受信では、漢字語幹・記号・文脈から直接解釈可能なことを互換性の条件とする。必要な非自明語義・基点は本文に定義または展開し、参照不能な意味を省略しない。KDSLを受信したことだけで回答のKDSL化を要求しない。ただし明示の出力指定（AGENTS.md／Skill／当該指示等）は維持する。成果物は指定形式のまま、KDSL_RESULT等の通信部分を圧縮する。正本非参照受信の成立性を標準運用Agentの出力品質と混同しない。

## 本体と派生

```text
KDSL本体:=日本語漢字圧縮
KDSL-Intl:=非漢字言語／ASCII／英語KEYが必要な環境への派生subset
KDSL本体 > KDSL-Intl
```

英語KEY既定化／漢字optional化／Intl本体化は禁止。

## 最小構成

```text
format: KDSL
profile: dev-prompt
mode: min
safety: normal
language: ja
```

既定値を共有済みならheader省略可。ただしAI coding／Agent指示は先頭`KDSL_PROMPT:`を保持。

## 圧縮処理

```text
目的抽出
→重複／同義統合
→助詞削減
→漢字語幹化
→条件／遷移記号化
→共通主語／条件抽出
→必要時に正本値／意味束／辞書参照化
→確定基点との差分化
→明示制約照合
```

KEY翻訳だけで完了禁止。短名は意味明確な日本語を優先し、未定義の一字aliasは禁止。長いhash／path／固定条件の反復は1回定義後に参照。ただし**定義箇所の技術識別子は保持**する。

```text
自然文: 共有された材料だけで判断できる場合はAI coding toolへ調査を丸投げしない
KDSL: 共有材判可→AI丸投禁止

自然文: 移動に成功したリンクだけを削除し、失敗したリンクは残す
KDSL: 移動成功link→src削除／失敗link→src保持
```

## 共通圧縮機構

~~~text
L1:=語彙圧縮（助詞削減／漢字語幹）
L2:=構造圧縮（共通主語／条件／作用範囲）
L3:=意味束（同一意味群定義→再利用）
L4:=辞書参照（定義版／scope固定）
L5:=基点差分（基礎状態／契約＋変化）
~~~

漢字語幹は既知語義を利用する第一段階、明示辞書は固有語義を共有する第二段階。辞書は任意。意味束は構成要素・作用範囲・例外が同じ場合のみ再利用。差分は基点・順序・変更範囲を特定。未解決参照の推測禁止。圧縮困難意味は自然文保持。保存量／全投入token／生成tokenを分離計測。

詳細: spec/dictionary/kdsl-dictionary.md。

## 限定保護

入力で明示された禁止／未確認／未実行／承認待／rollback／revert／data破壊防止／public履歴保護／RT:v条件は削除・反転・弱化禁止。

```text
安全契機:=明示重大条件の意味保持
潜在risk推測→承認gate／停止条件／scope／Phase／architecture追加禁止
通常bug修正→high-risk自動昇格禁止
```

重大かつ即時影響のある追加riskはKDSL本文外に短く指摘し、入力契約へ混入しない。

## 変換禁止

```text
command／path／URL／repo／branch／tag／package／class／method／property／API／file名／拡張子／Windows path／inline code
```

code block原則保持。Uがblock全体を変換指定した場合のみ日本語制御文の変換可。command／path／code／API名は常に保持。

## 外部層との関係

```text
KDSL Core:=共通漢字圧縮
Dictionary:=任意の意味定義／参照
Prompt:=動作契約
Data:=永続意味記憶
Result:=結果証跡
Agent Definition:=静的役割
Skill Definition:=再利用知識／手順
KDSL-DP:=ADPS向けAuthoring形式
R1／KDSL_RESULT:=結果の簡潔報告
Agent実行管理!=KDSL本体
```

KDSL-DP直接実行禁止。KDSL-DP利用時はP1／P1L正規化必須。形式がvalidでも実行許可とは限らない。詳細は`spec/bridge/kdsl-adps-bridge.md`。
