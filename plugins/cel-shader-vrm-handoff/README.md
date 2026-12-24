# cel-shader-vrm-handoff

Claudeに、アバターの見た目を、BlenderからUnityやVRMへ崩さず渡してもらうためのスキルです。

lilToonの輪郭線切れ、VRMでのテカリ、表情やリップシンクの相談をしたときに、Claudeがこのルールと確認手順に沿って作業します。

## できること

- 輪郭線が切れる原因を分け、輪郭線用の法線を用意する
- lilToonとMToonの差を見て、足りない分をテクスチャへ焼き込む
- 暗いワールドでの見え方を整える
- 母音のシェイプキーを合成し、まばたきを左右に分ける
- VRChatの15種のリップシンクと、VRMの表情を割り当てる

## 必要なもの

- Claude Code、またはスキルが使えるClaude
- Blenderと、Blenderに接続するMCP
- UnityとlilToon。VRMならUniVRMなどの書き出しツール

入れ方は[スキル集のREADME](../../README.md)を見てください。

## 使い方

ふつうに頼むだけで使われます。

> lilToonの輪郭線が角で切れるので直して

> このアバターに、リップシンク用のシェイプキーを作って

## 注意

- lilToonとMToonの見た目は、完全には一致しません。
- VRMへの変換が、素体や衣装の利用規約で認められているか確認してください。
- VRChat、Blender、Unity、Anthropicの公式のものではありません。
