"""配布物に、PCのフォルダ名やユーザー名が残っていないか調べる（読み取り専用）。

使い方: python check_personal_info.py <フォルダ または .unitypackage> [探す語 ...]
探す語には、PCのユーザー名・本名・メールアドレスなどを指定する。
終了コード: 0 = 見つからない / 1 = 見つかった / 2 = 使い方の誤り
"""
import re
import sys
import tarfile
from pathlib import Path

# C:\Users\名前\... や /Users/名前/... のような絶対パス
PATHS = re.compile(rb"(?:(?<![A-Za-z])[A-Za-z]:[\\/]+|/(?:Users|home)/)[\w .()\-\x80-\xff]{2,60}[\\/][\x20-\x7e\x80-\xff]{0,120}")
TEXTLIKE = {".fbx", ".prefab", ".mat", ".asset", ".anim", ".controller", ".unity", ".meta",
            ".cs", ".json", ".txt", ".md", ".mtl", ".obj"}


def files(target):
    if target.is_dir():
        for p in sorted(target.rglob("*")):
            if p.is_file():
                yield p.relative_to(target).as_posix(), p.read_bytes()
        return
    with tarfile.open(target) as tar:       # .unitypackage は tar.gz
        data, names = {}, {}
        for m in tar.getmembers():
            if m.isfile():
                key, _, kind = m.name.removeprefix("./").rpartition("/")
                body = tar.extractfile(m).read()
                if kind == "pathname":
                    names[key] = body.split(b"\n")[0].decode("utf-8", "replace")
                else:
                    data[key, kind] = body
        for (key, kind), body in data.items():
            name = names.get(key, key)
            yield (name if kind == "asset" else f"{name}.meta" if kind == "asset.meta" else f"{name} ({kind})"), body


def main():
    if len(sys.argv) < 2 or not Path(sys.argv[1]).exists():
        print(__doc__)
        return 2
    target, words = Path(sys.argv[1]), sys.argv[2:]
    found = False
    for name, body in files(target):
        hits = set()
        if Path(name).suffix.lower() in TEXTLIKE:
            hits |= {m.decode("utf-8", "replace") for m in PATHS.findall(body)}
        for w in words:
            if w.lower() in name.lower() or any(
                    w.encode(e, "ignore") and w.lower().encode(e, "ignore") in body.lower()
                    for e in ("utf-8", "cp932", "utf-16-le")):
                hits.add(f"指定した語: {w}")
        if Path(name).suffix.lower() == ".blend":
            hits.add(".blend は圧縮されていて中身を調べられない。配布物に含めるか確認する")
        if hits:
            found = True
            print(f"- {name}")
            for h in sorted(hits)[:6]:
                print(f"    {h[:160]}")
    print("要確認あり" if found else "見つからなかった")
    return int(found)


if __name__ == "__main__":
    sys.exit(main())
