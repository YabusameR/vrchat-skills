---
name: vrchat-accessory-gimmick-setup
description: VRChatアバターにアクセサリー・小物・ギミックをUnityで付けるときに使う。Modular AvatarのBone Proxyでの取り付け、Prefabの構成、ON/OFFやRadialのメニュー、持ち替え・ワールド固定などのVRC Constraint、PhysBoneとの共存、付いてこない・ずれる・大きさが変わる・震える不具合の調査、Gesture Managerでの確認、BOOTH配布前のまとめを頼まれたら使う。Blenderでの形作りやFBXの書き出しには使わない。
---

# アクセサリー・ギミック設定ガイド（Modular Avatar標準）

不具合の多くは、**1つのTransformを複数の仕組みが同時に動かす**ことで起きる。「どこに付くか」「どう追従するか」「何で切り替えるか」を別のオブジェクトに分ける。

担当の分け方（あれば併用する）
- **このスキル**: UnityにFBXを入れてから、取り付け・メニュー・動作確認・配布物のまとめまで
- アクセサリーの形、原点、揺れの骨、FBXの書き出し、個人情報の検査: `vrchat-accessory-modeling`
- 揺れの数値: `avatar-physbones-springbone-tuning`
- lilToonの見た目: `cel-shader-vrm-handoff`

同梱ファイル
- `references/gimmick-recipes.md`: 持ち替え、ワールド固定、回転、Radialの組み方。**ON/OFF以外のギミックを作る・直すときに読む**。

## 1. 最初に聞くこと
分からないことだけ、まとめて1回で聞く。
- **対応機種**: PCのみか、Quest / Android / iOSもか。毎回確認する
- **用途**: 自分用 / 特定アバター専用の配布 / 汎用の配布（3章の付け方が変わる）
- 付ける部位と、動き（出し入れ、持ち替え、置く、回す）
- 既存のギミックの構成。lilycalInventoryなどをすでに使っているか

メニューとON/OFFはModular Avatar（MA）で作る。lilycalInventoryは、すでに使っているアバターのときだけ、その構成に合わせる。同じ物のON/OFFを両方で作らない。

作業前にシーンとプレハブを控える。購入したアバターのプレハブは、解体（Unpack）や骨の直接移動をしない。元の更新を受け取れなくなり、戻しにくい。

## 2. 受け取りとPrefabの準備
Blenderでの作業は `vrchat-accessory-modeling` が担当する。Unityに入れたら、先に次を確かめる。直す必要があれば、Unityで無理に合わせず、Blenderに戻して直す。
- 大きさが想定どおりで、スケールが1
- 面が消えていない（裏返り）
- 原点が付ける基準にある（輪なら穴の中心、武器なら握り）
- 骨の列の根元と、アニメーションで動く骨の名前が分かる

Prefabの作り方
- 根元は位置 `(0,0,0)`、回転0、スケール1。位置の調整は、下の階層で行う。
- FBXを直接置かず、Prefabにしてから部品を付ける。FBXを差し替えても、設定が残る。
- 揺れる物は、`VRC Phys Bone` を**揺れない根元の骨より下**に付け、アニメーションで動く骨を `Ignore Transforms` に入れる。
- FBXに入っているループは、クリップの `Loop Time` をオンにする。**最初と最後が同じ姿勢**なら、継ぎ目が出ない。最後のコマを削らない。
- 単純な回転は、Unityのアニメーションで作ってよい。

## 3. 取り付け（MA Bone Proxy）
- **1つの部位に付く物** → MA Bone Proxy。プレハブをアバター直下に置き、Targetに `Head`、`Right Hand`、指の骨などを指定する。
- **体の複数の骨に沿って変形する物**（手袋、服、体に巻く物）→ 衣装として扱い、Setup Outfit / Merge Armature。

### 付け方の選び方
| 用途 | Attachment Mode |
|---|---|
| 汎用の配布 | **As child at root**（骨の位置と向きに合わせる） |
| 特定アバター専用、自分用 | As child keep world pose（置いた位置のまま） |
| 片方だけ合わせたい | 位置だけ、または向きだけを保つモード |

Targetを指定すると、今の位置からモードが自動で選ばれる。意図と合っているか必ず見る。

汎用の配布では、買った人が位置を直せるように、骨に付く所と調整する所を分ける。
```text
Ring                 プレハブの根元。位置 (0,0,0)、スケール 1
└─ Attach            MA Bone Proxy（at root）
   └─ Adjust         買った人が位置・回転・大きさを直す所
      └─ Mesh        ON/OFFの対象
```
同じ骨の名前でも、アバターごとに向きと長さが違う。体格の違う2体以上で試す。

- **Match Parent Scale**: 骨の大きさに合わせて伸び縮みさせたいときだけオン。大きさが勝手に変わるときは、ここと、途中の骨のスケールを見る。
- 揺れる髪や尻尾の骨に付ける場合は、MA PhysBone Blockerを付けて、親のPhysBoneの計算に巻き込まれないようにする。
- 頭に付けた物は、**自分の一人称の画面には映らない**（鏡や他の人には見える）。自分にも見せたい場合だけ、`MA Visible Head Accessory` を付ける。視界をふさぐ帽子のつばやメガネには使わない。
- 編集画面で骨の下に移っていなくても異常ではない。移動はビルド時に行われる。Playモードで確かめる。

## 4. ON/OFF
1. 根元に `MA Menu Installer`、その下に `MA Menu Item`（Toggle）を置く。
2. `MA Object Toggle` を付け、`Mesh` など**Bone Proxyより下**のオブジェクトを指定する。
3. 初期状態、保存（Saved）、同期（Synced）を決める。

- **Bone Proxyの親を切り替えても、中身は消えない**。ビルドで骨の下へ移るため、親子関係が切れる。最も多い失敗。
- 同期する値は、アバター全体で合計256ビットまで。ON/OFFは1、数値やRadialは8。
- 同じパラメータを使う項目で、初期値（Is Default）を複数オンにしない。
- 配布物のパラメータ名は `作者名/Ring/OnOff` のように重ならない名前にする。`MA Parameters` の自動改名も使える。
- 3つ以上から1つを選ぶなら、ON/OFFを並べず、1つの数値パラメータにまとめる。
- Object Toggleは1コマ遅れて反映される。厳密なタイミングが要る演出はAnimatorで作る。

## 5. 役割の分担
| やりたいこと | 使う物 |
|---|---|
| 骨に付ける | MA Bone Proxy |
| ON/OFF、形や材質の切り替え | MA Menu Item + Object Toggle / Shape Changer / Material Setter |
| ワールドに固定するだけ | MA World Fixed Object |
| 持ち替え、置いて戻す | VRC Parent Constraint + Animator |
| 複数の状態の組み合わせ、Radial | Animator + MA Merge Animator + MA Parameters |
| 揺れ | PhysBone |

右の列の物を、**同じオブジェクトに重ねない**。順に入れ子にする。
```text
Attach（どこに付くか） → Constraint（どう追従するか） → Pivot（回転・上下） → Mesh（表示）
```

- ConstraintとPhysBoneを同じオブジェクトに付けない。Constraintは親に置く。
- アニメーションやConstraintで動く骨は、PhysBoneの `Ignore Transforms` に入れる。子の骨もまとめて外れるので、揺らしたい骨はその下に置かない。
- Constraintの参照先は、アニメーションで変えられない。参照先を先に全部登録し、**Weightを切り替える**。
- Animatorを足すときは、Write Defaultsを既存のアバターに合わせる。`MA Merge Animator` の合わせる設定を使う。

## 6. モバイル対応（対象のとき）
- シェーダーは `VRChat/Mobile` 系だけ。lilToonの物は、材質を別に用意する。
- UnityのConstraintは使えない。VRC Constraintを使う。1つのアバターで150個を超えると、PhysBoneなども含めて外される。
- ライト、AudioSource、Cloth、Rigidbodyは動かない。これらを使う演出はPC版だけにする。
- PCとモバイルで、パラメータの名前・型・順番をそろえる。違うと、相手の画面で状態が食い違う。
- アクセサリーのPhysBoneも、アバター全体の上限（8個、影響する骨64本）に数えられる。

## 7. 不具合を調べる
**Playモードで起きるか**を先に確かめる。編集画面だけなら、多くは未ビルドの見え方。
| 症状 | 先に見る所 |
|---|---|
| 付いてこない | Targetの指定、アバターの外に置いていないか、Constraintの `Is Active` と `Lock` |
| 位置がずれる | Attachment Mode、原点、Constraintのオフセット |
| 向きがおかしい | 骨の向きの違い（Adjustで直す）、FBXの回転 |
| 大きさが変わる | Match Parent Scale、途中の骨のスケール |
| ON/OFFが効かない | Bone Proxyの親を切り替えている、パラメータ名の違い |
| メニューに出ない | Menu Itemが、Menu InstallerかMenu Groupにつながっていない |
| 自分の画面だけ、頭の物が見えない | 正常な動作。`MA Visible Head Accessory`（3章） |
| ループの継ぎ目で跳ねる | 最初と最後の姿勢、`Loop Time` |
| 震える | PhysBoneとアニメーションの取り合い、Ignore Transforms |
| 切り替えるたびに位置がずれる | オフセットの計算し直し、複数の仕組みが同じ物を動かしている |
| 自分だけ正常で、他人には違って見える | 同期の設定、256ビットの超過、ワールド固定（`gimmick-recipes.md`） |

原因を絞るときは、Constraint、Animator、PhysBoneを1つずつ止めて比べる。

## 8. 確認
- [ ] Gesture Managerで、全メニューと手の形を試した
- [ ] 歩く、しゃがむ、座る、腕を上げる、アバターの大きさを変える
- [ ] ON/OFFを繰り返しても、位置がずれない
- [ ] 初期状態と、入り直した後の状態が意図どおり
- [ ] コンソールに新しいエラーがない
- [ ] 対象の機種ごとに、パフォーマンスの項目を見た
- [ ] VRChat内で、**他の人から**見てもらった

試していない項目は、未確認と伝える。アップロードはユーザーの了承を得てから行う。

## 9. 配布するとき
- フォルダを1つにまとめる: `Assets/作者名/Ring/` の下に `Prefab`、`FBX`、`Texture`、`Material`、`Animation`。
- Modular Avatar、lilToon、VRChat SDKの本体を同梱しない。必要な物と確認した版を説明書に書く。
- MAが必要な版だけか、MAなしの版も付けるかを決める。MAなしなら、手で骨の下に入れられる形にする。
- 他人のアバターのメッシュ、骨、テクスチャが混ざっていないか確かめる。
- 個人情報を調べる。`vrchat-accessory-modeling` の `scripts/check_personal_info.py` に、`.unitypackage` をそのまま渡せる。このスキルがないときは、調べていないことを伝える。
- `.blend` と、作業用の `export.blend` を入れない。画像の中身と説明書は、目で確認する。
- 新しいUnityプロジェクトに読み込み、エラーと、参照が切れたスクリプトがないか見る。
