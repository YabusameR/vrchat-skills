# vrchat-lighting-and-optimization

Claudeに、VRChatワールド（Unity 2022.3.22f1）のライティングと最適化を手伝ってもらうためのスキルです。

ライトベイクの設定や、FPS低下・容量の肥大化・暗転・ミラー内でのオブジェクト消失などの相談をしたときに、Claudeがこのルールと確認手順に沿って作業します。

## できること

- 効果の大きい順に、最適化の進め方を決める
- ライトベイク、Light Probe、Reflection Probeの設定を考える
- Occlusion Cullingの設定と確認をする
- テクスチャ、マテリアル、ミラー、Post Processingの負荷を減らす
- 完了時のチェックリストで抜けを確認する

## 必要なもの

- Claude Code、またはスキルが使えるClaude
- UnityとVRChat SDK（Worlds）。Unityの操作までClaudeに任せるなら、Unityに接続するMCPも必要です

入れ方は[スキル集のREADME](../../README.md)を見てください。

## 使い方

ふつうに頼むだけで使われます。

> このワールドのライトベイク設定を見直して

> FPSが低いので、原因を調べて軽くして

## 注意

- 作業の前に、シーンのバックアップを取ってください。
- 数値は目安です。ワールドの広さや対応機種に合わせて調整してください。
- VRChat、Unity、Anthropicの公式のものではありません。
