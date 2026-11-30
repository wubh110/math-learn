# 移植与开发

把 `math-learn` 搬到别的机器、接进别的项目，或修改它时需要知道的。

---

## 一、移植

### 方式 A：作为 WorkBuddy 技能（推荐）

整个目录就是技能本体，不需要构建、没有依赖。

```bash
# 复制到用户级技能目录（对所有项目生效）
cp -R math-learn ~/.workbuddy/skills/

# 或放到项目级（只对当前项目生效）
cp -R math-learn <项目>/.workbuddy/skills/
```

重启会话后生效。技能按 `SKILL.md` 的 frontmatter 注册，`name` 字段为触发名。

### 方式 B：只需要规则，不要脚本

只复制这两样即可获得完整的写作规范：

```
SKILL.md
references/
```

`scripts/` 是自动化辅助，不装也能按规范手写。

### 依赖

| 项 | 要求 |
|---|---|
| Python | 3.8+，只用标准库（`json`/`re`/`os`/`argparse`/`collections`） |
| 第三方包 | 无 |
| 网络 | 无 |

`build_handout.py` 生成的是单文件 HTML，内联全部 CSS 与 SVG，产物不依赖任何 CDN。

---

## 二、目录

```
SKILL.md                  技能定义（七模块硬性规范、质量红线）
README.md                 方法说明：为什么这么设计、家长怎么配合
CONTRIBUTING.md           本文件：移植、数据格式、构建、校验
references/
  six-blocks.md           七模块写法规范、字数、正反例
  method-index.md         55 个可复用方法名（封闭表）
  content-schema.md       数据格式
  diagnosis.md            六类错因、三层讲法、验收四问
  figure-recipes.md       12 类 SVG 图型 + 配色令牌
scripts/
  build_handout.py        数据 + 图库 → 单文件 HTML（支持 --level 分层）
  check_blocks.py         七模块完整性 + 第一性原理四问 + 句子长度
  check_methods.py        方法名守门：未登记 / 复用率过低则报错
  check_figures.py        SVG 校验（文字越界、marker 冲突）
  extract_figures.py      从旧讲义抽 SVG 建图库
  svg_recolor.py          裸色值 → 语义令牌
```

**本仓库只放技能本体。** 题目数据、图库、生成的产物属于使用者自有内容，不随仓库提供。

---

## 三、接入自己的题目

数据放在任意目录（下文用 `work/` 示意）：

```
work/
  all.json                题目数据，格式见 references/content-schema.md
  figures.json            SVG 图库（extract_figures.py 的产物，可选）
  levels.json             分层标注（可选；不给则不分层）
  out/                    生成 HTML 的输出目录
```

`levels.json` 的键是 `<group>|<no>`，值与 `all.json` 的字段一一对应：

```json
{ "第 1 套试卷|第 1 题": "basic", "第 1 套试卷|第 2 题": "mid" }
```

值取 `basic` / `mid` / `high`：

| 值 | 含义 | 裁剪规则 |
|---|---|---|
| `basic` | 保分 | 易错留 1 条、基础留 3 条、步骤留 2 步 |
| `mid` | 提分 | 七模块完整 |
| `high` | 冲高 | 全量保留 |

`--level basic` 输出的是 **basic + mid 的累积**（保留到该层为止），因此 `basic` 24 题、`mid` 79 题、`high` 全量。

---

## 四、构建

```bash
# 不分层
python3 scripts/build_handout.py work/all.json --out work/out/讲评稿.html \
  --figures work/figures.json

# 分层
python3 scripts/build_handout.py work/all.json --out work/out/保分.html \
  --figures work/figures.json --levels work/levels.json --level basic

python3 scripts/build_handout.py work/all.json --out work/out/提分.html \
  --figures work/figures.json --levels work/levels.json --level mid
```

常用参数：

| 参数 | 说明 |
|---|---|
| `--figures` | SVG 图库 JSON；不提供则模块 2 退化为文字流程 |
| `--levels` | 分层标注 JSON |
| `--level` | `all` / `basic` / `mid` / `high` |
| `--title` / `--sub` / `--kicker` | 页头文案 |

---

## 五、校验

三个脚本都是纯静态检查，不依赖网络，可以直接接 CI：

```bash
python3 scripts/check_blocks.py work/all.json
python3 scripts/check_methods.py work/all.json
python3 scripts/check_figures.py work/figures.json
```

| 脚本 | 检查项 | 失败时 |
|---|---|---|
| `check_blocks.py` | 七模块齐全、考点 ≤18 字、步骤 ≥2、易错点 ≥2、口诀 ≤30 字；第一性原理四问齐全；`derive` 含推导连接词、不与 method 重复、与题干重合度 <85%；单句 ≤42 字 | 退出码 1 |
| `check_methods.py` | 方法名都登记在 `method-index.md`、复用率 ≥35%、总数 ≤70 | 退出码 1 |
| `check_figures.py` | 文字越界、viewBox 非法、marker id 冲突、font-size/fill 缺失 | 退出码 1 |

加 `--strict` 时提醒也算失败。

最小 CI 配置（GitHub Actions）：

```yaml
name: check
on: [push, pull_request]
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: python3 scripts/check_blocks.py work/all.json
      - run: python3 scripts/check_methods.py work/all.json
      - run: python3 scripts/check_figures.py work/figures.json
```

> 数据不在仓库里时，需要先把数据拉下来，或改用私有的数据仓库。

---

## 六、改规范前先看这三处

| 改什么 | 必读 | 注意 |
|---|---|---|
| 七模块结构 | `SKILL.md` + `six-blocks.md` | 模块序号被 `build_handout.py` 硬编码，改结构要同步改渲染函数 |
| 方法名体系 | `method-index.md` | 表是封闭的；新增必须补登记，否则 `check_methods.py` 报错 |
| 配色 | `figure-recipes.md` | 全部走语义令牌，禁止裸色值；改图库后先跑 `svg_recolor.py` |

---

## 七、已知待改进

- `method-index.md` 里 26 个方法名仍只出现一次，可继续并入相近项
- 分层目前按数量裁剪，未做到按错因定制
- 缺少限时训练与计算专项模块，只覆盖讲解维度
- `build_handout.py` 的模块序号写死在渲染函数里，调整七模块顺序需要改代码
