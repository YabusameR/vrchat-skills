# ギミックの組み方

目次: 1 Constraintの基本 / 2 持ち替え / 3 ワールド固定 / 4 置いて戻す / 5 回転・浮遊 / 6 Radial

## 1. Constraintの基本（VRC Parent Constraint）
- 効かせるには、`Is Active` と `Lock` の両方をオンにする。Lockがオフだと、対象を動かさず、オフセットを取り直し続ける。
- **Activate**: 今の位置関係をオフセットとして保存してから有効にする。ずれた位置のまま押すと、ずれも保存される。
- **Zero out**: オフセットを0にして有効にする。参照先にぴったり重なる。
- 参照先（Source）ごとに、Weightとオフセットを持てる。
- **参照先とTarget Transformは、アニメーションで変えられない**。変えるのはWeight、Is Active、Freeze To World。
- Parent Constraintは位置と回転だけを扱う。大きさも合わせたいなら、別に考える。
- 止めている分も個数に数えられる。Constraintが別のConstraintを参照する段数も、少なくする。

## 2. 持ち替え（右手・左手・腰）
```text
Item
├─ Point_RightHand    MA Bone Proxy → Right Hand
├─ Point_LeftHand     MA Bone Proxy → Left Hand
├─ Point_Hip          MA Bone Proxy → Hips
└─ Follow             VRC Parent Constraint（Sourceに上の3つ）
   └─ Pivot → Mesh
```
1. 各Pointを、それぞれの場所で正しい位置と向きに合わせる。**握り方の違いはPointで吸収し**、Constraintのオフセットは0にする。
2. 数値パラメータを1つ作る（0 = 腰、1 = 右手、2 = 左手）。
3. 状態ごとのアニメーションで、使うSourceのWeightを1、残りを**必ず0**にする。書き忘れると、中間の位置に浮く。
4. なめらかに移したいときだけ、切り替えの時間を0.1〜0.2秒にする。

`Follow` 自体にBone Proxyを付けない。Constraintと位置を取り合う。

## 3. ワールド固定
- 置いたら動かさない物: `MA World Fixed Object` を付ける。複数に付けても、作られるConstraintは1つ。
- 置いたり戻したりする物: 4章。

## 4. 置いて戻す
持ち替えの `Follow` で、`Freeze To World` をオンにすると、その場で止まる。
1. 固定する軸を、位置と回転の両方で有効にする。
2. ONのアニメーションで `Freeze To World` をオン、OFFでオフにする。
3. **`Rebake Offsets When Unfrozen` はオフ**にする。オンだと、戻したときに置いた場所との差が保存され、手から離れた位置に付く。

`Freeze To World` を使うときは、参照先のWeightを同時に変えない。動きの原因が分からなくなる。

**同期されるのはON/OFFだけで、置いた場所は同期されない**。各自の画面で計算した位置に止まるので、
- 人によって少しずれる
- 置いた後に来た人には、違う場所に見える

場所が正確でないと困る用途には向かない。使う人に伝える。

## 5. 回転・浮遊
- `Pivot` だけをアニメーションで動かす。Constraintのあるオブジェクトは動かさない。
- 回転は、Unityのアニメーションで0→360度をLinearにする。最後のキーが最初と同じ向きなので、つなぎ目で止まって見えるときは、キーの傾きを直線にする。
- 途中のキーを増やさず、角度の表現（Euler）で補間する。Quaternionだと、360度回転が0度と同じになり、動かない。
- ずっと動く物でも、OFFの間は表示を消す。

## 6. Radial（つまみ）
- Floatのパラメータ（0〜1、同期8ビット）を1つ使う。
- **連続して変える**（大きさ、色、明るさ）: Animatorで、0と1の2つのアニメーションをBlend Treeでつなぐ。Motion Timeに割り当てる方法でもよい。
- **しきい値でON/OFFも行う**: 表示の切り替えは別のレイヤーにする。例: 0.05より大きければ表示、0.03より小さければ非表示。境目に差を付けると、ちらつかない。
- 他の人の画面では、値が粗く、少し遅れて届く。細かい差に頼らない。
- 大きさを変えるときは `Pivot` か、その下に専用のオブジェクトを作る。PhysBoneの骨や、Constraintの対象を伸び縮みさせない。
- Radialのメニューには、`MA Menu Item` の種類でRadial Puppetを選ぶ。アニメーションは `MA Merge Animator` で足す。
