# 悬浮导航与题型标注（含定位踩坑）

处理"题目多、要快速定位"的页面时，导航、题型标注、锚点跳转的经验沉淀。

---

## 一、题型标注：和真实试卷一一对应

### 数据结构

趋势每条题都该有一个 `type` 字段，值按真实试卷题型命名：

```
选择题 / 填空题 / 计算题 / 应用题 / 解答题·几何 / 解方程
```

### 怎么推断题型（没有原始试卷信息时）

按两个信号推断，可靠度很高：

| 信号 | 判断 |
|---|---|
| 有 `options` 字段（4 个选项） | 选择题 |
| 题号位置 11–16 | 填空题 |
| 题号 17（含 ①~⑤ 小题） | 计算题 |
| 题号 18（几何/脱式计算） | 解答题·几何 或 计算题 |
| 题号 ≥19 | 应用题 |

**注意**：不同套卷结构可能不同（本例第 4 套只有 21 题、第 17 题是"求未知数"、第 18 题是"脱式计算"），推断后要人工复核，尤其 17/18 题这两道大题。

### 题型出现在哪两处

1. **卡片头部徽章** `.hd .ty`：显示完整题型（"选择题"），方便核对试卷
2. **导航项** `.fnav-t`：只显示**单字**（"选"），省空间

单字映射：

```
选择题 → 选　填空题 → 填　计算题 → 算
应用题 → 应　解答题·几何 → 几　解方程 → 方
```

若觉得单字不清，可换成其他字（如"解""图"），但**卡片徽章始终保留完整题型**，不要为了省空间把徽章也精简。

---

## 二、悬浮导航的设计要点

### 结构

```
<nav class="fnav" id="fnav">
  <button class="fnav-x">×</button>            <!-- 收起 -->
  <div class="fnav-h">题目导航 <button class="fnav-fold">收起</button></div>
  <div class="fnav-bd">                         <!-- 可滚动主体 -->
    <div class="fnav-g">卷名</div>
      <a href="#qN"><span class="fnav-t">选</span><span class="fnav-no">1</span></a>
      ...
  </div>
</nav>
```

### 三个关键交互

1. **滚动高亮**：IntersectionObserver 观察每张卡片，进入视野则高亮对应导航项（`aria-current` 或 `.cur`）
2. **收起/展开**：点「收起」或 × 收成竖条，点竖条再展开
3. **窄屏自动折叠**：媒体查询断点以下默认收起，防止遮挡正文

### 响应式断点（关键：别让导航压正文）

正文 `.wrap` 有 `max-width:900px` 居中。导航固定宽度 W，若要完整悬浮不遮挡，需要：

```
视口宽度 ≥ 900 + 2×W + 边距
```

本例 W=112px，故：

| 视口宽度 | 导航状态 |
|---|---|
| ≥1200px | 完整悬浮（112px） |
| 1180–1200px | 自动折叠成竖条 |
| <1180px | 折叠成竖条，点开临时展开 |

**错误示范**：当初设断点 `max-width:900px` 隐藏，结果 1024px 时正文已占满、导航压到正文上。**断点必须基于"正文宽度 + 导航宽度"计算，不是拍脑袋。**

### 折叠态要醒目

教训：折叠成"34px 无名小圆点（☰）"时，白色小圆点贴屏幕右边，太淡太小，用户完全看不到，以为导航没了。

**正确做法**：折叠态显示「题目导航」四个字的**竖向文字条**（橙色加粗），一眼可见。

```css
.fnav.folded::after{content:"题\A 目\A 导\A 航"; /* \A 是 CSS 换行 */
  color:var(--sem-accent);font-size:12px;font-weight:700;white-space:pre}
```

---

## 三、导航定位偏差（这次最大的坑）

### 现象

点击导航项，目标题偏差几万像素，完全对不上。

### 根因排查过程（逐步逼近真相）

1. 先以为是**锚点 id 不对**——验证后 id 正确
2. 再以为是 **content-visibility 懒渲染**让 rect 算错——去掉后仍偏
3. 再以为是 **卡片高度动态变化**（字体/图片懒加载）——实测高度没变
4. **最终定位**：`html{scroll-behavior:smooth}` 是真凶

### 真相

`smooth` 让锚点跳转变成了**平滑滚动动画**。点击后页面在动画中间态，取值时还没滚到位，看起来就"偏了"。实测：点击后立即取位置偏 4 万像素，**等 2 秒动画跑完就精确了**。

### 修复方案（三管齐下）

1. **`scroll-behavior:smooth` → `auto`**（主修复，瞬时滚动，定位精确）
2. **去掉 `.card` 的 `content-visibility:auto`**——102 张卡片的场景不需要这个优化，却让懒渲染下的 `getBoundingClientRect` 返回错误位置
3. **导航点击改用 JS 精确滚动**：

```js
a.addEventListener('click', function(e){
  e.preventDefault();                    // 拦截原生锚点
  var target = document.getElementById(id);
  void target.offsetHeight;              // 强制重排，拿到真实高度
  var top = target.getBoundingClientRect().top + window.pageYOffset - 64;
  window.scrollTo({top: top, behavior:'auto'});  // 瞬时
  // 若嵌 iframe 且 window 无滚动条，scrollTo 会失效，需再兜底 scrollIntoView（见「四」）
  history.replaceState(null, '', '#'+id);        // 更新 URL 不触发二次滚动
});
```

配合 `html{scroll-padding-top:64px}`（给 sticky 工具条让位），目标是**精确停在 64px**。

### 教训沉淀

- **全局 `scroll-behavior:smooth` 不要轻易用**：它会和锚点跳转、动态内容高度、懒渲染叠加，制造"定位不准"的假象。要平滑滚动，宁可用 JS 在**滚动完成后**再取位置，也不要在全局设 smooth。
- **验证定位要用"等动画完成后再取值"**，不要点击后立即 `getBoundingClientRect`。本例就是立即取值误导排查了大半天。
- **content-visibility 慎用**：它省的性能在百张卡片级别可忽略，但带来的 rect 计算错位问题很难查。

---

## 四、交互 JS 缺失 + 折叠态断接（2026·另一批坑）

### 现象

导航点不动——点导航项不跳转、点「收起」「×」「竖条」都没反应。外观一切正常，就是"开了没反应"。

### 根因一：脚本只给结构，不给交互

`build_handout.py` 只输出 `.fnav` 的 HTML 和 CSS，**`<script>` 里根本没有导航的交互代码**（点击滚动、收起/展开、滚动高亮、窄屏折叠），这些都要生成后自己补。别因为"技能内置了导航"就以为交互也有了——结构和交互是两件事。

### 根因二：两套折叠 class 没接上（这次最隐蔽）

桌面和窄屏用了**两套不同的折叠 class，而且初始状态对不上**：

| 折叠态 | 用的 class | 触发 |
|---|---|---|
| 桌面手动收起 | `.folded` | 点「收起」/「×」 |
| 窄屏(<1180px)自动折叠 | `:not(.open)`（媒体查询） | 视口变窄自动收 |

窄屏下初始态**既不 `.folded` 也不 `.open`**，是纯靠媒体查询折叠的。如果"点竖条展开"的判断写成：

```js
// ❌ 错：窄屏初始态没有 folded 类，永远进不来
fnav.addEventListener('click', function(e){
  if (fnav.classList.contains('folded') && e.target === fnav) { expand(); }
});
```

那么窄屏下点竖条**永远打不开**。

### 正确写法：两态统一收拢

```js
function isCollapsed(){
  return fnav.classList.contains('folded') ||
         (window.innerWidth < 1180 && !fnav.classList.contains('open'));
}
function collapse(){ fnav.classList.add('folded'); fnav.classList.remove('open'); }
function expand(){ fnav.classList.remove('folded'); fnav.classList.add('open'); }
fnav.addEventListener('click', function(e){
  if (isCollapsed() && e.target === fnav) { expand(); }
});
```

要点：`isCollapsed()` 要**同时**认 `.folded` 和"窄屏且未 `.open`"两种情况；`expand()` 同时清 `folded`、加 `open`；`collapse()` 反之。

### 根因三：`window.scrollTo` 在 iframe 里可能失效

页面被嵌进预览面板/iframe 时，如果 iframe 自身没有滚动条（高度被撑开），`window.scrollTo` 滚不动。兜底做法：先试 `window.scrollTo`，滚动量没变化就改用 `scrollIntoView`（浏览器会自动滚到正确的滚动祖先，能穿透 iframe 边界）：

```js
var before = window.pageYOffset || document.documentElement.scrollTop || 0;
window.scrollTo({top: Math.max(0, top), behavior:'auto'});
var after = window.pageYOffset || document.documentElement.scrollTop || 0;
if (after === before) {
  try { target.scrollIntoView({behavior:'auto', block:'start'}); } catch(e){}
}
```

### 教训沉淀

- **生成的 HTML 要「点一遍」验收**：结构对了不代表能交互。上 playwright/浏览器实测点击导航项、收起、展开、窄屏折叠四条链路，每条都要真点一次看 scrollY / class 变化，不能只看 DOM 有没有那段 JS。
- **折叠态用几套 class，`isCollapsed()` 就认几套**：桌面 `folded`、窄屏 `:not(.open)`，判断条件里一个都不能漏。
- **iframe 场景的滚动要用 scrollIntoView 兜底**，别假设 `window.scrollTo` 一定有效。

---

## 五、验收清单

导航功能上线前，逐条过：

| 项 | 合格标准 |
|---|---|
| 题型标注 | 每题有 `type`，与真实试卷一致；卡片徽章完整、导航单字 |
| 定位精度 | 点击任意导航项，目标题精确停在 `scroll-padding-top` 值处（±50px） |
| 定位稳定性 | 等 500ms 后取值，不是动画中间态 |
| 滚动高亮 | 手动滚动，导航高亮随位置变化，且高亮项滚入导航可视区 |
| 收起/展开 | 点收起→竖条，点竖条→展开，宽窄屏两个断点都正常 |
| 不遮挡正文 | 各视口宽度下，导航都不压到正文内容上 |
| 窄屏 | 自动折叠，点开能临时展开，点 × 能收起 |
| 交互 JS 存在 | `<script>` 里确有导航点击滚动 + 收起/展开 + 高亮三段，非只有结构样式 |
| 折叠态衔接 | 桌面 `folded` 与窄屏 `not(.open)` 两态在 `isCollapsed()` 里都被认到，窄屏点竖条能展开 |
| iframe 兜底 | 嵌 iframe 预览时 `window.scrollTo` 失效后能落到 `scrollIntoView`，仍可跳转 |
| 无 JS 报错 | console 0 报错 |
