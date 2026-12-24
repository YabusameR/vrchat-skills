# vrchat-accessory-modeling

Claudeに、VRChatアバター用のアクセサリーをBlenderで作ってもらうためのスキルです。

指輪・髪飾り・メガネ・武器などの制作、手持ちのモデルの検査、FBXの書き出しを頼んだときに、Claudeがこのルールと確認手順に沿って作業します。

## できること

- 指や首の太さを測り、合う寸法を決める
- 輪などの土台、揺れる骨、回転のループをスクリプトで作る
- 原点・スケール・裏返り・面数を検査する
- AI生成モデルを、部品に分けて整える
- FBXに残るPCのユーザー名やフォルダ名を防ぎ、調べる

## 必要なもの

- Claude Code、またはスキルが使えるClaude
- Blender 4.1以降と、Blenderに接続するMCP
- 個人情報の検査を自分で動かすときは、Python

入れ方は[スキル集のREADME](../../README.md)を見てください。

## 使い方

ふつうに頼むだけで使われます。

> このアバターの薬指に合う指輪を作って

> このピアスのFBXに、PCのユーザー名が残っていないか調べて

## 注意

- 作業の前に、`.blend` のバックアップを取ってください。
- 面数と寸法は目安です。Unityでの取り付けは [vrchat-accessory-gimmick-setup](../vrchat-accessory-gimmick-setup/README.md) が担当します。
- 個人情報の検査は、画像の中身や `.blend` の中までは調べられません。
- VRChat、Blender、Unity、Anthropicの公式のものではありません。
