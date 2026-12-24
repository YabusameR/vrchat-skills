---
name: vrchat-lighting-and-optimization
description: VRChatワールド（Unity 2022.3.22f1）のライトベイク、Light Probe / Reflection Probe配置、Occlusion Culling、テクスチャ・マテリアル・ミラー・Post Processingの最適化を設計・診断するスキル。FPS低下や容量肥大化、焼き焦げ・暗転・ミラー内消失のトラブル対応時に適用する。
---

# VRChat Lighting & Optimization Guide

## 1. 優先度順の最適化ルール（この順番で対応）
1. **ライトのBaked化（最大効果）**：動かない光源は `Realtime` を避け `Baked` にする。
2. **オクルージョンカリング（描画負荷削減）**：壁や部屋で視界が遮られる間取りではBakeして「見えないもの」を削る。
3. **テクスチャVRAM削減**：解像度上限と圧縮設定で容量・FPSを同時に改善する。
4. **マテリアル・ドローコール削減**：不要なマテリアル統合と `Dynamic Materials` の整理を行う。
5. **シェーダー・ミラー・Collider・Post Processing調整**：最終ボトルネックを潰す。

## 2. ライトベイク＆プローブ設計
- **対象オブジェクト設定**：
  - 固定された床・壁・建物・大型家具は `Static`（`Contribute GI` 有効）にする。
  - 実行中に動くドア・Pickup・開閉ギミック・後でスイッチで消したいライトはベイク対象から外す。
  - 非表示（`Mesh Renderer` OFF）のオブジェクトは自動的に `Contribute GI` が無効化される点に注意する。
- **Lighting設定の目安（Unity 2022.3.22f1）**：
  - `Realtime Global Illumination`：OFF
  - `Baked Global Illumination`：ON、`Lighting Mode` は `Baked Indirect` 基準
  - `Lightmapper`：`Progressive GPU` で検証し、不安定ならCPUへ切り替える
  - `Lightmap Resolution`：20〜40から開始し、潰れる箇所は `Scale In Lightmap` で局所調整する
  - `Max Lightmap Size`：Quest/Android配慮なら512〜1024（最大2048）、PC向け広域なら2048〜4096
  - `Ambient Occlusion`：ONにして接地面・角の締まりを出す
- **Light Probe Group（アバター・動的物体の暗転防止）**：
  - 部屋ごと・通路・階段の踊り場・出入口付近に配置し、動的オブジェクトの `Light Probes` を `Blend Probes` にする。
- **Reflection Probe（映り込み・空の反射漏れ防止）**：
  - 部屋の中心・目線高さ付近に配置し、室内ではBox Projectionやフォールバック用プローブを検討する。PBR系マテリアルで意図しない空の反射が出る場合は必ず配置してベイクする。
- **UV Overlap対策**：
  - ベイク時の明暗破綻やエラーを防ぐため、ライトマップUV（UV2）の重なりを解消する。

## 3. オクルージョンカリング（Occlusion Culling）
- **設定手順**：
  1. 壁・建物など遮蔽する側を `Occluder Static`、隠される家具・小物を `Occludee Static` に設定する。
  2. 動くドア・Pickup・アニメーションする大型オブジェクトは `Occluder Static` にしない（開けても塞がったままになる事故を防止）。
  3. `Window > Rendering > Occlusion Culling` からBakeし、`Visualization` でカメラを動かして確認する。
- **ミラー対策**：
  - ミラー内でオブジェクトが消える場合は `Turn Off Mirror Occlusion` 等の対処を確認する。

## 4. 容量・VRAM・描画負荷の対策
- **テクスチャ**：
  - `Max Size` は2048以下（小物・プロップは1024以下）を目安にする。
  - `Use Crunch Compression` や圧縮品質設定を活用する（ただしアバター互換性や新Unityバージョンでの挙動に注意）。
- **ミラー＆動画プレイヤー**：
  - ミラーは原則1枚・初期OFF（トグル切替）とし、反射レイヤーを限定する。
  - 動画プレイヤーの乱立を避ける。
- **コライダー＆Post Processing**：
  - `Mesh Collider` を多用せず `Box Collider` 等を優先する。
  - Bloom / Color Grading / Vignette 等は控えめにし、専用レイヤー（VRChat予約レイヤー0〜21を避けた22以降）で管理する。Quest/Androidでは無効化される前提で素のライティングを作り込む。
- **計測と切り分け**：
  - 「ダウンロード容量」と「FPS低下（Draw Call / SetPass Call / GPU負荷）」を分け、`Stats`・`Frame Debugger`・`Profiler`・`VRWorld Toolkit` で原因を特定する。

## 5. 目標目安（PC / Quest・Android意識）
- 圧縮後容量：100MB以内を目標（実測で141MB→49MBのようにテクスチャ・ライトマップ整理が効く）
- ポリゴン目安：全体で約25万トライアングル前後を意識
- 快適性：VRスポーン地点でのフレームレート維持を最優先し、未確認のまま一括仕上げしない

## 6. 完了時チェックリスト
- [ ] 固定光源が `Baked` になっているか
- [ ] 静的建築に `Static` / `Contribute GI` が入り、動的パーツが除外されているか
- [ ] `Light Probe Group` と `Reflection Probe` が配置・ベイク済みか
- [ ] `Occlusion Culling` のBake後に `Visualization` とミラー内表示を確認したか
- [ ] テクスチャの `Max Size`・圧縮と `Dynamic Materials` 数が整理されているか
