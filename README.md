# vrchat-house-builder

Claudeに、VRChatワールド向けの家をBlenderで作ってもらうためのスキルです。

間取り図からの立体化、玄関・窓・階段などの作り込み、Unityにある家の作り直しを頼んだときに、Claudeがこのルールと確認手順に沿って作業します。

## できること

- 階・部屋・役割ごとにオブジェクトを分け、ドアなど動く物は別にする
- 面取り、法線、重なった面、UVをチェックリストで確認する
- Unityで向きや大きさがずれにくい設定でFBXを書き出す
- Static設定、当たり判定、歩行チェックまで確認する
- 試作して前後の写真を見せ、OKをもらってから保存する

## 必要なもの

- Claude Code、またはスキルが使えるClaude
- Blenderと、Blenderに接続するMCP
- UnityとVRChat SDK（Worlds）。Unityへの配置までClaudeに任せるなら、Unityに接続するMCPも必要です

## 入れ方

### Claude Code

```
/plugin marketplace add YabusameR/vrchat-house-builder
/plugin install vrchat-house-builder@ryoma-vrchat-skills
```

### ファイルだけ使う

`plugins/vrchat-house-builder/skills/vrchat-house-builder` フォルダを、`~/.claude/skills/` にコピーします。

## 使い方

ふつうに頼むだけで使われます。

> この間取り図をもとに、VRChat用の家をBlenderで作って

> Unityにある家の玄関を、Blenderできれいに作り直して

## 注意

- 作業の前に、シーンのバックアップを取ってください。
- 3Dモデルやテクスチャは入っていません。素材を使うときは、それぞれの利用規約を確認してください。
- VRChat、Blender、Unity、Anthropicの公式のものではありません。

## ライセンス

[MIT License](LICENSE) です。
