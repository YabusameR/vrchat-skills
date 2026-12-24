---
name: vrchat-asset-and-shader-selector
description: VRChatワールド制作（Unity 2022.3.22f1 / Built-in）におけるBOOTH・Unity Asset Storeアセット、シェーダー、最適化ツールの選定・互換性確認を行うスキル。ピンク化・パッケージ競合・非互換トラブル防止時に適用する。
---

# VRChat Asset & Shader Selection Guide

## 1. 導入前の必須互換ルール（厳守）
- **Unityバージョン**：**Unity 2022.3.22f1** 互換であることを確認する（Unity 6 制作前提の情報は使わない）。
- **レンダーパイプライン**：VRChatワールドは **Built-in** 前提。**URP / HDRP 専用**アセットはマテリアルがピンク化するため導入しない。
- **スクリプト種別**：一般Unity向けC#スクリプトではなく、**SDK3 / VCC（またはALCOM）対応・Udon / UdonSharp** 表記のある素材を選ぶ。

## 2. 禁止事項（NGパターン）
- **Post Processing Stack v2 導入時に `Test` フォルダを含めること**：アップロードエラーの原因になる。
- **Android / Quest ビルドで高負荷な透明・カスタムシェーダーを多用すること**：Alpha fill rate 低下・描画破綻を防ぐため、モバイル向けシェーダー（`Mobile/VRChat/Lightmapped` 等）を優先する。
- **権利・出どころ不明な素材を混ぜること**：他ゲームからの抽出素材や市販楽曲は技術面以前に公開停止・規約違反になる。

## 3. 目的別の選定マトリクス
- **BOOTH中心（ギミック・演出・シェーダー）**：
  - 動画プレイヤー：`YamaPlayer` / `VizVid`
  - 必須級ユーティリティ：`QvPen`、`VRCPlayersOnlyMirror`（軽量ミラー）、`SoundproofArea`（防音室）、`imagePad`、入退室ログ
  - シェーダー・光：`Filamented Standard`（Standard置き換え＋ベイクで質感向上）、`LTCGI`（動画プレイヤーの光を周囲に反射）、Quest対応ナイトモード、`RakuraiWaterShader2` / `VRWaterShader2`
- **Unity Asset Store中心（建築・家具量産）**：
  - 建物モジュール・小物群。導入時は必ず Built-in 対応とポリゴン数・テクスチャ解像度を確認する。
- **制作・最適化ツール（導入順）**：
  1. 無料定番：`VRWorld Toolkit`（VCC/ALCOMから導入）、`AssetsCompressor`（画像/モデル/音声一括圧縮）
  2. ステップアップ：`Bakery - GPU Lightmapper`（NVIDIA GPU必須）、`Mesh Combine Studio 2`

## 4. 必須参照ファイル
- シェーダー組み合わせ・競合回避の詳細：`references/shader-and-tool-matrix.md`

## 5. 選定チェックリスト
- [ ] Built-in / Unity 2022.3.22f1 / UdonSharp 互換を確認したか
- [ ] 「自作する造形」と「BOOTH/Asset Storeで済ませるギミック」を切り分けたか
- [ ] 無料定番ツール（VRWorld Toolkit等）で計測してから有料ツールを検討しているか
