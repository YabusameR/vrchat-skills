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

### .skill ファイルを使う

[最新のリリース](https://github.com/YabusameR/vrchat-house-builder/releases/latest)から `vrchat-house-builder.skill` をダウンロードして、Claudeのスキル設定画面からアップロードします。

中身はzipです。展開してできる `vrchat-house-builder` フォルダを `~/.claude/skills/` に置けば、Claude Codeでも使えます。

## 使い方

ふつうに頼むだけで使われます。

> この間取り図をもとに、VRChat用の家をBlenderで作って

> Unityにある家の玄関を、Blenderできれいに作り直して

## 注意

- 作業の前に、シーンのバックアップを取ってください。
- 3Dモデルやテクスチャは入っていません。素材を使うときは、それぞれの利用規約を確認してください。
- VRChat、Blender、Unity、Anthropicの公式のものではありません。

## 新しい版の出し方

1. `plugins/vrchat-house-builder/.claude-plugin/plugin.json` の `version` を上げて、`main` に入れる
2. 同じ番号のタグを付けて上げる（例: `git tag v1.0.1` のあと `git push origin v1.0.1`）

GitHub Actionsが `.skill` を作って、リリースに置きます。番号が合わないときは止まります。

## ライセンス

[MIT License](LICENSE) です。
