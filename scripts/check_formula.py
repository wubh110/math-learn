# -*- coding: utf-8 -*-
"""公式校验：抓裸分数残留、复合分数残留、结构性字段污染、图示内误插标签。

用法：
    python3 check_formula.py data/all.json
    python3 check_formula.py data/all.json --strict   # 提醒也算失败

退出码：0 通过，1 有错误（--strict 时提醒也算）
"""
import json, re, sys, argparse

SKIP_DEEP = ('title', 'point', 'no', 'group')

# 裸分数：1/4 这种；排除已转的标签内部、URL、日期
RE_BARE = re.compile(r'(?<![\d./<>\w\-])(\d{1,4})\s*/\s*(\d{1,4})(?![\d./>\w])')
# 复合分数：(a×b)/(c×d)
RE_COMPLEX = re.compile(r'\([^()<>]{1,20}\)\s*/\s*\([^()<>]{1,20}\)')
# 结构性字段出现标签
RE_TAG = re.compile(r'<span|<sup|<sub')
# 未转的中文分式
RE_CN = re.compile(r'[一二三四五六七八九十百零]+分之[一二三四五六七八九十百零]+')
# 近似值
RE_APPROX = re.compile(r'≈\s*(\d+\.\d+)')
# 整数近似（合法，仅用于上下文判断）
RE_APPROX_INT = re.compile(r'≈\s*(\d+)(?![\d.])')


def walk_strings(obj, path=''):
    """遍历对象里所有字符串，产出 (路径, 值)。"""
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, f'{path}[{i}]')
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, f'{path}.{k}' if path else k)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('data')
    ap.add_argument('--strict', action='store_true', help='提醒也算失败')
    args = ap.parse_args()

    data = json.load(open(args.data, encoding='utf-8'))
    if isinstance(data, dict):
        data = data.get('items') or data.get('data') or [data]

    errs, warns, infos = [], [], []

    for item in data:
        no = item.get('no') or '?'
        for path, val in walk_strings(item):
            if not val:
                continue
            leaf = path.split('.')[-1].split('[')[0]

            # 1) 结构性字段不能有标签
            if leaf in SKIP_DEEP and RE_TAG.search(val):
                errs.append(f'{no} {path}: 结构性字段含 HTML 标签 —— {val[:60]}')

            # 2) 图示 <pre> 内不能有标签
            if leaf in ('chart', 'chart_note') and RE_TAG.search(val):
                errs.append(f'{no} {path}: 图示会被 html.escape，不能放标签 —— {val[:60]}')

            # 图示内允许斜杠分数，跳过下面两项
            if leaf in ('chart', 'chart_note'):
                continue

            # 3) 复合分数残留
            for m in RE_COMPLEX.finditer(val):
                errs.append(f'{no} {path}: 复合分数未转 —— {m.group()}')

            # 4) 裸分数残留
            for m in RE_BARE.finditer(val):
                num, den = int(m.group(1)), int(m.group(2))
                # 明显是年份/编号的跳过
                if num > 1900 or den > 1900:
                    continue
                warns.append(f'{no} {path}: 裸分数 —— {m.group()}')

            # 5) 中文分式残留
            for m in RE_CN.finditer(val):
                errs.append(f'{no} {path}: 中文分式未转 —— {m.group()}')

            # 6) 近似值精度不一致（同一句内）
            for sent in re.split(r'[。；]', val):
                aps = RE_APPROX.findall(sent)
                if len(aps) >= 2:
                    decs = {len(a.split('.')[1]) for a in aps}
                    if len(decs) > 1:
                        infos.append(
                            f'{no} {path}: 近似值精度 {aps}'
                            f'（分数转小数再运算，有效位减少属正常）')

            # 7) 精确值误用约等号：仅当同一分句里既有 ≈整数 又有 =精确值 时提示
            #    （≈28 这类四舍五入后的整数近似是合法的，不能一概而论）
            for sent in re.split(r'[。；]', val):
                has_approx_int = RE_APPROX_INT.search(sent)
                has_eq_frac = re.search(r'\d+\s*[+\-×÷]\s*\d+\s*=\s*\d', sent)
                if has_approx_int and has_eq_frac:
                    warns.append(
                        f'{no} {path}: 同句混用 ≈ 与 = ，请确认哪个是精确值 '
                        f'—— {sent.strip()[:50]}')

    print(f'共 {len(data)} 题')
    if errs:
        print(f'\n错误 {len(errs)} 条：')
        for e in errs[:30]:
            print('  ✗', e)
        if len(errs) > 30:
            print(f'  …另有 {len(errs)-30} 条')
    if warns:
        print(f'\n提醒 {len(warns)} 条（可能是并列数量，如"单价 2.8 / 3.8"，需人工确认）：')
        for w in warns[:30]:
            print('  !', w)
        if len(warns) > 30:
            print(f'  …另有 {len(warns)-30} 条')
    if infos:
        print(f'\n提示 {len(infos)} 条（不影响正确性，仅供参考）：')
        for i in infos[:10]:
            print('  ·', i)
        if len(infos) > 10:
            print(f'  …另有 {len(infos)-10} 条')
    if not errs and not warns and not infos:
        print('\n错误 0 条，提醒 0 条')

    sys.exit(1 if errs or (args.strict and warns) else 0)


if __name__ == '__main__':
    main()
