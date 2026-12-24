# vrchat-accessory-gimmick-setup

Claudeに、アクセサリーやギミックを、VRChatアバターに付けてもらうためのスキルです。

取り付け、ON/OFF、持ち替え、ワールド固定や、位置がずれるなどの相談をしたときに、Claudeがこのルールと確認手順に沿って作業します。

## できること

- Modular AvatarのBone Proxyで、元のアバターを変えずに付ける
- ON/OFFやRadialのメニューを作る
- 持ち替え、置いて戻す、回転などを、役割を分けて組む
- 症状から、ずれや震えの原因を探す
- BOOTHなどで配布する前の確認をする

## 必要なもの

- Claude Code、またはスキルが使えるClaude
- UnityとVRChat SDK（Avatars）、Modular Avatar
- 動作確認にはGesture Manager
- Unityの操作までClaudeに任せるなら、Unityに接続するMCP

入れ方は[スキル集のREADME](../../README.md)を見てください。

## 使い方

ふつうに頼むだけで使われます。

> この指輪を右手の薬指に付けて、メニューでON/OFFできるようにして

> 持ち替えると武器の位置がずれるので直して

## 注意

- 作業の前に、シーンとPrefabのバックアップを取ってください。
- アクセサリーの形や書き出しは [vrchat-accessory-modeling](../vrchat-accessory-modeling/README.md) が担当します。
- VRChat、Blender、Unity、Anthropicの公式のものではありません。
