#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_handout.py —— 把七模块讲解稿数据渲染成单文件 HTML。

用法：
    python3 build_handout.py data.json --out 讲评稿.html
    python3 build_handout.py data.json --out x.html --title "自定义标题" --group-key vol
"""
import argparse, json, html, re, sys, os

CSS = r"""
/* ============================================================
   设计令牌（Design Tokens）
   —— 全篇只允许使用这里的变量，禁止写裸值
   四层结构：中性 → 品牌 → 语义 → 状态
   ============================================================ */
:root{
  /* ---------- 层 1：中性色 ---------- */
  --ink-1:#1f2328;      /* 主文字：正文、标题 */
  --ink-2:#4a5361;      /* 次文字：说明、辅助句 */
  --ink-3:#6b7280;      /* 弱文字：图注、标签、占位（AA 最低档） */
  --ink-inverse:#ffffff;/* 反白文字：深底上的字 */

  --line-1:#e4e2dc;     /* 主分隔线：卡片边框、区块边界 */
  --line-2:#ece7dc;     /* 虚线分隔：目录、流程折叠 */
  --line-3:#dbe2ea;     /* 细线：图与文字之间 */

  --bg-page:#fbfaf6;    /* 页面纸色 */
  --bg-card:#ffffff;    /* 卡片底（与 --ink-inverse 同值、不同义：一个填底，一个写字） */
  --bg-sunken:#f7f9fb;  /* 下沉区：查阅型内容、代码块 */
  --bg-quiz:#faf8f2;    /* 原题底 */
  --bg-note:#f7f7f5;    /* 批注条底 */

  --scrim:rgba(251,250,246,.96); /* 吸顶工具条半透底 */
  --shadow-card:0 8px 24px -22px rgba(31,35,40,.5);

  /* ---------- 层 2：品牌 / 结构 ---------- */
  --brand:#0f766e;        /* 主品牌青：头部、页脚、链接、选中态 */
  --brand-strong:#0b4f4a; /* 品牌深：渐变起点 */
  --brand-bright:#12857b; /* 品牌亮：渐变终点 */
  --brand-soft:#e8f6f4;   /* 品牌浅底 */
  --brand-on-soft:rgba(255,255,255,.09); /* 头部装饰圆 */
  --brand-on-chip:rgba(255,255,255,.16); /* 头部标签底 */
  --brand-on-line:rgba(255,255,255,.30); /* 头部标签描边 */

  /* ---------- 层 3：语义色（一个语义 = 一主 + 一浅 + 一线） ---------- */

  /* 语义 A｜方法 / 思路 / 推理（紫）—— 用于模块①，表示"怎么想" */
  --sem-method:#6b46c1;
  --sem-method-soft:#f4f0fd;
  --sem-method-line:#e3dbf7;
  --sem-method-text:#4a3785;
  --sem-method-text-2:#6b5ca5;

  /* 语义 B｜图示 / 中性结构（石板灰蓝）—— 用于模块②，表示"看得见的结构" */
  --sem-figure:#3f4b58;
  --sem-figure-soft:#f8fafb;
  --sem-figure-line:#dfe6ee;
  --sem-figure-border:#e6ebf1;
  --sem-figure-code:#243040;  /* 等宽代码块文字 */
  --sem-figure-code-line:#e2e7ec;

  /* 语义 C｜正确 / 结论 / 标准作答（绿）—— 用于模块④⑥，表示"照这个写" */
  --sem-correct:#0f766e;   /* 与 --brand 同值但不同义：这里是"标准作答/结论"，
                              改主题青时两者可分开调；引用时按语义选，不按数值选 */
  --sem-correct-deep:#1b7f4f;
  --sem-correct-soft:#eaf7ef;
  --sem-correct-line:#cdeada;
  --sem-correct-text:#14532d;

  /* 语义 D｜易错 / 警示（红）—— 只用于模块⑤与错误状态，不得挪作装饰 */
  --sem-warn:#b42318;
  --sem-warn-soft-2:#fffaf9; /* 模块⑤卡底：红只留一线一图标，不用整块红底 */
  --sem-warn-line:#f3ddd8;

  /* 语义 E｜考点 / 关键数值 / 强调（橙）—— 用于考点标签、答案值、卷标 */
  --sem-accent:#a55808;      /* 考点标签字形：AA 4.78 on 浅橙底 */
  --sem-accent-soft:#fdf3e5;
  --sem-accent-line:#f0d9b8;

  /* 语义 F｜基础知识 / 引用（蓝）—— 只用于模块③ */
  --sem-info:#1d5fa8;
  --sem-info-soft:#eaf2fb;
  --sem-info-line:#d8e4f5;
  --sem-info-text:#143f6e;

  /* 原题区（米黄纸） */
  --sem-quiz-line:#ece6d8;
  --sem-quiz-ink:#333a42;
  --sem-quiz-rule:#9c8668;   /* 填空下划线：3.28 on 米底，可辨识而不抢眼 */

  /* ---------- 层 3b：图形专用饱和层 ----------
     图里常要大面积填充，需要用比正文更饱和的一档；
     命名规则固定为 --<语义>-strong，只允许 SVG 使用。 */
  --fig-axis:#c9cfd6;      /* 坐标轴、辅助虚线 */
  --fig-brand:#0f9b8e;     /* 图形主青：几何图形的描边与填充 */
  --ink-3b:#6b7280;        /* 图内弱文字：与 ink-3 同语义，单独列以标注 AA 来源 */
  --fig-bg:#fbfcfd;        /* 图底（比卡片略冷，托住图形） */
  --brand-strong-svg:#0f5f57; /* 品牌青的深值（主图形上的文字） */
  --sem-accent-strong:#b35f09;   /* 橙：次图形描边、强调线（AA 4.61） */
  --sem-info-strong:#2f66c9;     /* 蓝：中间步骤标注 */
  --sem-correct-strong:#287d43;  /* 绿：验证通过标注（AA 4.64 on 浅绿） */
  --sem-warn-strong:#b83029;     /* 红：错误标注、反例（AA 5.26 on 浅红） */
  --sem-method-strong:#7a5cc4;   /* 紫：推理路径 */

  /* 图形层特有语义：图里要指出变化、圈出待求量、标一句审题提醒。
     这三类既不是错误也不是考点，原先挪用红／橙会与模块⑤、考点标签撞义，
     现统一收进蓝系，用三档深浅 + 文字前缀区分，做到一眼可辨。 */
  --fig-hilite:#1565c0;      /* 变化量：拉动、剪掉、挖去、停开、折返、涨跌 */
  --fig-hilite-soft:#e8f0fc; /* 变化量的浅底 */
  --fig-target:#0369a1;      /* 待求量：? 号、r、P、待定候选、要算的未知数 */
  --fig-flag:#1e40af;        /* 审题提醒：先算这一步、陷阱、分水岭、限制词 */
  --fig-answer:#a55808;      /* 图内答案值：最终结果、结论数（保留橙，与考点区分开） */
  --fig-emph:#8a5300;        /* 图内普通强调文字：图形名、时刻名、步骤名（不表示答案） */


  /* ---------- 层 4：交互状态 ---------- */
  --state-hover:#f1f5f9;
  --state-focus:#0f766e; /* 焦点环：跟随品牌，故与 --brand 同值 */
  --state-ok:#1b7f4f;    /* ✓ 已掌握 */
  --state-mid:#a55808;   /* ~ 半懂（白字 AA 5.25） */
  --state-ng:#b42318;    /* ✗ 还不会 */

  /* ---------- 尺度令牌 ---------- */
  --fs-xs:11px; --fs-sm:12.5px; --fs-md:14px; --fs-base:15px;
  --fs-lg:16.5px; --fs-xl:21px; --fs-2xl:28px;

  --lh-tight:1.4; --lh-body:1.75; --lh-loose:1.95;

  --r-sm:8px; --r-md:12px; --r-lg:16px;

  --sp1:8px; --sp2:16px; --sp3:24px; --sp4:32px;

  --measure:900px;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:64px}
body{margin:0;background:var(--bg-page);color:var(--ink-1);
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  font-size:var(--fs-base);line-height:var(--lh-body);
  font-feature-settings:"palt" 1; -webkit-font-smoothing:antialiased}
.wrap{max-width:var(--measure);margin:0 auto;padding:var(--sp4) var(--sp3) 80px}

/* ---------- 跳到正文（键盘可达） ---------- */
.skip-link{position:absolute;left:-9999px;top:0;z-index:999;background:var(--brand);color:var(--ink-inverse);
  padding:10px 18px;border-radius:0 0 var(--r-sm) 0;font-size:var(--fs-md);text-decoration:none}
.skip-link:focus{left:0}

/* ---------- 头部 ---------- */
header.hero{background:linear-gradient(135deg,var(--brand-strong),var(--brand) 60%,var(--brand-bright));
  color:var(--ink-inverse);
  border-radius:var(--r-lg);padding:var(--sp4) var(--sp4) var(--sp3);margin-bottom:var(--sp3);
  position:relative;overflow:hidden}
header.hero::after{content:"";position:absolute;right:-70px;top:-80px;width:240px;height:240px;
  border-radius:50%;background:var(--brand-on-soft)}
header.hero .k{font-size:var(--fs-sm);letter-spacing:.2em;opacity:.88;margin-bottom:var(--sp1)}
header.hero h1{margin:0 0 var(--sp1);font-size:var(--fs-2xl);line-height:var(--lh-tight);font-weight:700;letter-spacing:.01em}
header.hero p{margin:6px 0 0;font-size:var(--fs-md);opacity:.93;max-width:640px}
header.hero .tags{margin-top:var(--sp2);display:flex;flex-wrap:wrap;gap:var(--sp1)}
header.hero .tags span{background:var(--brand-on-chip);border:1px solid var(--brand-on-line);
  padding:3px 12px;border-radius:99px;font-size:var(--fs-sm)}

/* ---------- 工具条：搜索 + 筛选 ---------- */
.toolbar{position:sticky;top:0;z-index:60;background:var(--scrim);
  backdrop-filter:blur(8px);border-bottom:1px solid var(--line-1);
  margin:0 calc(var(--sp3) * -1) var(--sp2);padding:10px var(--sp3);
  display:flex;gap:var(--sp1);align-items:center;flex-wrap:wrap}
.toolbar input[type=search]{flex:1 1 200px;min-width:140px;border:1px solid var(--line-1);
  border-radius:99px;padding:7px 14px;font-size:var(--fs-md);background:var(--bg-card);color:var(--ink-1);
  font-family:inherit}
.toolbar input[type=search]:focus{outline:2px solid var(--state-focus);outline-offset:1px;border-color:transparent}
.toolbar .chip{border:1px solid var(--line-1);background:var(--bg-card);color:var(--ink-2);
  border-radius:99px;padding:5px 12px;font-size:var(--fs-sm);cursor:pointer;font-family:inherit;
  transition:.15s;white-space:nowrap}
.toolbar .chip:hover{background:var(--state-hover);border-color:var(--brand);color:var(--brand)}
.toolbar .chip[aria-pressed=true]{background:var(--brand);color:var(--ink-inverse);border-color:var(--brand)}
.toolbar .cnt{font-size:var(--fs-sm);color:var(--ink-3);margin-left:auto;white-space:nowrap}

/* ---------- 目录（折叠） ---------- */
.toc{margin:0 0 var(--sp2);background:var(--bg-card);border:1px solid var(--line-1);border-radius:var(--r-md);padding:var(--sp2) var(--sp3)}
.toc>summary{cursor:pointer;font-size:var(--fs-md);font-weight:700;color:var(--sem-accent);list-style:none;
  display:flex;align-items:center;gap:var(--sp1);padding:2px 0}
.toc>summary::-webkit-details-marker{display:none}
.toc>summary::before{content:"▸";transition:.2s;display:inline-block}
.toc[open]>summary::before{transform:rotate(90deg)}
.toc .g{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:4px 16px;margin-top:var(--sp2)}
.toc .gh{grid-column:1/-1;font-size:var(--fs-sm);color:var(--ink-3);margin:var(--sp1) 0 2px;font-weight:600}
.toc a{display:block;text-decoration:none;color:var(--ink-2);font-size:var(--fs-sm);padding:3px 0;
  border-bottom:1px dashed var(--line-2)}
.toc a:hover{color:var(--brand);border-color:var(--brand)}
.toc a[aria-current=true]{color:var(--brand);font-weight:600}
.toc a b{color:var(--brand);margin-right:6px}

/* ---------- 卷分隔（吸顶） ---------- */
.grp{margin:var(--sp4) 0 var(--sp1);display:flex;align-items:center;gap:11px;
  position:sticky;top:52px;z-index:50;background:var(--bg-page);padding:var(--sp1) 0}
.grp .n{width:32px;height:32px;border-radius:10px;background:var(--sem-accent);color:var(--ink-inverse);
  display:grid;place-items:center;font-weight:700;font-size:var(--fs-md);flex:0 0 auto}
.grp h2{margin:0;font-size:var(--fs-xl);letter-spacing:.3px;line-height:var(--lh-tight)}
.grp .s{color:var(--ink-3);font-size:var(--fs-sm);margin-left:2px}

/* ---------- 题目卡片 ---------- */
.card{background:var(--bg-card);border:1px solid var(--line-1);border-radius:var(--r-md);
  padding:var(--sp3);margin:var(--sp2) 0;box-shadow:var(--shadow-card);
  content-visibility:auto;contain-intrinsic-size:auto 900px;position:relative}
.card[hidden]{display:none}
.hd{display:flex;align-items:baseline;gap:var(--sp1);flex-wrap:wrap;margin-bottom:var(--sp2);
  padding-right:92px}
.hd .no{font-size:var(--fs-sm);font-weight:700;color:var(--ink-inverse);background:var(--brand);
  padding:2px 10px;border-radius:6px;white-space:nowrap}
.hd h3{margin:0;font-size:var(--fs-lg);font-weight:700;letter-spacing:.2px;flex:1 1 auto;line-height:var(--lh-tight)}
.hd .pt{flex:1 0 100%;font-size:var(--fs-sm);color:var(--sem-accent);background:var(--sem-accent-soft);max-width:max-content;
  border:1px solid var(--sem-accent-line);padding:1px 10px;border-radius:99px;white-space:nowrap;font-weight:600}
/* 题型徽章：与试卷题型一一对应 */
.hd .ty{font-size:var(--fs-xs);font-weight:700;color:var(--sem-info);background:var(--sem-info-soft);
  border:1px solid var(--sem-info-line);padding:1px 8px;border-radius:6px;white-space:nowrap;
  letter-spacing:.02em;order:-1}

/* ---------- 侧边悬浮导航 ---------- */
.fnav{position:fixed;right:14px;top:50%;transform:translateY(-50%);width:112px;
  max-height:78vh;overflow:hidden;background:var(--bg-card);border:1px solid var(--line-1);
  border-radius:var(--r-md);box-shadow:var(--shadow-card);padding:8px 6px;z-index:80;
  display:flex;flex-direction:column;transition:width .22s ease}
.fnav-h{display:flex;align-items:center;justify-content:space-between;
  font-size:var(--fs-xs);font-weight:700;color:var(--ink-3);padding:2px 8px 6px;letter-spacing:.04em;
  border-bottom:1px solid var(--line-2);margin-bottom:4px}
.fnav-fold{font-size:11px;color:var(--ink-3);background:none;border:1px solid var(--line-2);
  border-radius:4px;padding:1px 6px;cursor:pointer;line-height:1.4}
.fnav-fold:hover{color:var(--brand);border-color:var(--brand)}
.fnav-bd{overflow-y:auto;scrollbar-width:thin;flex:1 1 auto}
.fnav-g{margin:6px 0}
.fnav-vol{display:block;font-size:11px;font-weight:700;color:var(--sem-accent);
  padding:2px 8px;margin:2px 0;letter-spacing:.02em}
.fnav a{display:flex;align-items:center;gap:6px;text-decoration:none;padding:3px 8px;
  border-radius:6px;font-size:var(--fs-xs);color:var(--ink-2);line-height:1.4}
.fnav a:hover{background:var(--state-hover);color:var(--brand)}
.fnav a.cur{background:var(--sem-accent-soft);color:var(--sem-accent);font-weight:600}
.fnav-t{flex:0 0 auto;font-size:10px;color:var(--sem-info);background:var(--sem-info-soft);
  border:1px solid var(--sem-info-line);padding:0 3px;border-radius:4px;white-space:nowrap;
  min-width:14px;text-align:center;line-height:1.3}
.fnav-no{flex:1 1 auto;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

/* 导航右上角 × 按钮 */
.fnav-x{position:absolute;top:6px;right:6px;width:20px;height:20px;border-radius:5px;
  border:1px solid var(--line-2);background:var(--bg-card);color:var(--ink-3);
  font-size:13px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center;
  z-index:2}
.fnav-h{padding-right:24px}  /* 给 × 让位 */
.fnav-x:hover{color:var(--sem-warn);border-color:var(--sem-warn)}

/* 收起态：主体隐藏，留一个『题目导航』竖向文字条 */
.fnav.folded{width:30px;padding:8px 3px;border-radius:8px}
.fnav.folded .fnav-h,
.fnav.folded .fnav-bd,
.fnav.folded .fnav-x{display:none}
.fnav.folded::after{content:"题\A 目\A 导\A 航";display:block;text-align:center;
  color:var(--sem-accent);font-size:12px;font-weight:700;cursor:pointer;
  line-height:1.5;white-space:pre;letter-spacing:.05em}
.fnav.folded:hover{box-shadow:0 0 0 2px var(--sem-accent-soft)}

@media (max-width:1260px){
  .fnav{width:100px;right:6px}
  .fnav a{padding:2px 6px}
}
@media (max-width:1180px){
  /* 窄屏默认折叠成竖向『题目导航』文字条，点击展开 */
  .fnav:not(.open){width:30px;padding:8px 3px;border-radius:8px}
  .fnav:not(.open) .fnav-h,
  .fnav:not(.open) .fnav-bd,
  .fnav:not(.open) .fnav-x{display:none}
  .fnav:not(.open)::after{content:"题\A 目\A 导\A 航";display:block;text-align:center;
    color:var(--sem-accent);font-size:12px;font-weight:700;cursor:pointer;
    line-height:1.5;white-space:pre;letter-spacing:.05em}
  .fnav.open{width:120px;max-width:62vw;padding:8px 6px;border-radius:var(--r-md)}
  .fnav.open::after{display:none}
  .fnav.open .fnav-x{display:flex}
}

/* 做题状态开关 */
.marks{position:absolute;top:22px;right:var(--sp3);display:flex;gap:4px;z-index:2}
.marks button{width:24px;height:24px;border-radius:50%;border:1.5px solid var(--line-1);
  background:var(--bg-card);cursor:pointer;font-size:11px;line-height:1;color:var(--ink-3);
  display:grid;place-items:center;padding:0;font-family:inherit;transition:.15s}
.marks button:hover{border-color:var(--brand);background:var(--state-hover)}
.marks button[data-m=ok][aria-pressed=true]{background:var(--state-ok);border-color:var(--state-ok);color:var(--ink-inverse)}
.marks button.ng[aria-pressed=true]{background:var(--state-ng);border-color:var(--state-ng);color:var(--ink-inverse)}
.marks button.mid[aria-pressed=true]{background:var(--state-mid);border-color:var(--state-mid);color:var(--ink-inverse)}

/* 回到目录 */
.totop{position:absolute;bottom:var(--sp2);right:var(--sp3);font-size:var(--fs-xs);
  color:var(--ink-3);text-decoration:none;border:1px solid var(--line-1);border-radius:99px;
  padding:2px 10px;background:var(--bg-card);opacity:0;transition:.2s}
.card:hover .totop,.totop:focus{opacity:1}
.totop:hover{color:var(--brand);border-color:var(--brand)}

/* ---------- 原题 ---------- */
.quiz{background:var(--bg-quiz);border:1px solid var(--sem-quiz-line);border-radius:var(--r-sm);padding:12px var(--sp2);
  margin:0 0 var(--sp2);font-size:var(--fs-md);color:var(--sem-quiz-ink);line-height:var(--lh-loose)}
.quiz .lb{display:inline-block;font-size:var(--fs-xs);letter-spacing:.2em;color:var(--sem-accent);
  font-weight:700;margin-bottom:5px}
.quiz .opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:1px 14px;margin-top:4px}
.quiz .k{display:inline-block;min-width:52px;border-bottom:1.3px solid var(--sem-quiz-rule);text-align:center;
  color:var(--sem-accent);font-weight:600}
.note{font-size:var(--fs-sm);color:var(--ink-3);background:var(--bg-note);border-left:3px solid var(--sem-quiz-rule);
  padding:7px 12px;border-radius:0 var(--r-sm) var(--r-sm) 0;margin:-6px 0 var(--sp2)}

/* ============================================================
   七模块：权重差异化（主体重、查阅轻、金句突出）
   色义映射：①method ②figure ③info ④correct ⑤warn ⑥correct-deep
   ============================================================ */
.blk{border-radius:var(--r-sm);padding:11px var(--sp2) 12px;margin:var(--sp1) 0;border:1px solid transparent}
.blk>h4{margin:0 0 7px;font-size:var(--fs-sm);letter-spacing:.08em;display:flex;align-items:center;gap:6px;line-height:var(--lh-tight)}
.blk>h4 i{width:19px;height:19px;border-radius:50%;color:var(--ink-inverse);font-size:var(--fs-xs);font-style:normal;
  display:grid;place-items:center;flex:0 0 auto;font-weight:700}
.blk p{margin:5px 0}
.blk ul{margin:4px 0 2px;padding-left:20px}
.blk li{margin:4px 0}

/* ① 解题思路 —— 主体，白底 + 左色条 */
.b1{background:var(--bg-card);border-color:var(--sem-method-line);border-left:4px solid var(--sem-method)}
.b1 h4{color:var(--sem-method)} .b1 h4 i{background:var(--sem-method)}
.b1 .ask{font-weight:600;color:var(--sem-method-text)}
.b1 .st{display:flex;gap:var(--sp1);margin:6px 0;font-size:var(--fs-md)}
.b1 .st .sn{flex:0 0 auto;width:18px;height:18px;border-radius:50%;background:var(--bg-card);border:1.4px solid var(--sem-method);
  color:var(--sem-method);font-size:var(--fs-xs);display:grid;place-items:center;margin-top:5px;font-weight:700}
.b1 .st .sc{flex:1}
.b1 .why{color:var(--sem-method-text-2);font-size:var(--fs-sm)}
.b1 .chk{color:var(--sem-correct-deep);font-size:var(--fs-sm)}

/* ③ 第一性原理思考 —— 思路里的"推导台"，与前后步骤可区分 */
.b1 .fp{margin:10px 0;background:var(--sem-method-soft);border:1px solid var(--sem-method-line);
  border-left:3px solid var(--sem-method);border-radius:0 var(--r-sm) var(--r-sm) 0}
.b1 .fp>summary{cursor:pointer;list-style:none;display:flex;flex-wrap:wrap;align-items:center;
  gap:8px;padding:9px 14px 9px 12px}
.b1 .fp>summary::-webkit-details-marker{display:none}
.b1 .fp>summary .fp-no{width:20px;height:20px;border-radius:50%;background:var(--sem-method);
  color:var(--bg-card);font-size:var(--fs-xs);font-weight:700;display:flex;
  align-items:center;justify-content:center;flex:0 0 auto}
.b1 .fp>summary .fp-tt{font-weight:700;color:var(--sem-method-text);font-size:var(--fs-md)}
.b1 .fp>summary .fp-sum{font-size:var(--fs-sm);color:var(--sem-method-text-2);flex:1 1 auto;
  min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.b1 .fp>summary .fp-open{font-size:var(--fs-xs);color:var(--sem-method);flex:0 0 auto}
.b1 .fp>summary .fp-open::after{content:" ▾";transition:.2s;display:inline-block}
.b1 .fp[open]>summary .fp-open::after{transform:rotate(180deg)}
.b1 .fp>summary:hover .fp-tt{color:var(--sem-method)}
.b1 .fp-bd{padding:0 14px 11px 12px}
.b1 .fp-tip{font-weight:400;font-size:var(--fs-xs);color:var(--sem-method-text-2);
  padding-bottom:6px;margin-bottom:4px;border-bottom:1px dashed var(--sem-method-line)}
.b1 .fp-r{display:flex;gap:9px;font-size:var(--fs-md);line-height:1.7;margin:3px 0}
.b1 .fp-r b{flex:0 0 68px;font-weight:600;color:var(--sem-method);
  background:var(--bg-card);border:1px solid var(--sem-method-line);border-radius:12px;
  text-align:center;font-size:var(--fs-xs);height:20px;line-height:18px;margin-top:4px}
.b1 .fp-r span{flex:1}
.b1 .fp-derive{margin-top:7px;border-top:1px dashed var(--sem-method-line);padding-top:7px}
.b1 .fp-derive b{color:var(--bg-card);background:var(--sem-method);border-color:var(--sem-method)}
.b1 .fp-derive span{font-weight:600;color:var(--sem-method-text)}


/* ② 思路图示 —— 主体 */
.b2{background:var(--bg-card);border-color:var(--sem-figure-line);border-left:4px solid var(--sem-figure)}
.b2 h4{color:var(--sem-figure)} .b2 h4 i{background:var(--sem-figure)}
.b2 pre{margin:0;font-family:"SF Mono",Menlo,Consolas,monospace;font-size:var(--fs-sm);
  line-height:1.7;white-space:pre;overflow-x:auto;color:var(--sem-figure-code);background:var(--sem-figure-soft);
  border:1px solid var(--sem-figure-code-line);border-radius:var(--r-sm);padding:10px 12px;
  font-variant-numeric:tabular-nums}
.b2 .cap{font-size:var(--fs-xs);color:var(--ink-3);margin-top:5px}
.b2 figure.fig{margin:2px 0 4px;text-align:center;background:var(--bg-card);border:1px solid var(--sem-figure-border);
  border-radius:var(--r-sm);padding:12px 10px 8px}
.b2 figure.fig svg{display:block;margin:0 auto;width:100%;max-width:620px;height:auto}
.b2 figure.fig figcaption{font-size:var(--fs-xs);color:var(--ink-3);margin-top:var(--sp1);
  line-height:1.65;text-align:center}
.b2 .flowwrap{margin-top:9px}
.b2 .flowwrap>summary{cursor:pointer;font-size:var(--fs-sm);color:var(--ink-2);list-style:none;
  display:flex;align-items:center;gap:6px;padding:4px 0;border-top:1px dashed var(--line-3);margin-top:6px}
.b2 .flowwrap>summary::-webkit-details-marker{display:none}
.b2 .flowwrap>summary::before{content:"▸";transition:.2s;display:inline-block;color:var(--ink-3)}
.b2 .flowwrap[open]>summary::before{transform:rotate(90deg)}
.b2 .flowwrap>summary:hover{color:var(--brand)}

/* ③ 基础知识 —— 查阅型，更淡更小 */
.b3{background:var(--bg-sunken);border-color:var(--sem-info-line)}
.b3 h4{color:var(--ink-2)} .b3 h4 i{background:var(--sem-info)}
.b3 li{font-size:var(--fs-md);color:var(--ink-2)}
.b3 li strong{color:var(--sem-info-text)}

/* ④ 标准作答 —— 主体 */
.b4{background:var(--bg-card);border-color:var(--line-1);border-left:4px solid var(--sem-correct)}
.b4 h4{color:var(--sem-correct)} .b4 h4 i{background:var(--sem-correct)}
.b4 .ln{font-size:var(--fs-md);line-height:var(--lh-loose);color:var(--ink-1);padding-left:1.4em;
  text-indent:-1.4em;margin:2px 0;font-variant-numeric:tabular-nums}
.b4 .ans{color:var(--sem-accent);font-weight:700}

/* ⑤ 易错点 —— 左侧竖线，不用整块红底 */
.b5{background:var(--sem-warn-soft-2);border-color:var(--sem-warn-line);border-left:4px solid var(--sem-warn)}
.b5 h4{color:var(--sem-warn)} .b5 h4 i{background:var(--sem-warn)}
.b5 li{font-size:var(--fs-md)}
.b5 .w{color:var(--sem-warn);font-weight:600}
.b5 .d{color:var(--ink-2)}
.b5 .a{color:var(--sem-correct-deep);font-weight:600}

/* ⑥ 一句话记住 —— 金句卡，居中大字 */
.b6{background:var(--sem-correct-soft);border-color:var(--sem-correct-line);text-align:center;padding:var(--sp2)}
.b6 h4{color:var(--sem-correct-deep);justify-content:center} .b6 h4 i{background:var(--sem-correct-deep)}
.b6 p{margin:4px 0;font-weight:700;font-size:var(--fs-lg);color:var(--sem-correct-text);line-height:1.5}
.b6 p::before{content:"“";color:var(--sem-correct-deep);opacity:.5;font-size:1.4em;vertical-align:-.15em}
.b6 p::after{content:"”";color:var(--sem-correct-deep);opacity:.5;font-size:1.4em;vertical-align:-.15em}

/* ⑦ 自检 —— 让"读过"变成"做过" */
.b7{background:var(--bg-sunken);border-color:var(--line-3);border-left:4px solid var(--sem-info)}
.b7 h4{color:var(--sem-info)} .b7 h4 i{background:var(--sem-info)}
.b7 .probe{list-style:none;padding-left:0;margin:2px 0}
.b7 .probe li{margin:5px 0}
.b7 .probe label{display:flex;gap:9px;align-items:flex-start;cursor:pointer;font-size:var(--fs-md);
  color:var(--ink-2);line-height:1.65}
.b7 .probe input{margin:4px 0 0;flex:0 0 auto;width:15px;height:15px;accent-color:var(--sem-info);cursor:pointer}
.b7 .probe input:checked + span{color:var(--ink-3);text-decoration:line-through;text-decoration-thickness:1px}
.b7 .probe-done{margin-top:8px;font-size:var(--fs-sm);font-weight:600;color:var(--sem-correct-deep);
  background:var(--sem-correct-soft);border:1px solid var(--sem-correct-line);border-radius:var(--r-sm);
  padding:5px 12px;display:inline-block}
.b7 .probe-done[hidden]{display:none}

/* ---------- 页脚 ---------- */
footer.end{margin-top:var(--sp4);padding:var(--sp3);border-radius:var(--r-md);
  background:linear-gradient(135deg,var(--brand-strong),var(--brand));color:var(--ink-inverse)}
footer.end h3{margin:0 0 var(--sp1);font-size:var(--fs-lg);line-height:var(--lh-tight)}
footer.end ol{margin:0;padding-left:22px}
footer.end li{margin:4px 0;font-size:var(--fs-md)}
footer.end .sign{margin-top:var(--sp2);font-size:var(--fs-sm);opacity:.82;text-align:right}

/* ============================================================
   响应式：三档断点（手机 / 平板 / 桌面）
   ============================================================ */
@media (max-width:1024px){
  .wrap{padding:var(--sp3) var(--sp2) 64px}
  .b2 figure.fig svg{max-width:460px}
  .toc .g{grid-template-columns:repeat(auto-fill,minmax(180px,1fr))}
}
@media (max-width:640px){
  :root{--fs-2xl:22px; --fs-xl:18px; --fs-lg:16px; --fs-base:15px}
  .wrap{padding:var(--sp2) 13px 56px}
  header.hero{padding:var(--sp3) var(--sp2);border-radius:var(--r-md)}
  header.hero .tags{gap:6px}
  .toolbar{margin:0 -13px var(--sp1);padding:8px 13px}
  .toolbar .cnt{display:none}
  .card{padding:var(--sp2) 15px}
  .hd{padding-right:96px;row-gap:6px}
  .hd h3{flex:1 1 100%;order:2;font-size:var(--fs-base);padding-right:0}
  .hd .no{order:1}
  .hd .pt{order:3;flex:1 0 auto;max-width:none}
  .marks{order:4;margin-left:auto;position:absolute;top:var(--sp2);right:15px}
  .toc .g{grid-template-columns:1fr}
  .grp{top:48px}
  .b2 figure.fig{padding:8px 4px;overflow-x:auto}
  .b2 figure.fig svg{max-width:none;width:560px}
  .b1 .st{font-size:var(--fs-sm)}
  .b1 .fp>summary{padding:8px 11px 8px 10px;gap:6px}
  .b1 .fp>summary .fp-sum{font-size:var(--fs-xs)}
  .b1 .fp-bd{padding:0 11px 9px 10px}
  .b1 .fp-r{flex-direction:column;gap:2px;margin:7px 0}
  .b1 .fp-r b{flex:0 0 auto;width:max-content;margin-top:0}
}

/* ============================================================
   打印：分卷分页 + 精简 + 省墨
   ============================================================ */
@media print{
  @page{margin:14mm 12mm}
  body{background:var(--bg-card);font-size:10.5pt;line-height:1.6}
  .wrap{max-width:none;padding:0}
  header.hero{background:var(--brand) !important;border-radius:0;margin-bottom:16pt;
    -webkit-print-color-adjust:exact;print-color-adjust:exact}
  .skip-link,.toolbar,.marks,.totop,.toc{display:none !important}
  .grp{position:static;break-before:page;break-after:avoid;background:var(--bg-card);padding-top:0}
  .grp:first-of-type{break-before:auto}
  .card{break-inside:avoid;box-shadow:none;border:1px solid var(--sem-quiz-rule);content-visibility:visible}
  .card[hidden]{display:block}
  .b6{background:var(--sem-correct-soft) !important}
  .b1,.b2,.b3,.b4,.b5,.b7{background:var(--bg-card) !important}
  .b1,.b2,.b4,.b5{border-left-width:3px}
  footer.end{background:var(--brand) !important}
}
/* 减少动效偏好 */
@media (prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *{transition:none !important}
}
"""

def inline(t):
    """把 **粗体** 转成 <strong>，保留其余 HTML。"""
    if t is None:
        return ""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

def render_quiz(item):
    q = item.get("quiz", "").strip()
    out = ['<div class="quiz"><span class="lb">原 题</span><br>', q.replace("\n", "<br>")]
    opts = item.get("options") or []
    if opts:
        out.append('<div class="opts">' + "".join(f"<div>{inline(o)}</div>" for o in opts) + "</div>")
    out.append("</div>")
    note = (item.get("note") or "").strip()
    if note:
        out.append(f'<div class="note">{inline(note)}</div>')
    return "\n".join(out)

def fp_text(t):
    """第一性原理四问：允许换行，转成 <br>；空行转成段落间距。"""
    if t is None:
        return ""
    t = inline(t)
    # 连续两个换行 -> 空行（视觉分段）
    t = re.sub(r"\n{2,}", '<span class="fp-gap"></span>', t)
    # 单个换行 -> 换行符
    t = t.replace("\n", "<br>")
    return t

def render_think(t):
    h = ['<div class="blk b1"><h4><i>1</i>解题思路</h4>']
    h.append(f'<p class="ask">① 审题　{t.get("ask","")}</p>')
    h.append(f'<p class="ask">② 提取条件　{t.get("cond","")}</p>')
    # ③ 第一性原理思考：先拆基本事实、核心目标、关键约束，再据此推出方法
    fp = t.get("first")
    if fp:
        # 摘要：取 goal 的第一句（到第一个句号），最短最有信息量
        summary_line = ""
        if fp.get("goal"):
            g = re.sub(r"<[^>]+>", "", fp.get("goal", ""))
            g = g.split("\n")[0]          # 只取第一行
            g = g.split("。")[0]           # 只取第一句
            summary_line = g.strip()
        elif fp.get("derive"):
            dd = re.sub(r"<[^>]+>", "", fp.get("derive", ""))
            summary_line = dd.split("\n")[0].split("。")[0].strip()[:30]
        if not summary_line:
            summary_line = "点击展开，看怎么从根上想"
        h.append('<details class="fp">')
        h.append(f'<summary><span class="fp-no">③</span>'
                 f'<span class="fp-tt">第一性原理思考</span>'
                 f'<span class="fp-sum">{html.escape(summary_line)}</span>'
                 f'<span class="fp-open">展开</span></summary>')
        h.append('<div class="fp-bd">')
        h.append('<div class="fp-tip">先不问"用什么公式"，只问"这件事的底层事实是什么"</div>')
        if fp.get("fact"):
            h.append(f'<div class="fp-r"><b>基本事实</b><span>{fp_text(fp["fact"])}</span></div>')
        if fp.get("goal"):
            h.append(f'<div class="fp-r"><b>核心目标</b><span>{fp_text(fp["goal"])}</span></div>')
        if fp.get("limit"):
            h.append(f'<div class="fp-r"><b>关键约束</b><span>{fp_text(fp["limit"])}</span></div>')
        if fp.get("derive"):
            h.append(f'<div class="fp-r fp-derive"><b>由此推出</b><span>{fp_text(fp["derive"])}</span></div>')
        h.append("</div></details>")
    h.append(f'<p class="ask">{"④" if fp else "③"} 确定方法　{t.get("method","")}</p>')
    h.append(f'<p class="ask" style="margin-top:9px">{"⑤" if fp else "④"} 分步求解</p>')
    for i, st in enumerate(t.get("steps", []), 1):
        # steps 允许 "做什么。为什么：…。检查：…" 形式，拆开着色
        s = inline(st)
        s = re.sub(r"为什么：(.+?)(?=。检查：|$)", r'<span class="why">为什么：\1</span>', s)
        s = re.sub(r"检查：(.+)$", r'<span class="chk">检查：\1</span>', s)
        h.append(f'<div class="st"><span class="sn">{i}</span><span class="sc">{s}</span></div>')
    h.append(f'<p class="ask" style="margin-top:9px">{"⑥" if fp else "⑤"} 检查答案　{inline(t.get("verify",""))}</p>')
    h.append("</div>")
    return "\n".join(h)

def minify_svg(svg):
    """压缩内联 SVG 的多余空白与注释，体积通常可减 20-35%。"""
    if not svg:
        return svg
    s = re.sub(r"<!--.*?-->", "", svg, flags=re.S)          # 去注释
    s = re.sub(r">\s+<", "><", s)                           # 标签间空白
    s = re.sub(r"\s{2,}", " ", s)                            # 连续空白
    s = re.sub(r'\s*/>', '/>', s)                            # 自闭合标签
    return s.strip()


def render_rest(item, fig=None):
    out = []
    # 2 图示：优先用 SVG 手绘图，文字流程作为补充
    chart = (item.get("chart") or "").strip()
    cap = item.get("chart_note") or item.get("chart_cap") or ""
    if fig and fig.get("svg"):
        fcap = fig.get("cap") or cap
        out.append('<div class="blk b2"><h4><i>2</i>思路图示</h4>'
                   f'<figure class="fig">{minify_svg(fig["svg"])}'
                   + (f'<figcaption>{inline(fcap)}</figcaption>' if fcap else "")
                   + "</figure>")
        if chart:
            out.append('<details class="flowwrap"><summary>展开文字版步骤</summary>'
                       f'<pre>{html.escape(chart)}</pre></details>')
        out.append("</div>")
    elif chart:
        out.append('<div class="blk b2"><h4><i>2</i>思路图示</h4>'
                   f'<pre>{html.escape(chart)}</pre>'
                   + (f'<div class="cap">{inline(cap)}</div>' if cap else "")
                   + "</div>")
    # 3 基础
    basic = item.get("basic") or []
    if basic:
        out.append('<div class="blk b3"><h4><i>3</i>涉及的基础知识</h4><ul>'
                   + "".join(f"<li>{inline(b)}</li>" for b in basic) + "</ul></div>")
    # 4 标准作答
    solve = item.get("solve") or []
    if solve:
        body = "".join(f'<div class="ln">{inline(s)}</div>' for s in solve)
        body = body.replace("答：", '<span class="ans">答：</span>')
        out.append(f'<div class="blk b4"><h4><i>4</i>标准作答</h4>{body}</div>')
    # 5 易错点
    wrong = item.get("wrong") or []
    if wrong:
        lis = []
        for w in wrong:
            s = inline(w)
            s = re.sub(r"→\s*为什么[：:]?(.+?)(?=→|$)", r'→ <span class="d">为什么：\1</span>', s)
            s = re.sub(r"→\s*怎么躲[：:]?(.+)$", r'→ <span class="a">怎么躲：\1</span>', s)
            lis.append(f"<li>{s}</li>")
        out.append('<div class="blk b5"><h4><i>5</i>易错点</h4><ul>' + "".join(lis) + "</ul></div>")
    # 6 一句话
    key = (item.get("key") or "").strip()
    if key:
        out.append(f'<div class="blk b6"><h4><i>6</i>一句话记住</h4><p>{inline(key)}</p></div>')
    # 7 自检：遮住标答自己写一遍，再对答案。这是"教得会"的唯一证据。
    probe = item.get("selfcheck") or {}
    qs = probe.get("ask") if isinstance(probe, dict) else None
    if not qs:
        # 没显式配，就用三问法自动生成
        meth = (item.get("think") or {}).get("method", "")
        m = re.search(r"【(.+?)】", meth)
        name = m.group(1) if m else "这个方法"
        qs = [
            "遮住上面的标准作答，自己从头写一遍，再展开对照。",
            f"这题第一步看什么？能说出「{name}」才算过关。",
            "把题里的数字换一个，你还会用同一条路吗？",
            "这题最容易错在哪？说不出具体的错法，就回去看模块 5。",
        ]
    items_html = "".join(
        f'<li><label><input type="checkbox" data-probe="{idx}"><span>{inline(q)}</span></label></li>'
        for idx, q in enumerate(qs)
    )
    out.append(
        '<div class="blk b7"><h4><i>7</i>自检：真的会了吗</h4>'
        f'<ul class="probe">{items_html}</ul>'
        '<div class="probe-done" hidden>四条全过，这道题可以划掉了。</div>'
        "</div>"
    )
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="数学讲评稿")
    ap.add_argument("--kicker", default="MATH-LEARN · 七模块讲评")
    ap.add_argument("--sub", default="每题固定七模块：解题思路 → 思路图示 → 基础知识 → 标准作答 → 易错点 → 一句话记住 → 自检。目标：看懂、照做、能迁移。")
    ap.add_argument("--figures", default="", help="SVG 图库 JSON（extract_figures.py 的产物），提供后图示优先显示手绘图")
    ap.add_argument("--levels", default="", help="分层 JSON（{group|no: basic/mid/high}），提供后可按 --level 裁剪")
    ap.add_argument("--level", default="all", choices=["all", "basic", "mid", "high"],
                    help="输出哪一层：basic=保分（只留骨架+照抄标答），mid=提分（七模块完整），high=冲高，all=全量不裁剪")
    a = ap.parse_args()
    LEVEL_LABEL = {"all": "七模块固定", "basic": "保分层", "mid": "提分层", "high": "冲高全量"}[a.level]

    with open(a.data, encoding="utf-8") as f:
        items = json.load(f)

    FIGS = {}
    if a.figures and os.path.exists(a.figures):
        FIGS = json.load(open(a.figures, encoding="utf-8"))

    LEVELS = {}
    if a.levels and os.path.exists(a.levels):
        LEVELS = json.load(open(a.levels, encoding="utf-8"))

    def slim(it, level):
        """按层裁剪：basic 只留能照抄的东西，high 全给。"""
        if level in ("all", "mid", "", None) or not LEVELS:
            return it
        nv = dict(it)
        t = dict(it.get("think") or {})
        if level == "basic":
            # 保分：思路只留 审题/条件/第一性原理/方法，易错只留最致命 1 条，不给变式
            nv["wrong"] = (it.get("wrong") or [])[:1]
            nv["basic"] = (it.get("basic") or [])[:3]
            t["steps"] = (t.get("steps") or [])[:2]
            nv["think"] = t
        elif level == "high":
            # 冲高：全量保留
            pass
        return nv

    def fig_for(it):
        """按 '卷N-第M题' 找对应 SVG。"""
        m = re.search(r"第\s*(\d)\s*套", it.get("group") or "")
        if not m:
            return None
        key = f"卷{m.group(1)}-{it.get('no','').replace(' ','')}"
        return FIGS.get(key)

    # 分层过滤
    if a.level != "all" and LEVELS:
        want = {"basic": {"basic"}, "mid": {"basic", "mid"}, "high": {"basic", "mid", "high"}}[a.level]
        items = [it for it in items
                 if LEVELS.get(f"{it.get('group')}|{it.get('no')}", "mid") in want]
        items = [slim(it, a.level) for it in items]

    # 分组：若 item 有 group 字段则按 group 分段
    groups = []
    for it in items:
        g = it.get("group") or ""
        if groups and groups[-1][0] == g:
            groups[-1][1].append(it)
        else:
            groups.append((g, [it]))

    h = [f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         f"<title>{html.escape(a.title)}</title>",
         '<meta name="description" content="七模块数学讲评稿：解题思路、思路图示、基础知识、标准作答、易错点、一句话记住、自检">',
         f"<style>{CSS}</style></head><body>",
         '<a class="skip-link" href="#q1" id="skip">跳到第一题</a>',
         '<div class="wrap">',
         '<header class="hero">', f'<div class="k">{html.escape(a.kicker)}</div>',
         f"<h1>{html.escape(a.title)}</h1>", f"<p>{html.escape(a.sub)}</p>",
         f'<div class="tags"><span>共 {len(items)} 题</span><span>七模块固定</span>'
         '<span>考点入标题</span><span>可直接照抄</span></div></header>']

    # 工具条：搜索 + 状态筛选 + 计数
    h.append('<div class="toolbar" role="search">'
             '<input type="search" id="q" placeholder="搜题号、标题或考点，例如：相遇 / 面积 / 第 14 题" '
             'aria-label="搜索题目">'
             '<button type="button" class="chip" data-f="all" aria-pressed="true">全部</button>'
             '<button type="button" class="chip" data-f="ng" aria-pressed="false">还不会</button>'
             '<button type="button" class="chip" data-f="mid" aria-pressed="false">半懂</button>'
             '<button type="button" class="chip" data-f="ok" aria-pressed="false">已掌握</button>'
             f'<span class="cnt" id="cnt" aria-live="polite">显示 {len(items)} / {len(items)} 题</span>'
             '</div>')

    # 侧边悬浮导航：按试卷分组，列出题型+题号
    if len(items) > 8:
        h.append('<nav class="fnav" id="fnav" aria-label="题目悬浮导航">')
        h.append('<button type="button" class="fnav-x" id="fnavx" title="收起导航" aria-label="收起题目导航" aria-expanded="true">×</button>')
        h.append('<div class="fnav-h"><span>题目导航</span>'
                 '<button type="button" class="fnav-fold" id="fnavfold" title="收起导航">收起</button></div>')
        h.append('<div class="fnav-bd" id="fnavbd">')
        # 题型单字映射（导航精简用）
        _ty1 = {"选择题":"选","填空题":"填","计算题":"算","应用题":"应",
                "解答题·几何":"几","解方程":"方"}
        for g, gis in groups:
            h.append(f'<div class="fnav-g"><span class="fnav-vol">{html.escape(g.replace("试卷","")) if g else "题目"}</span>')
            for it in gis:
                idxn = items.index(it) + 1
                _ty = it.get("type", "")
                _tyc = _ty1.get(_ty, _ty[:1])  # 单字，取不到就取首字
                # 题号只留数字：第 1 题 -> 1；第 17 题 ① -> 17①；第 18 题 (1) -> 18(1)
                _no = it["no"]
                _no_short = _no.replace("第","").replace("题","").replace(" ","").strip()
                h.append(f'<a href="#q{idxn}" data-id="q{idxn}"><span class="fnav-t">{html.escape(_tyc)}</span>'
                         f'<span class="fnav-no">{html.escape(_no_short)}</span></a>')
            h.append('</div>')
        h.append('</div></nav>')

    # 目录：折叠面板，4 个卷各一组
    if len(items) > 8:
        h.append('<details class="toc" id="toc"><summary>题目目录（点击展开／收起）</summary><div class="g">')
        for g, gis in groups:
            if g:
                h.append(f'<div class="gh">{html.escape(g)}</div>')
            for it in gis:
                h.append(f'<a href="#q{items.index(it)+1}"><b>{html.escape(it["no"])}</b>'
                         f'{html.escape(it.get("point",""))}</a>')
        h.append("</div></details>")

    idx = 0
    for g, gis in groups:
        if g:
            h.append(f'<div class="grp" data-vol="{html.escape(g)}"><div class="n">{html.escape(g[:2])}</div>'
                     f'<h2>{html.escape(g)}</h2></div>')
        for it in gis:
            idx += 1
            h.append(f'<article class="card" id="q{idx}" data-point="{html.escape(it.get("point",""))}" data-vol="{html.escape(g)}">')
            h.append('<div class="marks" role="group" aria-label="标记这道题的状态">'
                     '<button type="button" data-m="ok" aria-pressed="false" title="已掌握">✓</button>'
                     '<button type="button" data-m="mid" aria-pressed="false" title="半懂">~</button>'
                     '<button type="button" data-m="ng" aria-pressed="false" class="ng" title="还不会">✗</button>'
                     '</div>')
            _ty = it.get("type", "")
            _ty_badge = f'<span class="ty">{html.escape(_ty)}</span>' if _ty else ''
            h.append(f'<div class="hd">{_ty_badge}<span class="no">{html.escape(it["no"])}</span>'
                     f'<h3>{html.escape(it.get("title",""))}</h3>'
                     f'<span class="pt">考点：{html.escape(it.get("point",""))}</span></div>')
            h.append(render_quiz(it))
            h.append(render_think(it.get("think", {})))
            h.append(render_rest(it, fig_for(it)))
            h.append('<a class="totop" href="#toc">↑ 回到目录</a>')
            h.append("</article>")

    h.append('<footer class="end"><h3>七模块怎么用</h3><ol>'
             '<li><b>先做题、后看讲解。</b>把"标准作答"遮住，自己写一遍，再对照。</li>'
             '<li><b>先找"③ 确定方法"。</b>那一行是这道题的开关：看到什么特征、该用哪个工具。</li>'
             '<li><b>"一句话记住"要背。</b>背下来，下次换数字也能用。</li>'
             '<li><b>易错点当诊断用。</b>自己错过哪条就在旁边打勾，考前只看勾。</li>'
             '</ol><div class="sign">math-learn · 七模块讲解稿</div></footer></div></body></html>')

    h.append('\n<script>\n(function(){\n  var cards = [].slice.call(document.querySelectorAll(\'.card\'));\n  var q = document.getElementById(\'q\');\n  var cnt = document.getElementById(\'cnt\');\n  var chips = [].slice.call(document.querySelectorAll(\'.chip\'));\n  var KEY = \'mathlearn:marks\';\n  var marks = {};\n  try { marks = JSON.parse(localStorage.getItem(KEY) || \'{}\'); } catch(e) { marks = {}; }\n\n  function save(){ try{ localStorage.setItem(KEY, JSON.stringify(marks)); }catch(e){} }\n\n  // 恢复状态\n  cards.forEach(function(c){\n    var id = c.id;\n    if(!marks[id]) return;\n    var btn = c.querySelector(\'.marks button[data-m="\'+marks[id]+\'"]\');\n    if(btn) btn.setAttribute(\'aria-pressed\',\'true\');\n  });\n\n  // 点击标记（互斥）\n  document.querySelectorAll(\'.marks button\').forEach(function(btn){\n    btn.addEventListener(\'click\', function(){\n      var card = btn.closest(\'.card\');\n      var m = btn.dataset.m;\n      var pressed = btn.getAttribute(\'aria-pressed\') === \'true\';\n      card.querySelectorAll(\'.marks button\').forEach(function(b){ b.setAttribute(\'aria-pressed\',\'false\'); });\n      if(pressed){ delete marks[card.id]; }\n      else { btn.setAttribute(\'aria-pressed\',\'true\'); marks[card.id] = m; }\n      save(); apply();\n    });\n  });\n\n  var filter = \'all\';\n  function apply(){\n    var kw = (q.value || \'\').trim().toLowerCase();\n    var shown = 0;\n    cards.forEach(function(c){\n      var hitKw = !kw || (c.textContent || \'\').toLowerCase().indexOf(kw) > -1;\n      var hitF = filter === \'all\' || marks[c.id] === filter;\n      var vis = hitKw && hitF;\n      c.hidden = !vis;\n      if(vis) shown++;\n    });\n    // 卷标题：该卷下没有可见题就隐藏\n    document.querySelectorAll(\'.grp\').forEach(function(g){\n      var vol = g.getAttribute(\'data-vol\') || \'\';\n      var any = cards.some(function(c){ return !c.hidden && (c.getAttribute(\'data-vol\') || \'\') === vol; });\n      g.style.display = any ? \'\' : \'none\';\n    });\n    if(cnt) cnt.textContent = \'显示 \' + shown + \' / \' + cards.length + \' 题\';\n  }\n\n  if(q){\n    var t;\n    q.addEventListener(\'input\', function(){ clearTimeout(t); t = setTimeout(apply, 120); });\n  }\n  chips.forEach(function(ch){\n    ch.addEventListener(\'click\', function(){\n      chips.forEach(function(x){ x.setAttribute(\'aria-pressed\',\'false\'); });\n      ch.setAttribute(\'aria-pressed\',\'true\');\n      filter = ch.dataset.f;\n      apply();\n    });\n  });\n\n  // 当前题高亮（目录）\n  var links = [].slice.call(document.querySelectorAll(\'.toc a\'));\n  if(\'IntersectionObserver\' in window && links.length){\n    var map = {};\n    links.forEach(function(a){ map[a.getAttribute(\'href\').slice(1)] = a; });\n    var io = new IntersectionObserver(function(es){\n      es.forEach(function(e){\n        var a = map[e.target.id];\n        if(!a) return;\n        if(e.isIntersecting){ links.forEach(function(x){ x.removeAttribute(\'aria-current\'); }); a.setAttribute(\'aria-current\',\'true\'); }\n      });\n    }, {rootMargin:\'-45% 0px -50% 0px\'});\n    cards.forEach(function(c){ io.observe(c); });\n  }\n\n  // ⑦ 自检勾选：与状态开关共用 localStorage，刷新不丢\n  var PKEY = \'mathlearn:probe\';\n  var probe = {};\n  try { probe = JSON.parse(localStorage.getItem(PKEY) || \'{}\'); } catch(e) { probe = {}; }\n  function psave(){ try{ localStorage.setItem(PKEY, JSON.stringify(probe)); }catch(e){} }\n  function syncProbe(card){\n    var boxes = card.querySelectorAll(\'.b7 .probe input\');\n    if(!boxes.length) return;\n    var all = true;\n    boxes.forEach(function(b){ if(!b.checked) all = false; });\n    var tip = card.querySelector(\'.b7 .probe-done\');\n    if(tip) tip.hidden = !all;\n  }\n  document.querySelectorAll(\'.card\').forEach(function(card){\n    var boxes = card.querySelectorAll(\'.b7 .probe input\');\n    boxes.forEach(function(b){\n      var k = card.id + \':\' + b.getAttribute(\'data-probe\');\n      if(probe[k]) b.checked = true;\n      b.addEventListener(\'change\', function(){\n        if(b.checked) probe[k] = 1; else delete probe[k];\n        psave(); syncProbe(card);\n      });\n    });\n    syncProbe(card);\n  });\n\n  apply();\n})();\n</script>\n')

    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(h))
    print(f"已生成 {a.out}　共 {len(items)} 题")

if __name__ == "__main__":
    main()
