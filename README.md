# vrchat-skills

りょうまが作った、VRChat制作向けのClaudeスキル集です。

## スキル一覧

| スキル | できること |
|---|---|
| [vrchat-house-builder](plugins/vrchat-house-builder/README.md) | VRChatワールド向けの家をBlenderで作る・直すときの設計ルールと確認手順 |
| [vrchat-lighting-and-optimization](plugins/vrchat-lighting-and-optimization/README.md) | VRChatワールドのライトベイクと最適化を設計・診断するときのルールと確認手順 |
| [vrchat-level-design-layout](plugins/vrchat-level-design-layout/README.md) | VRChatの住宅・建築ワールドの間取りと動線を設計・レビューするときのルールと確認手順 |
| [vrchat-udon-debug-and-perf](plugins/vrchat-udon-debug-and-perf/README.md) | VRChatワールドのギミック導入・デバッグ・軽量化・テストを進めるときのルールと確認手順 |
| [vrchat-dimension-and-comfort](plugins/vrchat-dimension-and-comfort/README.md) | VRChatの住宅・建築ワールドの寸法と居心地を設計・検証するときのルールと確認手順 |
| [vrchat-asset-and-shader-selector](plugins/vrchat-asset-and-shader-selector/README.md) | VRChatワールドで使うアセット・シェーダー・最適化ツールを選ぶときの基準と確認手順 |
| [vrchat-release-checklist](plugins/vrchat-release-checklist/README.md) | VRChatワールドのテストから公開前の最終確認までの確認手順 |
| [vrchat-world-ui-design](plugins/vrchat-world-ui-design/README.md) | VRChatワールド内の操作盤や案内パネルを設計するときのルールと確認手順 |

## 入れ方

### Claude Code

最初に1回だけ、このスキル集を登録します。

```
/plugin marketplace add YabusameR/vrchat-skills
```

使いたいスキルを入れます。

```
/plugin install vrchat-house-builder@ryoma-vrchat-skills
/plugin install vrchat-lighting-and-optimization@ryoma-vrchat-skills
/plugin install vrchat-level-design-layout@ryoma-vrchat-skills
/plugin install vrchat-udon-debug-and-perf@ryoma-vrchat-skills
/plugin install vrchat-dimension-and-comfort@ryoma-vrchat-skills
/plugin install vrchat-asset-and-shader-selector@ryoma-vrchat-skills
/plugin install vrchat-release-checklist@ryoma-vrchat-skills
/plugin install vrchat-world-ui-design@ryoma-vrchat-skills
```

### .skill ファイルを使う

[最新のリリース](https://github.com/YabusameR/vrchat-skills/releases/latest)から、使いたい `.skill` をダウンロードして、Claudeのスキル設定画面からアップロードします。

中身はzipです。展開してできるフォルダを `~/.claude/skills/` に置けば、Claude Codeでも使えます。

## スキルの足し方

1. `plugins/<スキル名>/.claude-plugin/plugin.json` と `plugins/<スキル名>/skills/<スキル名>/SKILL.md` を作る
2. `.claude-plugin/marketplace.json` の `plugins` と、上の一覧に足す

## 新しい版の出し方

1. 変えたスキルの `plugin.json` と、`.claude-plugin/marketplace.json` の `version` を上げて、`main` に入れる
2. `marketplace.json` と同じ番号のタグを付けて上げる（例: `git tag v1.1.0` のあと `git push origin v1.1.0`）

GitHub Actionsが全部のスキルを `.skill` にして、リリースに置きます。番号が合わないときは止まります。

## ライセンス

[MIT License](LICENSE) です。
