# 批量产出的数据格式

一道题一个对象，放在数组里。文件名随意，扩展名 `.json`。

```json
[
  {
    "no": "第 1 题",
    "title": "框架变形：面积变不变",
    "point": "平行四边形面积＋周长",
    "quiz": "原题文本，可含 HTML（如 <span class=\"k\">…</span> 表示空格、<br> 换行）",
    "options": ["A. 周长不变、面积变大", "B. …", "C. …", "D. …"],
    "note": "可选的说明（题目疑点、需核对）。没有就留空字符串",
    "think": {
      "ask": "问的是：…… 注意：……",
      "cond": "明条件：…… 暗条件：……",
      "first": {
        "fact": "基本事实：这道题背后最朴素的道理，不是公式",
        "goal": "核心目标：真正要求/判断什么",
        "limit": "关键约束：哪个可变、哪个不可变",
        "derive": "由此推出：既然…就…，所以只能用某类工具"
      },
      "method": "看到 A → 用 B（方法名）",
      "steps": [
        "第1步：做什么。为什么：依据。检查：检查什么。",
        "第2步：……"
      ],
      "verify": "用哪种方式验，验的结果"
    },
    "chart": "纯文字流程或层级图，用 \\n 换行，用 ├─ └─ ↓ 等符号",
    "chart_note": "这张图在说什么（一句话）",
    "basic": [
      "**结论名**：公式或说法。——大白话解释。",
      "……"
    ],
    "solve": [
      "解：……",
      "……",
      "答：……"
    ],
    "wrong": [
      "会怎么错 → 为什么错 → 怎么躲",
      "……"
    ],
    "key": "一句话记住（≤30 字）"
  }
]
```

## 字段规则

| 字段 | 必填 | 说明 |
|---|---|---|
| `no` | 是 | 题号，如"第 1 题""第 17 题 ①" |
| `title` | 是 | 一句话概括，不重复题号 |
| `point` | 是 | 考点，1—3 个词。渲染时会加"（考点：X）" |
| `quiz` | 是 | 原题。**逐字照录，不改数字、不改问法** |
| `options` | 否 | 选择题的选项数组 |
| `note` | 否 | 题目疑点说明；有则渲染成灰色小字 |
| `think` | 是 | 六步：ask / cond / **first** / method / steps / verify；`first` 内四问 fact/goal/limit/derive 齐全 |
| `chart` | 是 | 纯文字图示，`\n` 换行 |
| `basic` | 是 | 3—5 条，用 `**名**：` 开头加粗 |
| `solve` | 是 | 标准作答，第一条以"解："开头，末条以"答："开头 |
| `wrong` | 是 | 2—4 条，"错 → 为什么 → 怎么躲"三段式 |
| `key` | 是 | 一句话，≤30 字 |
| `figure` | **强烈建议** | 该题的 SVG 图源码（`<svg>…</svg>`）。有图时模块 2 优先渲染此图，`chart` 降级为"文字版"补充 |

### 关于 `figure` 与 `chart` 的关系

- **有 `figure`**：渲染"SVG 图 + 文字流程（折叠在下方）"——这是标准形态
- **只有 `chart`**：渲染纯文字流程图——**仅当确实画不出图时使用**，且视为不合格
- 两者都有：最好。图讲关系，文字讲步骤顺序

配图三种来源，按优先级：

1. **新建**：按 `references/figure-recipes.md` 的图型，改数字即可
2. **复用旧图**：`extract_figures.py 旧讲义.html figures.json`，再用 `--figures figures.json` 挂载（按"卷N-第M题"自动匹配）
3. **兜底**：只有文字流程

```bash
# 复用旧图的完整流程
python3 scripts/extract_figures.py 旧讲义.html figures.json
python3 scripts/check_figures.py figures.json
python3 scripts/build_handout.py all.json --out 新稿.html --figures figures.json
```

## 校验

```bash
python3 scripts/check_blocks.py data.json
```

会检查：六模块是否齐全、考点是否为空、一句话是否超 30 字、易错点是否写成三段式、标答是否有"解"和"答"。

## 生成 HTML

```bash
python3 scripts/build_handout.py data.json --out 讲评稿.html \
    --title "六年级数学奖学金卷 · 讲评稿"
```
