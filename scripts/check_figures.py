#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_figures.py —— 校验 SVG 图库：文字越界、viewBox、marker id 重复、属性缺失。

用法：
    python3 check_figures.py figures.json
    python3 check_figures.py 讲评稿.html        # 也可直接扫 HTML
"""
import json, re, sys, collections

def load(path):
    raw = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        d = json.loads(raw)
        return {k: v.get("svg", "") for k, v in d.items()}
    # HTML：按 <figure> 切片，用 aria-label 或序号命名
    out = {}
    for i, m in enumerate(re.finditer(r"<svg.*?</svg>", raw, re.S), 1):
        svg = m.group(0)
        aria = re.search(r'aria-label="([^"]*)"', svg)
        out[f"#{i} {aria.group(1)[:20] if aria else ''}"] = svg
    return out

def text_width(txt, fs):
    """粗估文字宽度：中文按 1.0×fs，其余按 0.55×fs。"""
    w = 0.0
    for ch in txt:
        w += fs if ord(ch) > 0x2E80 else fs * 0.55
    return w

def check_svg(svg):
    issues = []
    m = re.search(r'viewBox="\s*([-\d.]+)[\s,]+([-\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)"', svg)
    if not m:
        return [("viewBox 缺失或格式不对", "")]
    W, H = float(m.group(3)), float(m.group(4))
    if W <= 0 or H <= 0:
        issues.append(("viewBox 宽或高不是正数", f"{W}×{H}"))

    # marker id 重复
    ids = re.findall(r'<marker[^>]*\bid="([^"]+)"', svg)
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dup:
        issues.append(("marker id 重复", ", ".join(dup)))

    # 文字
    for t in re.finditer(r"<text\b([^>]*)>(.*?)</text>", svg, re.S):
        attrs, body = t.group(1), t.group(2)
        txt = re.sub(r"<[^>]+>", "", body).strip()
        if not txt:
            continue
        mx = re.search(r'\bx="([-\d.]+)"', attrs)
        my = re.search(r'\by="([-\d.]+)"', attrs)
        if not mx or not my:
            issues.append(("text 缺 x/y", txt[:14]))
            continue
        x, y = float(mx.group(1)), float(my.group(1))
        # 属性可继承自父级 <g>：先看自身，再回溯祖先
        pre = svg[:t.start()]
        mf = re.search(r'font-size="([\d.]+)"', attrs)
        fs = float(mf.group(1)) if mf else None
        fill_ok = bool(re.search(r'fill="', attrs))
        for g in re.finditer(r'<g\b([^>]*)>', pre):
            ga = g.group(1)
            if fs is None:
                gm = re.search(r'font-size="([\d.]+)"', ga)
                if gm:
                    fs = float(gm.group(1))
            if not fill_ok and re.search(r'fill="', ga):
                fill_ok = True
        if fs is None:
            fs = 13  # SVG 默认字号，不报错（但布局估算用默认值）
        ma = re.search(r'text-anchor="(\w+)"', attrs)
        a = ma.group(1) if ma else "start"

        w = text_width(txt, fs)
        if a == "middle":
            x0, x1 = x - w / 2, x + w / 2
        elif a == "end":
            x0, x1 = x - w, x
        else:
            x0, x1 = x, x + w
        # 允许 3px 容差
        if x0 < -3 or x1 > W + 3:
            issues.append(("文字横向越界", f"{txt[:14]}… [{x0:.0f},{x1:.0f}] > {W:.0f}"))
        if y < fs * 0.8 - 3 or y > H + 3:
            issues.append(("文字纵向越界", f"{txt[:14]}… y={y:.0f} > {H:.0f}"))

    return issues

def main():
    if len(sys.argv) < 2:
        print("用法：python3 check_figures.py figures.json | 讲评稿.html")
        sys.exit(1)
    figs = load(sys.argv[1])
    total = bad = 0
    detail = []
    for k, svg in figs.items():
        total += 1
        iss = check_svg(svg)
        # 全篇 marker id 重复（跨图）
        if iss:
            bad += 1
            detail.append((k, iss))

    # 跨图 id 冲突
    allids = collections.Counter()
    for svg in figs.values():
        allids.update(re.findall(r'<marker[^>]*\bid="([^"]+)"', svg))
    cross = [k for k, v in allids.items() if v > 1]

    print(f"共 {total} 张图，有问题 {bad} 张")
    for k, iss in detail[:40]:
        print(f"\n  ▸ {k}")
        for t, d in iss[:6]:
            print(f"      ✗ {t}　{d}")
    if cross:
        print(f"\n  ⚠ 跨图重复的 marker id（会导致箭头串图）：{', '.join(cross[:10])}")
    else:
        print("  ✓ 无跨图 marker id 冲突")
    sys.exit(1 if (bad or cross) else 0)

if __name__ == "__main__":
    main()
