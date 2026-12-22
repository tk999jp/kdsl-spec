# KDSL — 漢字圧縮Core

```text
KDSL:=日本語指示／意味情報→漢字語幹／記号／最小制御語へ再構成するLLM直投入可能な漢字圧縮DSL
第一目的:=漢字圧縮
成立条件:=意味保持／判断分岐保持／明示制約保持／直投入可能／人間修正可能
```

## 主要用途

人→AI／AI→AI Agent／Agent→Agentの指示・委譲・情報共有、Agent→統括AIへの結果返却。送受双方の正本参照を標準とし、既存Agentへの互換運用は `AGENTS.md`／Skillで参照と指定KDSL出力を指示する。正本非参照の一般LLMには直接読解を求め、出力指定がなければ回答KDSL化を要求しない。

Agent実行基盤は任意だが、AI間通信はKDSLの主要用途。 [運用配置](docs/usage-placement.md)／[双方向伝達評価](evaluation/methodology/ai-exchange.md)。

継続開発向け任意Profile: [project-context](spec/profiles/kdsl-profile-project-context.md)。Docs／Stateの意味・責務・更新・復元を共通化し、漢字圧縮を手段として利用。製品固有path・仕様・実行環境は保持。

## 最小利用

自然文：

> 共有された材料で判断できる場合は、AI coding toolに調査を丸投げしないでください。

KDSL：

```text
共有材判可→AI丸投禁止
```

開発指示では先頭に `KDSL_PROMPT:` を置き、本文も漢字語幹化する。基本は `mode:min`。`dense` は意味保持を満たし、投入効率に利点がある場合に選択する。

## 責務

- `spec/core/`：漢字圧縮の定義／記法／mode。ここがKDSL本体。
- `spec/dictionary/`：任意共通辞書（意味束・版・参照）。
- `spec/profiles/`：Prompt／Data／Project Context／Agent定義／Skill定義。
- `spec/agent/`：明示Agent runの実行管理（Coreと分離）。
- `evaluation/`：比較fixture・実測記録・評価方法。
- `prompts/kdsl-converter-standalone.md`：単独投入用converter。
- `spec/r1/`：作業結果の簡潔報告。KDSL本体ではない。
- `spec/bridge/`：KDSL-DP／ADPSとの限定境界。KDSL本体を上書きしない。
- `spec/lint/`：変換レビューの観点。形式合格は意味同等の証明ではない。
- `examples/kanji/`：人間が査読する比較例。

参照優先順位と非正本の扱いは `spec/manifest.md`。旧branchの`experimental/`・`templates/`・旧`docs/reviews/`は現行仕様の根拠にしない。

## 圧縮mode

minは自己完結優先。denseは構造統合／意味束／辞書参照／確定基点との差分で意味保持内の投入量を最小化する。辞書なしでも使用可。

## 簡易検査

```bash
python -m unittest discover -s tools/validator -p 'test_*.py' -v
```

この検査は例示・意味分岐・評価器の回帰を確認する。任意LLMの意味同等、Agent完走、実機確認を保証しない。追加のAgent／Git帰属回帰は tools/validator/README.md 参照。

## 起点と採用方針

```text
基点:=39a51b71950340b83f6e525dd1a76724530bb0df
参照:=c49d73a5bc6dfec884068903c9a157fc4ae2edd2
移植:=機能／意味単位の選別
旧main(8c9e4e0):=履歴参照資産
```

現行正本は `main` の manifest。旧mainの資産は統合前commit `8c9e4e0` から参照可能。Release／RT:vは本統合の対象外。
