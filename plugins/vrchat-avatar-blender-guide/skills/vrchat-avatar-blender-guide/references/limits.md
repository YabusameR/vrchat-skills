# VRChatアバターの数値と名前

2026年12月に公式ドキュメントで確認した値。変わることがあるので、公開直前や数値がぎりぎりのときは公式ページを見直す。
- ランク: https://creators.vrchat.com/avatars/avatar-performance-ranking-system/
- 最適化: https://creators.vrchat.com/avatars/avatar-optimizing-tips
- モバイルの制限: https://creators.vrchat.com/platforms/android/quest-content-limitations

全体のランクは、**一番悪い項目**で決まる。面数がGoodでも、テクスチャがPoorならPoorになる。

## 上限（Excellent / Good / Medium / Poor）

| 項目 | PC | モバイル（Quest / Android / iOS） |
|---|---|---|
| 三角面 | 32,000 / 70,000 / 70,000 / 70,000 | 7,500 / 10,000 / 15,000 / 20,000 |
| テクスチャメモリ (MB) | 40 / 75 / 110 / 150 | 10 / 18 / 25 / 40 |
| Skinned Mesh | 1 / 2 / 8 / 16 | 1 / 1 / 2 / 2 |
| ボーン | 75 / 150 / 256 / 400 | 75 / 90 / 150 / 150 |
| PhysBoneコンポーネント | 4 / 8 / 16 / 32 | 0 / 4 / 6 / 8 |

マテリアルスロットなど、ここにない項目は公式ページで確認する。

## 目標の決め方
- **PC**: 70,000を1でも超えるとVery Poor。公式の推奨はSkinned Mesh 1つ、通常のMesh 3つまで。
- **モバイル**: 目標は**15,000以下（Medium）**。20,000は「Poorの上限」であって安全圏ではない。初期設定ではPoor以下が他の人に表示されない。
- モバイルでVery Poorになると、個別に表示してもらっても、PhysBone・Contact・Constraintが外される。

## モバイルで使えないもの
- シェーダーは `VRChat/Mobile` のみ。トゥーンは Toon Standard か Toon Lit。**lilToonは不可**。
- Cloth、ライト、カメラ、AudioSource、Dynamic Bone、Rigidbody、Collider、Joint、UnityのConstraint（VRChat Constraintを使う）。

## リップシンク（15種）
`vrc.v_` に次を付ける:
`sil` `pp` `ff` `th` `dd` `kk` `ch` `ss` `nn` `rr` `aa` `e` `ih` `oh` `ou`

この名前は自動割り当てのための慣例。違う名前でも、UnityのAvatar Descriptorで手動で割り当てられる。既存アバターのキー名は、アニメーションが参照しているので変えない。
