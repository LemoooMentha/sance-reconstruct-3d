"""Read-only audit of matched projection measurements or mesh structure."""
import argparse
import csv
import math
from statistics import mean
from pathlib import Path


def table(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f"{path} 没有数据行")
    return rows


def ratio(value):
    result = float(value)
    if not 0 <= result <= 1:
        raise ValueError("交并比须在 0 至 1 之间")
    return result


def unique(rows, fields):
    data = {}
    for row in rows:
        key = "/".join(row[k].strip() for k in fields)
        if not all(key.split("/")) or key in data:
            raise ValueError(f"机位编号缺失或重复 {key}")
        data[key] = row
    return data


def report(pairs, average=False):
    diff = {k: b-a for k, (a,b) in pairs.items()}
    for k in sorted(pairs, key=diff.get):
        a,b = pairs[k]
        print(f"{k}   {a:.2%} → {b:.2%}   {diff[k]*100:+.4f} 个百分点")
    if average:
        print(f"等权平均 {mean(a for a,b in pairs.values()):.2%} → {mean(b for a,b in pairs.values()):.2%}")
    print("提高", sum(d > 0 for d in diff.values()), "持平", sum(d == 0 for d in diff.values()),
          "降低", sum(d < 0 for d in diff.values()))


def silhouette(path):
    rows = table(path)
    cols = [key for key in rows[0] if key and key.startswith("iou")]
    if len(cols) != 2:
        raise ValueError("请按基线、候选顺序仅提供两列以 iou 开头的交并比")
    print("可见外轮廓", *cols)
    report({k: (ratio(r[cols[0]]), ratio(r[cols[1]])) for k,r in unique(rows,["clip","frame"]).items()}, average=True)


def compare(paths, sequence):
    key = "frame" if sequence else "index"
    first, last = (unique(table(path),[key]) for path in paths)
    if first.keys() != last.keys():
        raise ValueError(f"未配对的行 {sorted(first.keys() ^ last.keys())}")
    if not sequence:
        for k in first:
            if "ref_area" in first[k] or "ref_area" in last[k]:
                a,b = (float(d[k]["ref_area"]) for d in (first,last))
                if a != b or a <= 0:
                    raise ValueError(f"{k} 参考面积不同或为空，请另查有无开口")
        report({k: (ratio(first[k]["iou"]),ratio(last[k]["iou"])) for k in first})
        return
    for k in first:
        for field in ("ref_area", "ref_pixels"):
            if field in first[k] or field in last[k]:
                if float(first[k][field]) != float(last[k][field]):
                    raise ValueError(f"帧 {k} 的参考面积不一致")
    totals = []
    for data in (first,last):
        inter = union = empty = 0
        for r in data.values():
            i,u = float(r["intersection"]),float(r["union"])
            if not (0 <= i <= u and math.isfinite(u)):
                raise ValueError("交集和并集面积不合法")
            inter += i
            union += u
            empty += int(u == 0)
        if union == 0:
            raise ValueError("所有帧并集都为零，无法计算透光区交并比")
        totals.append(inter/union)
        print(f"帧数 {len(data)}，双方均无开口 {empty} 帧")
    a,b = totals
    print(f"全序列交集之和 / 并集之和 {a:.2%} → {b:.2%}，变化 {(b-a)*100:+.2f} 个百分点")


def mesh(path):
    import trimesh
    import numpy as np
    model = trimesh.load(path, force="mesh", process=False)
    if not isinstance(model, trimesh.Trimesh) or not len(model.faces):
        raise ValueError("未读取到三角网格")
    if not np.isfinite(model.vertices).all():
        raise ValueError("顶点含非有限数值")
    print(Path(path).name, "顶点",len(model.vertices),"三角面",len(model.faces),
          "连通体", model.body_count, "封闭",model.is_watertight,
          "绕序一致",model.is_winding_consistent,"欧拉数",model.euler_number,
          "零面积面",int((model.area_faces == 0).sum()))
    print("按导入后的索引检查。材质或 UV 接缝可能分割顶点。未检测自交、壁厚、实际尺寸或视觉相似性。")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--outline")
    p.add_argument("--ports", nargs=2, metavar=("OLD","NEW"))
    p.add_argument("--sequence", nargs=2, metavar=("OLD","NEW"))
    p.add_argument("--mesh", nargs="+")
    opts = p.parse_args()
    if not any(vars(opts).values()):
        p.error("至少选择一项检查")
    try:
        if opts.outline:
            silhouette(opts.outline)
        if opts.ports:
            compare(opts.ports,False)
        if opts.sequence:
            compare(opts.sequence,True)
        for path in opts.mesh or []:
            mesh(path)
    except (ValueError, TypeError, KeyError, OSError, ImportError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
