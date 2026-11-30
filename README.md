# math-learn

把数学试卷拆解成「看懂 → 照做 → 能迁移」的七模块讲评稿，并跟踪学习进度。

面向**成绩落后的学生**（六年级）。目标不是讲更多题，而是让她把该拿的分拿到。

## 七模块结构

每道题固定七块，顺序不变：

| 序 | 模块 | 回答什么问题 |
|---|---|---|
| 1 | 解题思路 | 第一步看什么？为什么看这个？ |
| 2 | 思路图示 | 能不能用一张图看见关系？ |
| 3 | 涉及的基础知识 | 需要哪几条结论？ |
| 4 | 标准作答 | 照抄就能得分的写法 |
| 5 | 易错点 | 会怎么错？为什么错？怎么躲？ |
| 6 | 一句话记住 | 一句能搬走的口诀 |
| 7 | 自检：真的会了吗 | 自己能不能独立做出来？ |

### 模块 1 内部固定六步

```
① 审题 → ② 提取条件 → ③ 第一性原理思考 → ④ 确定方法 → ⑤ 分步求解 → ⑥ 检查答案
```

第 ③ 步是核心：**先拆底层事实，再谈方法**。四问固定——基本事实 / 核心目标 / 关键约束 / 由此推出。目的是让「选方法」成为推导的必然结果，而不是抓一个公式碰运气。

## 三层材料

| 文件 | 给谁 | 题量 |
|---|---|---|
| `数学讲评稿-保分层.html` | 学生现在就用 | 24 |
| `数学讲评稿-提分层.html` | 保分层过半后再上 | 79 |
| `数学讲评稿-全量.html` | 家长备课，不给孩子 | 102 |

判层数据在 `mathlearn/levels.json`。

## 进度怎么看

讲评稿里有两个状态，都存 localStorage（跟着浏览器走，不联网）：

- **卡片右上角三个圆钮**：✓ 已掌握 / ~ 半懂 / ✗ 还不会
- **模块 7 的四条自检**：勾选状态独立保存，四条全勾才会出现「可以划掉了」

顶部搜索框可搜题号、标题、考点；三个筛选按钮按状态过滤。

> 注意：localStorage 只存在当前浏览器。换设备、清缓存会丢。**重要的进度请截图或记在下面的跟踪表里。**

## 进度跟踪

`PROGRESS.md` 是给家长看的唯一入口。记录方式：

- 每次练习后追加一条（模板在文件里）
- 只记可验证的事实：哪题独立做对、哪题提示后做对、卡在哪一步
- 不写"感觉差不多""应该会了"

`PROGRESS.md` 里的「错因分布」用于判断该补哪一块：某一类累计超过 5 次，问题就不在这道题。

## 内容说明

本仓库包含面向一名六年级学生的实际教学材料。数据文件里的题目来自学校试卷，已去除学校名称与姓名；题号保留「第 N 套试卷」的原始编号，便于与纸质卷对照。

如需把他人的题目接入本技能，按 `references/content-schema.md` 的格式准备数据，然后跑 `build_handout.py` 即可。

## 目录

```
SKILL.md                  技能定义（七模块硬性规范、质量红线）
references/
  six-blocks.md           七模块写法规范、字数、正反例
  method-index.md         55 个可复用方法名（封闭表）
  content-schema.md       数据格式
  diagnosis.md            错因诊断、三层讲法、验收四问
  figure-recipes.md       12 类 SVG 图型 + 配色令牌
scripts/
  build_handout.py        数据 + 图库 → 单文件 HTML（支持 --level 分层）
  check_blocks.py         七模块完整性 + 第一性原理四问 + 句子长度
  check_methods.py        方法名守门：未登记 / 复用率过低则报错
  check_figures.py        SVG 校验（文字越界、marker 冲突）
  extract_figures.py      从旧讲义抽 SVG 建图库
  svg_recolor.py          裸色值 → 语义令牌
assets/
  sample-handout.html     范例成品
data/
  all.json                102 题全量数据（七模块）
  figures.json            101 张 SVG 图库（已令牌化）
  levels.json             分层标注
outputs/
  数学讲评稿-保分层.html    24 题，当前阶段用
  数学讲评稿-提分层.html    79 题
  数学讲评稿-全量.html      102 题，家长备课用
PROGRESS.md               学习进度跟踪（家长入口）
```

## 重新生成

```bash
# 保分层
python3 scripts/build_handout.py data/all.json --out outputs/保分.html \
  --figures data/figures.json --levels data/levels.json --level basic

# 提分层
python3 scripts/build_handout.py data/all.json --out outputs/提分.html \
  --figures data/figures.json --levels data/levels.json --level mid

# 全量
python3 scripts/build_handout.py data/all.json --out outputs/全量.html \
  --figures data/figures.json --levels data/levels.json

# 校验
python3 scripts/check_blocks.py data/all.json
python3 scripts/check_methods.py data/all.json
python3 scripts/check_figures.py data/figures.json
```

## 当前状态

- 102 题 × 7 模块，校验 0 错误 0 提醒
- 55 个方法名，复用率 53%，索引与实用 100% 对齐
- 101 张 SVG，0 越界 0 冲突
