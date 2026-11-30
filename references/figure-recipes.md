# 图示图型配方

12 类已验证的 SVG 图型。**先挑图型、改数字，不要从零写坐标。**

配色（**必须写成 `var(--令牌, 兜底色)`，不要写裸色值**）：

| 语义 | 令牌 | 描边/文字 | 浅填充令牌 | 浅填充兜底 | 对比度 |
|---|---|---|---|---|---|
| 图形主结构（几何体、主量） | `--fig-brand` | `#0f9b8e` | `--brand-soft` | `#e6f6f3` | — |
| 主结构上的深色文字 | `--brand-strong-svg` | `#0f5f57` | — | — | 6.74 |
| 次图形 / 强调线 | `--sem-accent-strong` | `#b35f09` | `--sem-accent-soft` | `#fdf1e0` | 5.14 / 白 |
| 图内普通强调文字（图形名、时刻名） | `--fig-emph` | `#8a5300` | — | — | 5.98 |
| 图内答案值（最终结果、结论数） | `--fig-answer` | `#a55808` | — | — | 4.78 |
| 中间步骤 / 过程量 | `--sem-info-strong` | `#2f66c9` | `--sem-info-soft` | `#eaf1fd` | 4.79 |
| 正确结论 / 验证通过 | `--sem-correct-strong` | `#287d43` | `--sem-correct-soft` | `#eaf7ef` | 4.64 |
| 错误 / 反例 / ✗ | `--sem-warn-strong` | `#b83029` | `--sem-warn-soft` | `#fdeceb` | 5.26 |
| 推理路径 / 方法 | `--sem-method-strong` | `#7a5cc4` | `--sem-method-soft` | `#f1ecfb` | — |
| 图内弱文字（图注、坐标值） | `--ink-3` | `#6b7280` | — | — | 4.83 / 白 |
| 图内正文 | `--ink-1` | `#20262f` | — | — | 15.8 / 白 |
| 坐标轴 / 辅助虚线 | `--fig-axis` | `#c9cfd6` | — | — | 1.5（线条，按 WCAG 1.4.11 不适用） |
| 图底 | `--fig-bg` | `#fbfcfd` | — | — | — |

写法的正确姿势：

```svg
<!-- ✅ 跟随主题，脱离文档也有兜底 -->
<text fill="var(--ink-1,#20262f)">A</text>
<rect fill="var(--sem-info-soft,#eaf1fd)" stroke="var(--sem-info-strong,#2f66c9)"/>

<!-- ❌ 裸色值：换个主题就露馅，且无法统一审计 -->
<text fill="#20262f">A</text>
```

### 变化标注的三档蓝（最容易用错的一组）

图里"指出变化、圈出待求量、提醒一句注意"这三类，都归蓝系，用三档深浅分开。**不要用红**——红已经被"错误 / 反例"占住了：

| 用途 | 令牌 | 色值 | 典型文字 | 对比度 |
|---|---|---|---|---|
| 变化量 | `--fig-hilite` | `#1565c0` | 拉动、剪掉 2cm、挖去、折返、蒸发 20g、向左移动 | 5.75 |
| 待求量 | `--fig-target` | `#0369a1` | `?`、`r`、`P`、枚举出的候选值（30 / 60 / 90） | 5.93 |
| 审题提醒 | `--fig-flag` | `#1e40af` | ↑ 先算这一步、陷阱：…、这个词是分水岭、上限 | 8.72 |

三档的顺序是**从"动作"到"对象"到"提醒"**，深浅递增。判断口诀：

- 在"动"的量（变多、变少、被拿走）→ `--fig-hilite`
- 被追问、要你算出来的量 → `--fig-target`
- 一句话提醒你"注意看这里" → `--fig-flag`
- 真的错了、不等于、不够 → `--sem-warn-strong`（红，`#b83029`）

`svg_recolor.py` 的 `classify_hilite()` 会按文字内容自动分这四类，改图后跑一遍即可，不用手工挑色。但仍要**人工复查**：如果一句"变化量"被误判成"待求量"，改文字里的关键词（加"↑"归到提醒，加"?"归到待求）。

**语义纪律**：一色一义，不许挪用。
- 红只表示「错 / 危险 / 反例」，绝不拿红画普通图形或强调好看的地方。
- 橙只表示「考点 / 关键数值 / 次图形」，不表示「错」。
- 绿只表示「对 / 结论」，不表示「颜色清淡的装饰」。
- 同一张图里出现两种红、两种橙，先怀疑自己用错了语义。

通用规则：
- `viewBox` 宽 460—700，高度按内容；左边距 ≥ 30，右边距 ≥ 20（给标注重位置）
- 所有 `<text>` 显式写 `font-size` 和 `fill`；居中一定写 `text-anchor="middle"`
- `<marker>` 的 id 全局唯一
- 不要为了省事把长文字放在 viewBox 边界外——会被静默裁掉

---

## 1. 数轴 / 线段（行程、分点、区间）

```svg
<svg viewBox="0 0 620 140" role="img" aria-label="AB 之间两点">
  <line x1="40" y1="80" x2="580" y2="80" stroke="#20262f" stroke-width="2.4"/>
  <line x1="40" y1="72" x2="40" y2="88" stroke="#20262f" stroke-width="2"/>
  <line x1="220" y1="72" x2="220" y2="88" stroke="#2f66c9" stroke-width="2"/>
  <line x1="580" y1="72" x2="580" y2="88" stroke="#20262f" stroke-width="2"/>
  <text x="40" y="108" font-size="13" fill="#20262f" text-anchor="middle">A</text>
  <text x="220" y="108" font-size="13" fill="#2f66c9" text-anchor="middle">X</text>
  <text x="580" y="108" font-size="13" fill="#20262f" text-anchor="middle">B</text>
  <text x="130" y="60" font-size="12" fill="#8a919b" text-anchor="middle">60</text>
  <text x="400" y="60" font-size="12" fill="#8a919b" text-anchor="middle">?</text>
</svg>
```

要点：分点位置按"比例 × 可用宽度"算，**不要等距**（长度要能反映真实比例）。

## 2. 时间轴（倒推、多时刻）

竖排阶段 + 向下箭头，每阶段一个圆角矩形。

```svg
<svg viewBox="0 0 620 240" role="img" aria-label="三个时刻">
  <rect x="60" y="30" width="500" height="34" rx="8" fill="#eaf2fb" stroke="#2f66c9"/>
  <text x="310" y="52" font-size="13" fill="#2f66c9" text-anchor="middle">第 48 天：1/4</text>
  <line x1="310" y1="64" x2="310" y2="84" stroke="#8a919b" stroke-width="1.6"/>
  <path d="M310,88 L306,80 M310,88 L314,80" stroke="#8a919b" stroke-width="1.6"/>
  <text x="330" y="80" font-size="11" fill="#8a919b">×2</text>
  <rect x="60" y="90" width="500" height="34" rx="8" fill="#fdf3e5" stroke="#e8820c"/>
  <text x="310" y="112" font-size="13" fill="#c2680a" text-anchor="middle">第 49 天：1/2</text>
  <rect x="60" y="150" width="500" height="34" rx="8" fill="#eaf7ef" stroke="#1b7f4f"/>
  <text x="310" y="172" font-size="13" fill="#1b7f4f" text-anchor="middle">第 50 天：1（满）</text>
</svg>
```

## 3. 数量对比条（两个量谁多谁少）

横条 + 数值标在条右端。

```svg
<svg viewBox="0 0 620 150" role="img" aria-label="甲乙对比">
  <text x="60" y="46" font-size="13" fill="#8a919b">甲</text>
  <rect x="90" y="30" width="380" height="26" fill="#e6f6f3" stroke="#0f9b8e" stroke-width="1.6"/>
  <text x="480" y="48" font-size="12" fill="#0f9b8e">9000</text>
  <text x="60" y="96" font-size="13" fill="#8a919b">乙</text>
  <rect x="90" y="80" width="238" height="26" fill="#fdf1e0" stroke="#e8820c" stroke-width="1.6"/>
  <text x="338" y="98" font-size="12" fill="#e8820c">5625</text>
</svg>
```

## 4. 份数分配条（按比分配、单位 1）

整条按份数切分，每段标份数与归属。

```svg
<svg viewBox="0 0 620 120" role="img" aria-label="5比3分份">
  <rect x="60" y="40" width="312" height="34" fill="#e6f6f3" stroke="#0f9b8e" stroke-width="1.6"/>
  <rect x="372" y="40" width="188" height="34" fill="#fdf1e0" stroke="#e8820c" stroke-width="1.6"/>
  <text x="216" y="62" font-size="12.5" fill="#0f9b8e" text-anchor="middle">快车 5 份</text>
  <text x="466" y="62" font-size="12.5" fill="#e8820c" text-anchor="middle">慢车 3 份</text>
  <line x1="372" y1="32" x2="372" y2="82" stroke="#c93a34" stroke-width="1.8"/>
</svg>
```

宽度算法：`段宽 = 总宽 × 份数 ÷ 总份数`。

## 5. 几何切分（组合图形、扇形阴影）

多边形 + 内部虚线分割 + 区域标注。

```svg
<svg viewBox="0 0 400 260" role="img" aria-label="正方形切四块">
  <rect x="60" y="30" width="200" height="200" fill="#ffffff" stroke="#20262f" stroke-width="2"/>
  <rect x="60" y="30" width="160" height="160" fill="#e6f6f3" stroke="#0f9b8e" stroke-width="1.8"/>
  <rect x="220" y="30" width="40" height="160" fill="#fdf1e0" stroke="#e8820c" stroke-width="1.6"/>
  <rect x="60" y="190" width="160" height="40" fill="#fdf1e0" stroke="#e8820c" stroke-width="1.6"/>
  <rect x="220" y="190" width="40" height="40" fill="#f4f0fd" stroke="#6b46c1" stroke-width="1.6"/>
  <text x="140" y="112" font-size="15" fill="#0f9b8e" text-anchor="middle">x²</text>
  <text x="240" y="112" font-size="12" fill="#e8820c" text-anchor="middle">3x</text>
  <text x="140" y="214" font-size="12" fill="#e8820c" text-anchor="middle">3x</text>
  <text x="240" y="214" font-size="12" fill="#6b46c1" text-anchor="middle">9</text>
</svg>
```

阴影用 `fill="#c9cfd6" opacity="0.55"`，**不要用纯黑**。

## 6. 旋转 / 平移拼合（割补、等积变形）

"前 → 后"左右并排，中间一个箭头，各自内部标注变化。

```svg
<svg viewBox="0 0 620 260" role="img" aria-label="旋转前后">
  <path d="M60,60 L220,60 L220,200 Z" fill="#e6f6f3" stroke="#0f9b8e" stroke-width="1.8"/>
  <path d="M60,60 L60,130 L150,130 Z" fill="#c9cfd6" opacity="0.55" stroke="#8a919b"/>
  <text x="140" y="228" font-size="12" fill="#8a919b" text-anchor="middle">旋转前</text>
  <text x="262" y="134" font-size="15" fill="#8a919b" text-anchor="middle">→</text>
  <path d="M330,60 L490,60 L490,200 Z" fill="#e6f6f3" stroke="#0f9b8e" stroke-width="1.8"/>
  <path d="M330,60 L420,140 L490,200 Z" fill="#c93a34" opacity="0.28" stroke="#c93a34"/>
  <text x="410" y="228" font-size="12" fill="#8a919b" text-anchor="middle">旋转后：拼成"大减小"</text>
</svg>
```

## 7. 角度与钟面

圆 + 12 个刻度文字 + 两条指针 + 扇形标出夹角。

```svg
<svg viewBox="0 0 560 340" role="img" aria-label="8点30分夹角">
  <circle cx="180" cy="160" r="110" fill="#fffdf7" stroke="#20262f" stroke-width="2.4"/>
  <text x="180" y="66" font-size="12" fill="#8a919b" text-anchor="middle">12</text>
  <text x="290" y="165" font-size="12" fill="#8a919b" text-anchor="middle">3</text>
  <text x="180" y="266" font-size="12" fill="#8a919b" text-anchor="middle">6</text>
  <text x="70" y="165" font-size="12" fill="#8a919b" text-anchor="middle">9</text>
  <path d="M180,160 L180,270 A110,110 0 0 1 73.7,192.5 Z" fill="#e8820c" opacity="0.22"/>
  <line x1="180" y1="160" x2="180" y2="270" stroke="#c93a34" stroke-width="3.4"/>
  <line x1="180" y1="160" x2="73.7" y2="192.5" stroke="#2f66c9" stroke-width="4"/>
  <circle cx="180" cy="160" r="5" fill="#20262f"/>
  <text x="132" y="228" font-size="14" fill="#c2680a">75°</text>
</svg>
```

指针坐标：`x = cx + r·sin(角度)`，`y = cy − r·cos(角度)`，角度从 12 点顺时针算。

## 8. 柱状 / 扇形统计

柱状：每柱 `高 = 总量比例 × 可用高度`。扇形：四块分别用 `path` 画弧，标注写在扇区内侧。

```svg
<svg viewBox="0 0 300 220" role="img" aria-label="扇形">
  <circle cx="120" cy="105" r="78" fill="#f3f4f6"/>
  <path d="M120,105 L198,105 A78,78 0 0 0 120,27 Z" fill="#6b46c1" opacity="0.72"/>
  <path d="M120,105 L120,27 A78,78 0 0 0 40.9,81 Z" fill="#0f9b8e" opacity="0.72"/>
  <path d="M120,105 L40.9,81 A78,78 0 0 0 46.6,158 Z" fill="#e8820c" opacity="0.78"/>
  <path d="M120,105 L46.6,158 A78,78 0 0 0 198,105 Z" fill="#9aa1ab" opacity="0.68"/>
  <text x="163" y="72" font-size="10.5" fill="#fff" text-anchor="middle">教育</text>
</svg>
```

## 9. 流程框图

三到五个圆角矩形 + 箭头，每框一句话。

```svg
<svg viewBox="0 0 620 200" role="img" aria-label="三步流程">
  <rect x="30" y="60" width="160" height="70" rx="9" fill="#f4f0fd" stroke="#6b46c1" stroke-width="1.8"/>
  <text x="110" y="100" font-size="13" fill="#6b46c1" text-anchor="middle">① 比例</text>
  <line x1="196" y1="95" x2="226" y2="95" stroke="#8a919b" stroke-width="2"/>
  <path d="M230,95 L222,91 M230,95 L222,99" stroke="#8a919b" stroke-width="2"/>
  <rect x="234" y="60" width="160" height="70" rx="9" fill="#e6f6f3" stroke="#0f9b8e" stroke-width="1.8"/>
  <text x="314" y="100" font-size="13" fill="#0f9b8e" text-anchor="middle">② 内项积=外项积</text>
  <line x1="400" y1="95" x2="430" y2="95" stroke="#8a919b" stroke-width="2"/>
  <path d="M434,95 L426,91 M434,95 L426,99" stroke="#8a919b" stroke-width="2"/>
  <rect x="438" y="60" width="150" height="70" rx="9" fill="#eaf7ef" stroke="#1b7f4f" stroke-width="1.8"/>
  <text x="513" y="100" font-size="13" fill="#1b7f4f" text-anchor="middle">③ 整体代入</text>
</svg>
```

## 10. 层级分类树（`├─ └─` 的画法）

用一个竖线 + 若干横线，末端接文字。

```svg
<svg viewBox="0 0 620 180" role="img" aria-label="分类树">
  <text x="40" y="34" font-size="13" fill="#20262f">百分数问题</text>
  <line x1="58" y1="44" x2="58" y2="140" stroke="#c9cfd6" stroke-width="1.6"/>
  <line x1="58" y1="62" x2="86" y2="62" stroke="#c9cfd6" stroke-width="1.6"/>
  <text x="92" y="66" font-size="12" fill="#2f66c9">求部分 → 整体 × 百分率</text>
  <line x1="58" y1="98" x2="86" y2="98" stroke="#c9cfd6" stroke-width="1.6"/>
  <text x="92" y="102" font-size="12" fill="#0f9b8e">求整体 → 部分 ÷ 百分率</text>
  <line x1="58" y1="134" x2="86" y2="134" stroke="#c9cfd6" stroke-width="1.6"/>
  <text x="92" y="138" font-size="12" fill="#e8820c">求百分率 → 部分 ÷ 整体</text>
</svg>
```

## 11. 百分比条（占比、部分整体）

一条 100% 的横条，按百分比切段，段内写名称与百分比。

分界位置：`x = 起点 + 总宽 × 累计百分比`。

## 12. 锥柱对比（1/3 关系、体积对比）

同底等高的圆锥与圆柱并排，中间画三个"倒水"箭头。

```svg
<svg viewBox="0 0 560 250" role="img" aria-label="三锥一柱">
  <path d="M90,40 L50,190 A40,10 0 0 0 130,190 Z" fill="#fdf1e0" stroke="#e8820c" stroke-width="1.8"/>
  <ellipse cx="90" cy="190" rx="40" ry="10" fill="#fdf1e0" stroke="#e8820c" stroke-width="1.4"/>
  <text x="90" y="222" font-size="12" fill="#e8820c" text-anchor="middle">圆锥</text>
  <rect x="340" y="40" width="80" height="150" fill="#e6f6f3" stroke="#0f9b8e" stroke-width="1.8"/>
  <ellipse cx="380" cy="190" rx="40" ry="10" fill="#e6f6f3" stroke="#0f9b8e" stroke-width="1.4"/>
  <text x="380" y="222" font-size="12" fill="#0f9b8e" text-anchor="middle">圆柱</text>
  <line x1="180" y1="120" x2="320" y2="120" stroke="#8a919b" stroke-width="2"/>
  <path d="M324,120 L316,116 M324,120 L316,124" stroke="#8a919b" stroke-width="2"/>
  <text x="250" y="110" font-size="12" fill="#8a919b" text-anchor="middle">3 锥 = 1 柱</text>
</svg>
```

---

## 写完必做：自动校验

```bash
python3 scripts/check_figures.py figures.json
```

会检查：文字是否超出 viewBox、viewBox 是否合法、`marker` id 是否重复、`<text>` 有没有漏写 font-size / fill。

## 常见返工原因（按出现频率）

1. **文字越界**（最常见）——长标注放在 x 接近 viewBox 右边界处，被裁掉。
2. **标注重叠**——两条标注挤在同一 y 上，改为错开或换 `text-anchor="end"`。
3. **marker id 冲突**——多图都用 `id="arrow"`，箭头全部消失或指错方向。
4. **比例失真**——数轴上的分点等距画，但题目里的长度不等。
5. **忘了 `text-anchor="middle"`**——居中标注全部右移，看起来像错位。
