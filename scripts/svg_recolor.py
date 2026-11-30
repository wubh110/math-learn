"""svg_recolor.py —— 把图库 SVG 的裸色值统一映射到 CSS 语义令牌。

思路：
  外链 SVG 不能直接读父文档的 :root 变量，但同一个 DOM 里内联的 <svg> 可以。
  所以把每个色值改成 `var(--令牌)`，让它跟随主题；同时给 var() 兜底原色，
  保证脱离文档单独打开也能看。

运行：
    python3 svg_recolor.py figures.json --out figures.recolored.json
    python3 svg_recolor.py figures.json --check          # 只报映射覆盖情况
"""
import json, re, argparse, sys, collections

# ---------------------------------------------------------------------------
# 映射表：{原色: (令牌名, 兜底色)}
# 原则——按"语义"映射，不按"像不像"映射：
#   同一语义在不同图里可能用不同原色，映射后必须收敛到同一个令牌；
#   同一原色在不同语境有不同语义时，按出现频次的主语义收敛，个别拆出去。
# ---------------------------------------------------------------------------

# 语义 A：图示"关键标注 / 主结构" —— 图中被强调的量、点、线段
# 语义 D：警示 / 错误
MAP = {
    # ---------------- 文字：三层灰 ----------------
    "#20262f": ("ink-1", "#20262f"),   # 正文级文字
    "#4b5563": ("ink-2", "#4b5563"),   # 次级说明文字
    "#8a919b": ("ink-3b", "#8a919b"),   # 图注、坐标轴、弱标注
    "#9aa1ab": ("ink-3b", "#9aa1ab"),
    "#5b626b": ("ink-2", "#5b626b"),
    "#374151": ("ink-2", "#374151"),
    "#6b7280": ("ink-3", "#6b7280"),

    # ---------------- 线条 / 底色 ----------------
    "#c9cfd6": ("fig-axis", "#c9cfd6"),    # 坐标轴、辅助线
    "#fbfcfd": ("fig-bg", "#fbfcfd"),      # 图底
    "#f6f8fa": ("fig-bg", "#f6f8fa"),
    "#f3f4f6": ("fig-bg", "#f3f4f6"),
    "#ffffff": ("ink-inverse", "#ffffff"),
    "#fff":    ("ink-inverse", "#ffffff"),

    # ---------------- 品牌青：几何主图形 / 主量 ----------------
    "#0f9b8e": ("fig-brand", "#0f9b8e"),        # 主图形描边与填充
    "#0f5f57": ("brand-strong-svg", "#0f5f57"), # 主图形深色文字（在浅底上）
    "#e6f6f3": ("brand-soft", "#e6f6f3"),   # 主图形浅底
    "#f4faf9": ("brand-soft", "#f4faf9"),

    # ---------------- 橙：强调 / 次图形 / 关键数值 ----------------
    "#e8820c": ("sem-accent-strong", "#e8820c"),  # 次图形描边、强调线
    "#a35c00": ("fig-answer", "#a35c00"),    # 橙色文字（浅底上可读）
    "#8a5300": ("fig-emph", "#8a5300"),   # 图内普通强调文字（图形名、日期、步骤名）
    "#fdf1e0": ("sem-accent-soft", "#fdf1e0"),
    "#fff8e8": ("sem-accent-soft", "#fff8e8"),
    "#e8c98a": ("sem-accent-line", "#e8c98a"),
    "#f0d4ab": ("sem-accent-line", "#f0d4ab"),
    "#fffdf7": ("sem-accent-soft", "#fffdf7"),

    # ---------------- 蓝：中间步骤 / 过程量 ----------------
    "#2f66c9": ("sem-info-strong", "#2f66c9"),  # 过程标注描边与文字
    "#eaf1fd": ("sem-info-soft", "#eaf1fd"),
    "#d6e3fa": ("sem-info-line", "#d6e3fa"),
    "#9ec9e8": ("sem-info-line", "#9ec9e8"),
    "#eaf7fd": ("sem-info-soft", "#eaf7fd"),
    "#cfe3f5": ("sem-info-line", "#cfe3f5"),

    # ---------------- 绿：正确结论 / 验证通过 ----------------
    "#2f8f4e": ("sem-correct-strong", "#2f8f4e"),
    "#1b7f4f": ("sem-correct-deep", "#1b7f4f"),
    "#0f766e": ("sem-correct", "#0f766e"),
    "#eaf7ee": ("sem-correct-soft", "#eaf7ee"),
    "#eaf7ef": ("sem-correct-soft", "#eaf7ef"),
    "#cfe9d8": ("sem-correct-line", "#cfe9d8"),
    "#cdeada": ("sem-correct-line", "#cdeada"),

    # ---------------- 红：警示 / 错误 / 反例 ----------------
    "#c93a34": ("fig-hilite", "#c93a34"),     # 默认"关键标注"；含错误词的在下面二次改写
    "#a33c37": ("fig-hilite", "#a33c37"),
    "#fdeceb": ("fig-hilite-soft", "#e8f0fc"),
    "#e5b4b1": ("fig-hilite-soft", "#e8f0fc"),
    "#d9a3a0": ("fig-hilite-soft", "#e8f0fc"),

    # ---------------- 紫：方法 / 推理路径 ----------------
    "#7a5cc4": ("sem-method-strong", "#7a5cc4"),
    "#6b46c1": ("sem-method", "#6b46c1"),
    "#4a3785": ("sem-method-text", "#4a3785"),
    "#8b7ab5": ("sem-method-text-2", "#8b7ab5"),
    "#f1ecfb": ("sem-method-soft", "#f1ecfb"),
    "#f5f3ff": ("sem-method-soft", "#f5f3ff"),
    "#f7f3fe": ("sem-method-soft", "#f7f3fe"),
    "#dcd0f5": ("sem-method-line", "#dcd0f5"),

    # ---------------- 原题纸色 ----------------
    "#faf8f2": ("bg-quiz", "#faf8f2"),
    "#e2ddd0": ("sem-accent-line", "#e2ddd0"),
}

# 需要新建的、SVG 专用的令牌（比 UI 令牌多一档"strong"，
# 因为图里常常需要比正文更饱和的色来承受大面积填充）
EXTRA_TOKENS = {
    "fig-axis":   "#c9cfd6",
    "fig-bg":     "#fbfcfd",
    "brand-strong-svg": "#0f5f57",
    "sem-accent-strong": "#e8820c",
    "sem-info-strong": "#2f66c9",
    "sem-correct-strong": "#2f8f4e",
    "sem-warn-strong": "#c93a34",
    "sem-method-strong": "#7a5cc4",
    "ink-3b": "#6b7280",
    "fig-brand": "#0f9b8e",
}

COLOR_RE = re.compile(r'"#([0-9a-fA-F]{3,6})"')

# 错误 / 反例：文字里带这些词，才升级为"警示"语义
ERR_WORDS = ("✗", "错", "不推荐", "不够", "≠", "非质数", "只能", "⚠", "容易算错", "规则不能串用")

# 审题提醒：带这些标记的，属于"看题时该留意的一句"，不是图形变化量
FLAG_WORDS = ("↑", "陷阱", "分水岭", "注意", "限制", "上限", "这个词", "别忘", "警惕",
              "落在这里", "先算", "远不足")

# 待求量：图里被追问的东西
TARGET_WORDS = ("?", "？", "待求", "要求", "算一算", "求")

# 已知量 / 枚举候选：不是"变化"，别跟着变化量一起涂蓝
GIVEN_WORDS = ("不变", "已知", "都是", "原为", "相等", "条", "格")

# 纯数字（含分数、小数、带单位）—— 多半是枚举出来的候选值或刻度，
# 归到"待求量"的蓝（它们是在被逐一检验的对象），不是"变化量"
PLAIN_VALUE_RE = re.compile(r"^[\d\s.,/:×÷+\-−=%~cmkgL元人天分杯个°()（）→→↑]*$")

# <text ... fill="var(--fig-hilite,#c93a34)">内容</text>
TEXT_FILL_RE = re.compile(
    r'(<text[^>]*?fill="var\(--fig-hilite,#c93a34\)"[^>]*>)([^<]*)(</text>)'
)


def classify_hilite(svg):
    """把蓝系的"变化标注"再拆成三类，避免图里只有一种蓝、看不出层次。

    ① 警示红  —— 文字含 ERR_WORDS（✗ 常见错、≠、不够）
    ② 审题提醒 —— 含 FLAG_WORDS（↑ 先算、陷阱、分水岭、限制词）
    ③ 待求量  —— 含 TARGET_WORDS（?、r、P 这类被追问的量）
    ④ 变化量  —— 其余默认（拉动、剪掉、挖去、折返、涨跌）
    """
    def sub(m):
        head, body, tail = m.group(1), m.group(2), m.group(3)
        txt = body.strip()
        if any(w in body for w in ERR_WORDS):
            tok = "sem-warn-strong,#b83029"
        elif any(w in body for w in FLAG_WORDS):
            tok = "fig-flag,#1e40af"
        elif any(w in body for w in TARGET_WORDS) or txt in ("r", "P", "?", "？"):
            tok = "fig-target,#0369a1"
        elif any(w in body for w in GIVEN_WORDS) or PLAIN_VALUE_RE.match(txt):
            # 已知量、枚举候选、刻度值：不是"变化"，用待求量的蓝
            tok = "fig-target,#0369a1"
        else:
            return m.group(0)  # 保持 fig-hilite：真正在"动"的量
        return head.replace("var(--fig-hilite,#c93a34)", f"var(--{tok})") + body + tail
    return TEXT_FILL_RE.sub(sub, svg)


def recolor_svg(svg, stats):
    """把 svg 里所有 " #xxxxxx " 形式的色值换掉。"""
    def sub(m):
        raw = m.group(0)
        key = "#" + m.group(1).lower()
        if key in MAP:
            tok, pad = MAP[key]
            stats[key] += 1
            return f'"var(--{tok},{pad})"'
        stats[key + "\x00MISS"] += 1
        return raw
    return classify_hilite(COLOR_RE.sub(sub, svg))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", default="")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    figs = json.load(open(a.src, encoding="utf-8"))
    stats = collections.Counter()
    out = {}
    for k, v in figs.items():
        nv = dict(v)
        if v.get("svg"):
            nv["svg"] = recolor_svg(v["svg"], stats)
        out[k] = nv

    hit = sum(n for c, n in stats.items() if not c.endswith("\x00MISS"))
    miss = sum(n for c, n in stats.items() if c.endswith("\x00MISS"))
    print(f"已映射 {hit} 处，未映射 {miss} 处，覆盖 {hit/(hit+miss):.1%}")
    if miss:
        print("未映射色值：")
        for c, n in stats.most_common():
            if c.endswith("\x00MISS"):
                print("  ", c.replace("\x00MISS", ""), n)
        # 未映射的不阻断，原样保留

    if not a.check and a.out:
        json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
        print("写出", a.out)


if __name__ == "__main__":
    main()
