---
name: vrchat-asset-and-shader-selector
description: VRChatワールド制作（Unity 2022.3.22f1 / Built-in）におけるBOOTH・Unity Asset Storeアセット、シェーダー、最適化ツールの選定基準を案内するスキル。ピンク化・非互換トラブルの防止や自作範囲の切り分け時に適用する。
---

# VRChat Asset & Shader Selection Guide

## 1. 導入前の必須互換チェック
- **レンダーパイプライン**：VRChatワールドは Built-in 前提。URP / HDRP 専用アセットはマテリアルがピンク化するため避ける。
- **Unityバージョン**：Unity 2022.3.22f1 互換を確認する（Unity 6 制作前提の案内や古いSDK2依存品に注意）。
- **スクリプト種別**：一般C#ではなく Udon / UdonSharp（SDK3 / VCC対応）前提のものを選ぶ。

## 2. プラットフォーム別の住み分け
- **BOOTH（ギミック・演出・シェーダー）**：
  - 動画プレイヤー（YamaPlayer / VizVid）、手書きペン（QvPen）、軽量ミラー（VRCPlayersOnlyMirror等）、防音室（SoundproofArea）、スイッチ、入退室ログ。
  - シェーダー・照明系（Filamented Standard、LTCGI、Quest対応ナイトモード、水面・Skybox系）。
- **Unity Asset Store（建築・家具・小物量産）**：
  - 部屋・建物モジュールやプロップ群。導入前にBuilt-in対応とポリゴン/テクスチャ重さを確認する。

## 3. 最適化・制作支援ツールの導入順
1. **無料定番から固める**：VCC/ALCOM経由の `VRWorld Toolkit`（容量計測・一括圧縮・設定支援）、`AssetsCompressor`（画像/モデル/音声一括圧縮）。
2. **必要に応じて拡張**：標準ベイクや手作業に慣れた段階で `Bakery`、`Mesh Combine Studio 2`、`Object Placement Tool` 等を検討する。

## 4. 選定チェックリスト
- [ ] Built-in / Unity 2022.3.22f1 / VCC・UdonSharp 互換を確認したか
- [ ] 自作する造形と、BOOTH/Asset Storeで済ませるギミックを分離しているか
- [ ] まず無料ツールで計測・圧縮してから有料ツールを検討しているか
