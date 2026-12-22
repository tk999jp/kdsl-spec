# KDSL 用語（再構築候補）

```text
KDSL:=日本語漢字圧縮DSL
KDSL-Intl:=非漢字派生subset
Core:=言語identity／演算子／mode
profile:=用途別変換規則
min:=通常圧縮
dense:=高圧縮
限定保護:=U明示重大条件の意味消失防止
KDSL_PROMPT:=AI coding／Agent向け圧縮指示先頭block
標準運用:=送受双方KDSL正本参照
互換運用Agent:=AGENTS.md／Skill等でKDSL正本参照＋指定KDSL回答を行う既存AI／Agent
正本非参照受信:=直接読解互換、出力指定なしならKDSL回答不要
KDSL-DP:=ADPS向けAuthoring形式（直接実行不可）
R1／KDSL_RESULT:=作業結果の簡潔報告
project-context:=永続開発知識/状態の共通意味規約
Docs:=承認済要求/設計契約/判断知識
State:=記録された製品開発状態（実装そのものではない）
正本管轄:=判断対象ごとの情報権威
RT:v:=対象環境runtime確認済
```

`Agent`、`P1/P1L`、`K1/PF1`は必要な外部層で使用し、KDSLのidentityへ取り込まない。
