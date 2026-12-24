# blender-mcp-workflow-safety

Claudeに、Blenderを安全に操作してもらうためのスキルです。

Blender MCPやCLIでの編集、削除、一括処理、書き出しを頼んだときに、Claudeがこのルールと確認手順に沿って作業します。

## できること

- 作業に合わせて、MCPとCLIを使い分ける
- 変更の前に、シーンを調べて計画を見せる
- 開いているファイルを変えずに、バックアップを取る
- 件数が想定と違えば、何も変えずに止まる
- 接続先やセーフモードなど、安全のための設定を確認する

## 必要なもの

- Claude Code、またはスキルが使えるClaude
- Blenderと、Blenderに接続するMCP
- CLIを使うときは、Blenderが入ったPCのシェル

入れ方は[スキル集のREADME](../../README.md)を見てください。

## 使い方

ふつうに頼むだけで使われます。

> 使っていないオブジェクトを整理して

> このフォルダの .blend を、まとめてFBXに書き出して

## 注意

- Blender MCPは、Claudeが書いたPythonをBlenderで実行します。大事なファイルは、別の場所にも控えてください。
- 家やアバターの作り方は、ほかのスキルが担当します。
- VRChat、Blender、Unity、Anthropicの公式のものではありません。
