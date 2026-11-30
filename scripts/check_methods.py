#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_methods.py —— 校验方法名是否都登记在 method-index.md 里。

这是"教得会"的守门人：方法名的全部价值在于第二次遇到能自己触发。
如果一个方法名只用一次，学生就得记一堆词组而不是几个模式。

用法：
    python3 check_methods.py data.json
    python3 check_methods.py data.json --index /path/to/method-index.md
"""
import json, re, sys, os, argparse, collections

DEFAULT_INDEX = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "references", "method-index.md"
)

# 复用率下限：低于这个比例说明又在"每题一个新名字"
MIN_REUSE_RATIO = 0.35
# 方法名总数上限：超过说明表太碎
MAX_NAMES = 70


def load_index(path):
    text = open(path, encoding="utf-8").read()
    names = set(re.findall(r"\|\s*\*\*(.+?)\*\*\s*\|", text))
    names.discard("<方法名>")
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--index", default=DEFAULT_INDEX)
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    items = json.load(open(a.data, encoding="utf-8"))
    index = load_index(a.index)

    used = collections.Counter()
    where = collections.defaultdict(list)
    no_method = []
    for it in items:
        tag = it.get("no") or "?"
        names = re.findall(r"【(.+?)】", it.get("think", {}).get("method", ""))
        if not names:
            no_method.append(tag)
        for n in names:
            used[n] += 1
            if len(where[n]) < 4:
                where[n].append(tag)

    errs, warns = [], []

    # 1. 未登记
    unreg = sorted(set(used) - index)
    for n in unreg:
        errs.append(f'方法名未登记：{n}（{used[n]} 次，见于 {", ".join(where[n])}）')

    # 2. 登记但未用
    unused = sorted(index - set(used))
    for n in unused:
        warns.append(f"索引登记但从未使用：{n}")

    # 3. 缺方法名
    for t in no_method:
        errs.append(f"{t}: 确定方法里没有【方法名】")

    # 4. 复用率
    reuse = sum(1 for v in used.values() if v >= 2) / max(len(used), 1)
    if reuse < MIN_REUSE_RATIO:
        errs.append(
            f"方法名复用率过低：{reuse:.0%}（{len(used)} 个名字里只有 "
            f"{sum(1 for v in used.values() if v>=2)} 个用了两次以上）；"
            f"下限 {MIN_REUSE_RATIO:.0%}，说明又在按题起名"
        )

    # 5. 表太大
    if len(used) > MAX_NAMES:
        warns.append(f"方法名总数 {len(used)} 超过 {MAX_NAMES}，表太碎，考虑合并同义项")

    # 6. 只出现一次的名字，列出来供人工判断
    once = sorted(n for n, v in used.items() if v == 1)

    print(f"共 {len(items)} 题，方法名 {len(used)} 个（索引 {len(index)} 个）")
    print(f"引用 {sum(used.values())} 次，复用率 {reuse:.0%}，只用一次 {len(once)} 个")
    print(f"错误 {len(errs)} 条，提醒 {len(warns)} 条")
    for e in errs:
        print("  ✗", e)
    for w in warns[:12]:
        print("  !", w)
    if once:
        print("\n只出现一次（不算错，但要定期评估是否并入相近项）：")
        for n in once:
            print(f"  · {n}")

    ok = not errs and (not warns or "--strict" not in sys.argv)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
