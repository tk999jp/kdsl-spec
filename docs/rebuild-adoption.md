# 再構築での選別回収

基点: fdb7dcbca60be48c50e7d0cd1bda23e080affdcd
回収元: 8c9e4e0a23f503329009461073dcd9c56c398b84

- Core：原初identity維持、L1〜L5圧縮、辞書任意。
- mainから選別回収：CompactPrompt、Intl、Agent実行層・lint・回帰例／script、R1／RunChanged、Usage Placement Guide、既存評価記録。
- Agentは明示選択runの独立層。通常Prompt/Data/静的定義にK1必須化なし。変更帰属不明時の推測禁止。
- Standalone converterは現Coreに沿って再構成。mainの長い版を無条件移植しない。
- 新規：Dictionary、semantic-data、agent-definition、skill-definition、構造／辞書／状態差分の例示と試験。
- 旧8例と二値比較質問は過去評価の再現用に維持。新圧縮方式は独立fixtureで比較。
- 評価器：OpenAI Responses互換に加え明示Chat Completions endpoint、出力上限、温度、生成／総tokenと経過秒を追加。

非採用：Agent全用途必須化、汎用parser、Packet、Safety Gate Registry、辞書必須化。main変更／merge／releaseは本作業外。
