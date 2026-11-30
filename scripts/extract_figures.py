# -*- coding: utf-8 -*-
"""
extract_figures.py —— 从旧版讲义的 HTML 里抽出每道题的 SVG 图，
按"卷 + 题号"归档，供 build_handout.py 复用。

用法：
    python3 extract_figures.py 旧版.html figures.json
"""
import re, json, sys, os

def norm_no(no):
    """把 '第 1 题'、'第 17 题 ①'、'第 18 题 (1)' 归一成 key。"""
    s = no.strip()
    s = s.replace(" ", "")
    return s

def main(src, out):
    html = open(src, encoding="utf-8").read()

    # 按卷切分：每套试卷一个 region
    vol_marks = [(m.start(), m.group(1)) for m in
                 re.finditer(r'<h2>第\s*(\d)\s*套试卷</h2>', html)]
    regions = []
    for i, (pos, vol) in enumerate(vol_marks):
        end = vol_marks[i + 1][0] if i + 1 < len(vol_marks) else len(html)
        regions.append((vol, html[pos:end]))

    figs = {}
    for vol, region in regions:
        for art in re.finditer(r'<article class="card".*?</article>', region, re.S):
            block = art.group(0)
            h3 = re.search(r'<h3>(.*?)</h3>', block, re.S)
            if not h3:
                continue
            title = re.sub(r'<[^>]+>', '', h3.group(1)).strip()
            m_no = re.match(r'(第\s*\d+\s*题(?:\s*[①-⑩]|\s*\(\d\))?)', title)
            if not m_no:
                continue
            no = norm_no(m_no.group(1))
            fig = re.search(r'<figure>.*?</figure>', block, re.S)
            if not fig:
                continue
            f = fig.group(0)
            svg = re.search(r'<svg.*?</svg>', f, re.S)
            cap = re.search(r'<figcaption>(.*?)</figcaption>', f, re.S)
            if not svg:
                continue
            key = f"卷{vol}-{no}"
            figs[key] = {
                "svg": svg.group(0).strip(),
                "cap": re.sub(r'<[^>]+>', '', cap.group(1)).strip() if cap else "",
            }

    with open(out, "w", encoding="utf-8") as fh:
        json.dump(figs, fh, ensure_ascii=False, indent=1)
    print(f"抽出 {len(figs)} 张图 -> {out}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法：python3 extract_figures.py 旧版.html figures.json"); sys.exit(1)
    main(sys.argv[1], sys.argv[2])
