#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_blocks.py —— 校验六模块讲解稿数据是否合格。

用法：python3 check_blocks.py data.json [--strict]
"""
import json, sys, re

def _plain(t):
    """去 HTML 标签后再数字数，避免公式标记干扰。"""
    return re.sub(r'<[^>]+>', '', str(t))

MODS = ["think", "chart", "basic", "solve", "wrong", "key"]

# 一句话超过这个字数，六年级读起来就要回读
LONG_SENT = 42
# think 内部六步：ask / cond / first / method / steps / verify

def check(items, strict=False):
    errs, warns = [], []
    for i, it in enumerate(items, 1):
        tag = it.get("no") or f"#{i}"
        # 必填
        for f in ["no", "title", "point", "quiz"]:
            if not str(it.get(f, "")).strip():
                errs.append(f"{tag}: 缺少 {f}")
        # 考点长度
        pt = it.get("point", "")
        if len(pt) > 18:
            warns.append(f"{tag}: 考点超过 18 字（{len(pt)}）")
        # think 六步
        t = it.get("think", {})
        for k in ["ask", "cond", "method"]:
            if not str(t.get(k, "")).strip():
                errs.append(f"{tag}: 解题思路缺少 {k}")
        # ③ 第一性原理：四问齐全，且不能复述题面
        fp = t.get("first")
        if not fp:
            errs.append(f"{tag}: 缺少③第一性原理思考（first）")
        else:
            if not isinstance(fp, dict):
                errs.append(f"{tag}: first 必须是 dict（fact/goal/limit/derive）")
            else:
                for k in ["fact", "goal", "limit", "derive"]:
                    if not str(fp.get(k, "")).strip():
                        errs.append(f"{tag}: 第一性原理缺少 {k}")
                der = str(fp.get("derive", ""))
                if der and not re.search(r"既然|因为|所以|只能|必然|一定|第一步|步骤|结论|推出", der):
                    warns.append(f"{tag}: 第一性原理的 derive 缺推导连接词（既然…所以… 或 第一步…结论…）")
                if der and len(der) < 30:
                    warns.append(f"{tag}: 第一性原理的 derive 偏短（{len(der)} 字），可能没推到方法")
                fac = str(fp.get("fact", ""))
                quiz = str(it.get("quiz", ""))
                if fac and quiz and len(fac) > 12:
                    # fact 与题干高度重合，说明在复述题面
                    common = sum(1 for c in fac if c in quiz) / max(len(fac), 1)
                    if common > 0.85:
                        warns.append(f"{tag}: 第一性原理的 fact 与题干重合度过高，疑似复述题面（{common:.0%}）")
                # 句子长度：六年级一句话读不完就不算通俗
                for fld in ["fact", "goal", "limit", "derive"]:
                    txt = _plain(fp.get(fld, ""))
                    longs = [x.strip() for x in re.split(r"(?<=[。；！？])", txt)
                             if len(x.strip()) > LONG_SENT]
                    if len(longs) >= 2:
                        warns.append(f"{tag}: 第一性原理 {fld} 有 {len(longs)} 句超过 {LONG_SENT} 字，建议断开")

                # derive 不能和 method 重复
                meth = str(t.get("method", ""))
                if der and meth and len(der) > 20:
                    tail = der[-20:]
                    if tail in meth:
                        warns.append(f"{tag}: 第一性原理的 derive 与 method 重复，应只给原因不给结论")
        steps = t.get("steps") or []
        if len(steps) < 2:
            errs.append(f"{tag}: 分步求解少于 2 步")
        for j, s in enumerate(steps, 1):
            if "为什么" not in s:
                warns.append(tag + f": 第{j}步没写 为什么")
            if "检查" not in s:
                warns.append(tag + f": 第{j}步没写 检查什么")
        if not str(t.get("verify", "")).strip():
            errs.append(f"{tag}: 缺少⑥检查答案")
        # 方法名（触发式）
        if "→" not in str(t.get("method", "")):
            warns.append(tag + ": 确定方法建议写成 看到A -> 用B 的触发式句子")
        # 基础知识 3-5
        b = it.get("basic") or []
        if len(b) < 3:
            errs.append(f"{tag}: 基础知识少于 3 条（{len(b)}）")
        if len(b) > 6:
            warns.append(f"{tag}: 基础知识超过 6 条（{len(b)}）")
        # 标准作答
        s = it.get("solve") or []
        if len(s) < 2:
            errs.append(f"{tag}: 标准作答少于 2 行")
        elif not s[0].startswith("解"):
            warns.append(tag + ": 标准作答首行未以 解 开头")
        if not any("答" in x for x in s):
            warns.append(tag + ": 标准作答缺 答")
        # 易错点
        w = it.get("wrong") or []
        if len(w) < 2:
            errs.append(f"{tag}: 易错点少于 2 条（{len(w)}）")
        for x in w:
            if "→" not in x:
                warns.append(tag + ": 易错点未写成 错-为什么-怎么躲 三段式")
        # 一句话
        k = it.get("key", "")
        if not k.strip():
            errs.append(f"{tag}: 缺少一句话记住")
        elif len(_plain(k)) > 30:
            warns.append(f"{tag}: 一句话超过 30 字（{len(k)}）")
    return errs, warns

def main():
    if len(sys.argv) < 2:
        print("用法：python3 check_blocks.py data.json"); sys.exit(1)
    items = json.load(open(sys.argv[1], encoding="utf-8"))
    errs, warns = check(items)
    print(f"共 {len(items)} 题")
    print(f"错误 {len(errs)} 条，提醒 {len(warns)} 条")
    for e in errs[:40]:
        print("  ✗", e)
    for w in warns[:40]:
        print("  !", w)
    if "--strict" in sys.argv:
        sys.exit(1 if (errs or warns) else 0)
    sys.exit(1 if errs else 0)

if __name__ == "__main__":
    main()
