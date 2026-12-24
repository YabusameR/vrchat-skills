---
name: avatar-reference-and-topology
description: アバター制作の設計段階で使う。三面図・下絵のズレ検査とBlenderへの配置、TポーズかAポーズかの選択、着せ替え用の素体と衣装の構造、関節や顔のエッジループ、部位ごとの面数配分、リトポロジーの計画、素体から衣装へのウェイト転写を頼まれたら使う。
---

# アバターの設計ガイド（三面図・素体・トポロジー）

後から直すと高くつくものを、作り始める前に決める。三面図のズレ、ポーズ、素体の割り方、結合の方針は、モデリングが進むほど直しにくい。

担当の分け方（あれば併用する）
- 制作全体、検査スクリプト、ランク上限、書き出し: `vrchat-avatar-blender-guide`
- バックアップと一括編集の手順: `blender-mcp-workflow-safety`
- 揺れもの: `avatar-physbones-springbone-tuning`
- 法線、輪郭線、VRMの見た目: `cel-shader-vrm-handoff`

## 1. 最初に決めること
分からないことだけ、まとめて1回で聞く。決まったら短い設計メモにして見せる。
- 出す先: PC / モバイル（Quest・Android・iOS） / VRM
- 身長と頭身
- 新しく作るか、既存の素体に合わせるか。既存なら、改変と配布が規約で認められているか
- 衣装は固定か、着せ替えか。脱いだ姿も見せるか
- 目標の面数とランク

## 2. 三面図
### 良い三面図の条件
- パースのない平行投影で、3枚とも同じ縮尺
- 目・顎・肩・腰・膝・足底の高さが、3枚で一致する
- 正面と背面で、輪郭と左右が対応している
- 側面は**左向き**（顔が画像の左）。Blenderの右側面ビューと向きが合う。右向きなら左右反転する
- 腕で体の横が隠れていない

AI生成の三面図は、頭頂と足底が合っていても、目や腰の高さ、髪型、服の構造が食い違いやすい。

### ズレの検査と配置
背景が単色か透明の、1枚1方向の画像で使う。3方向が1枚に並んだ画像は、先に切り分ける。

```python
import bpy, numpy as np
from math import radians
SHEETS = {"front": "/path/front.png", "side": "/path/side.png", "back": "/path/back.png"}
HEIGHT = 1.5      # 図の一番上から足底までを何mにするか
PLACE = False     # まず検査だけ。問題なければTrueで配置

info = {}
for view, path in SHEETS.items():
    img = bpy.data.images.load(path, check_existing=True)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)                          # 0行目が画像の下端
    mask = np.abs(px - px[-1, 0]).max(axis=2) > 0.1   # 左上の色を背景とみなす
    rows, cols = np.flatnonzero(mask.any(1)), np.flatnonzero(mask.any(0))
    info[view] = {"img": img, "size": (w, h), "bottom": int(rows[0]), "top": int(rows[-1]) + 1,
                  "cx": (int(cols[0]) + int(cols[-1]) + 1) / 2}
base = info["front"]["top"] - info["front"]["bottom"]
for view, r in info.items():
    tall = r["top"] - r["bottom"]
    print(view, r["size"], "高さ(px):", tall, f"正面との差: {(tall / base - 1) * 100:+.1f}%")

if PLACE:
    poses = {"front": ((0, 1, 0), 0), "side": ((-1, 0, 0), 90), "back": ((0, -1, 0), 180)}
    for view, r in info.items():
        (x, y, _), rz = poses[view]
        w, h = r["size"]
        e = bpy.data.objects.new(f"REF_{view}", None)
        e.empty_display_type, e.data = "IMAGE", r["img"]
        e.empty_display_size = HEIGHT / (r["top"] - r["bottom"]) * max(w, h)
        e.empty_image_offset = (-r["cx"] / w, -r["bottom"] / h)   # 原点 = 足元の中央
        e.location, e.rotation_euler = (x, y, 0), (radians(90), 0, radians(rz))
        e.empty_image_depth, e.empty_image_side = "FRONT", "FRONT"
        e.use_empty_image_alpha, e.color = True, (1, 1, 1, 0.25)
        e.show_empty_image_perspective = False
        e.show_empty_image_only_axis_aligned = True
        e.hide_select = e.hide_render = True
        bpy.context.scene.collection.objects.link(e)
```
- 差は1%以内が目安。身長1.5mなら1.5cmにあたる。
- 配置は各画像を同じ高さに引き伸ばすので、**ズレを隠すことがある**。差が大きいときは、縮尺の違いか、描かれた体の違いかを画像で見分ける。
- 高さには髪の跳ねや帽子、影、文字も含まれる。身長と一致するとは限らないので、HEIGHTは図の一番上を基準に決める。
- 横の中心は、絵の左右の端から計算する。片側だけの小物や側面図ではずれるので、体の中心に合わせて直す。
- スクリプトは頭頂と足底しか見ない。目・顎・肩・腰・膝の高さは、画像を並べて目で確かめる。
- 食い違いが直せないときは、**高さと横幅は正面、奥行きは側面**を優先し、どこを採ったか伝える。

## 3. ポーズ
| 出す先 | 選び方 |
|---|---|
| VRMを含む | **Tポーズ**。VRMはTポーズの初期姿勢が必須 |
| VRChatのみ | TポーズかAポーズ。肩の形はAポーズのほうが作りやすい |
| 既存素体の衣装 | 素体のポーズにそのまま合わせる |

- Aポーズで作ってVRMにする場合は、変換時のTポーズ化で肩と脇が崩れないか、早い段階で一度試す。
- 指は軽く開いてまっすぐに近く、肘と膝は曲がる向きへわずかに曲げておく。完全にまっすぐだと、曲がる向きが決まりにくい。
- 足は肩幅程度に開く。太ももがくっつくと、ウェイトが左右で混ざる。

## 4. 素体と着せ替え
「黄金素体」は、すべての衣装の基準になる仕上げ済みの素体のこと。**衣装を作り始めたら、素体の形・頂点順・ボーンを変えない**。変えると全部の衣装をやり直すことになる。

### 素体を確定する条件
- 腕上げ、肘と膝90度、しゃがみ、首ひねりで、形が保たれている
- ウェイトは1頂点4本以下で、合計1
- 左右対称で、スケール適用済み
- ボーン名と親子関係が決まっている
- 別名で保存し、版の番号を付けた

### 隠れる肌
| 状況 | 方法 |
|---|---|
| 衣装が固定 | 書き出し用のコピーから、隠れる面を削る |
| 着せ替えがあり、Unityで改変する | 素体に**縮めるシェイプキー**を部位ごとに用意する（例: `Shrink_Torso`） |
| 縮めるキーがない既存素体 | Avatar Optimizerの Remove Mesh By Mask などで非破壊に消す |

- 縮めるキーがあれば、Avatar Optimizerの Remove Mesh By BlendShape で、その範囲の面を元データを変えずに消せる。
- 部位は、胴・上腕・前腕・腰・太もも・すね・足のように、衣装の端が来る所で分ける。
- 袖口、襟、裾の内側は動くと見える。端から2〜3ループ分は残す。
- 部位を示す頂点グループは `Mask_Torso` のような名前にし、ボーン名と重ならないようにする。

### 差し込み
手首は袖の中、ウエストは上着の中へ入れる。重なりは、関節を最大まで曲げても端が出ない長さにする。厚みのない布は、端だけ内側に折り返して厚みを見せる。

### 衣装へのウェイト転写
衣装を別名保存し、了承を得てから実行する。**既存のボーンのウェイトは上書きされる**。
```python
import bpy
BODY, CLOTH, ARMATURE = "Body", "Jacket", "Armature"
body, cloth, arm = (bpy.data.objects[n] for n in (BODY, CLOTH, ARMATURE))
if cloth.data.shape_keys:
    raise RuntimeError("シェイプキーがあるとモディファイアを適用できない。先に方針を決める")
bones = [b.name for b in arm.data.bones if b.use_deform and b.name in body.vertex_groups]
for name in bones:                       # 受け皿のグループがないと転写されない
    if name not in cloth.vertex_groups:
        cloth.vertex_groups.new(name=name)
mod = cloth.modifiers.new("WeightTransfer", "DATA_TRANSFER")
mod.object, mod.use_vert_data = body, True
mod.data_types_verts = {"VGROUP_WEIGHTS"}
mod.vert_mapping = "POLYINTERP_NEAREST"
with bpy.context.temp_override(object=cloth, active_object=cloth, selected_objects=[cloth]):
    bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
    bpy.ops.object.modifier_apply(modifier=mod.name)
keep = {cloth.vertex_groups[n].index for n in bones}
for v in cloth.data.vertices:            # 影響4本まで、合計1にそろえる
    ws = sorted(((g.weight, g.group) for g in v.groups if g.group in keep), reverse=True)
    top = [(w, i) for w, i in ws[:4] if w > 0.001]
    total = sum(w for w, _ in top)
    for _, i in ws:
        cloth.vertex_groups[i].remove([v.index])
    for w, i in top:
        cloth.vertex_groups[i].add([v.index], w / total, "REPLACE")
if not any(m.type == "ARMATURE" for m in cloth.modifiers):
    cloth.modifiers.new("Armature", "ARMATURE").object = arm
```
- 素体と衣装のポーズと位置が合っていることが前提。
- スカート、広い袖、厚い上着は、近いだけの別の部位からウェイトを拾う。左右の脚、腕と胴の混ざりを手で直す。
- 揺れ用のボーンは素体にないので、転写後に別に塗る。
- ボタンや金具など硬い物は、1つのボーンにまとめて変形を防ぐ。

## 5. トポロジー
### ループの置き方
本数は目安。曲げたときの形で増減する。
| 部位 | 置き方 |
|---|---|
| 目 | 輪郭を囲むループを2〜3周。まぶたが閉じる分の面を上に用意する |
| 口 | 唇を囲むループを3周以上。口の中の袋までつなげる。ほうれい線の流れへ続ける |
| 肘・膝・指 | 関節の中心と両側で3本。曲がる外側を広く、内側を狭くする |
| 肩・脇 | 腕の付け根を斜めに囲み、胸と背中へ流す。脇の下に極を置かない |
| 股 | 脚の付け根に沿って囲み、尻の丸みへ流す |
| 首・手首・足首 | 横の輪をそろえる。別部品とつなぐ所は頂点数を合わせる |

- 三角面や、5本以上の辺が集まる点（極）は、曲がらない平らな所へ逃がす。
- 四角面の対角線の向きは、書き出すと固定される。肘・膝・口元で形が折れるなら、先に三角化して向きを決める。
- 瞳は別の形状にして、左右の目のボーンで動かす。表情で影響しない部品は、顔の面とつなげない。
- 衣装は、関節のループの位置と本数を素体に合わせる。関節の間は、衣装の形に合わせて減らしてよい。

### 面数の配分
合計を先に決めてから部位へ割り振る。公式の基準ではなく、出発点の目安。
| 部位 | PC 70,000以内 | モバイル 15,000以内 |
|---|---|---|
| 顔・目・口の中 | 12,000 | 3,500 |
| 髪 | 15,000 | 3,000 |
| 手（両手） | 6,000 | 1,500 |
| 体（見える分） | 8,000 | 2,000 |
| 衣装・靴 | 22,000 | 4,000 |
| 小物 | 4,000 | 500 |
| 予備 | 3,000 | 500 |

- 面数は**三角面**で数える。四角面は2と数える。
- モバイルの20,000は「Poor」の上限で、初期設定では他の人に表示されない。15,000以内を目標にする。
- 改変して使われるアバターなら、衣装や小物を足す余裕を多めに残す。
- 髪は増えやすい。見えない内側の束と、束の裏面から減らす。

### 過密メッシュを減らす
1. 元の高密度メッシュを、焼き込み用に残す。
2. 顔・手・関節は、減面でなく**作り直す**。自動減面はループを壊す。
3. 布の平らな所や小物は、減面でもよい。輪郭が変わらない範囲にする。
4. しわや縫い目はノーマルマップ、色はアルベドへ焼く。焼く前にUVを確定する。
5. シェイプキーを作る前に終える。後から頂点数を変えると、キーが壊れる。

## 6. 結合の方針
作業中は分け、書き出し用のコピーで結合する。どれを1つにするかは先に表で決める。
| 分けて残す物 | 理由 |
|---|---|
| 切り替える衣装・小物 | 別々に表示を変えるため |
| 透明な部品 | マテリアルを分ける。同じメッシュに入れてもよい |
| それ以外 | まとめる |

- 目標はSkinned Mesh 1つ、通常のMesh 3つまで。着せ替えの分だけ増える。
- 描画の負荷は、メッシュ数だけでなく**マテリアルスロット数**でも増える。結合しても、スロットが減らなければ効果は小さい。
- Unityで改変する人へ配るなら、結合しすぎない。最後の結合はAvatar Optimizerなどに任せられる。

## 7. 段階ごとの確認
次へ進む前に、ユーザーに画像で見てもらう。
1. **設計メモ**: 出す先、身長、ポーズ、面数の配分、結合の方針
2. **下絵**: 3枚の高さが一致し、正面・側面・背面ビューで足が原点にある
3. **大まかな形**: 三面図に重ねて輪郭を比べる。細部は作らない
4. **素体**: 4章の確定条件を満たす
5. **衣装**: ポーズを取らせて、貫通・隙間・端の露出がない
6. **仕上げ前**: 部位ごとの三角面数を配分表と比べ、超えた部位と減らし方を示す

## よくある失敗
- 三面図のズレに気づかず、側面を作ってから正面が崩れる
- 素体を直しながら衣装を作り、ウェイトを何度も転写し直す
- 隠れる肌を元データから消し、別の衣装を着せられなくなる
- 着せ替えの方針を決めずに結合し、後で切り分ける
- 顔や指まで自動減面し、表情と握りが崩れる