# -*- coding: utf-8 -*-
"""把纯文本数学表达式转成排版标记。

用法：
    from mathify import mathify, mathify_except_structure
    s2 = mathify(s)                    # 转正文
    t2 = mathify_except_structure(t)   # 转正文，但结构性字段保持纯文本

规则见 references/formula-typesetting.md
"""
import re

def frac(num, den):
    """竖排分式。"""
    return f'<span class="fr"><i>{num}</i><b>{den}</b></span>'

def sqrt(body):
    """根号，横线覆盖 body。"""
    return f'<span class="sq"><span>{body}</span></span>'

# ---------- 中文数字 ----------
_CN = {
    '一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,
    '十':10,'十一':11,'十二':12,'十三':13,'十四':14,'十五':15,'十六':16,
    '十七':17,'十八':18,'十九':19,'二十':20,'二十五':25,'三十':30,'四十':40,
    '五十':50,'六十':60,'七十':70,'八十':80,'九十':90,'百':100,'千':1000,
}

def _cn2n(s):
    if s in _CN:
        return _CN[s]
    if s.startswith('十'):
        return 10 + _CN.get(s[1:], 0)
    if '十' in s:
        a, b = s.split('十', 1)
        return _CN.get(a, 1) * 10 + (_CN.get(b, 0) if b else 0)
    return None

def conv_cn(t):
    """'十分之八' -> 分式。"""
    def f(m):
        den, num = _cn2n(m.group(1)), _cn2n(m.group(2))
        return frac(num, den) if num and den else m.group(0)
    return re.sub(r'([一二三四五六七八九十百零]+)分之([一二三四五六七八九十百零]+)', f, t)

# ---------- 带分数 ----------
def conv_mixed(t):
    """'2又6/25' -> '2' + 分式。必须早于 conv_frac，否则 '又' 会被当分隔符。"""
    def f(m):
        return f'{m.group(1)}{frac(m.group(2), m.group(3))}'
    return re.sub(r'(?<!\d)(\d+)\s*又\s*(\d+)\s*/\s*(\d+)(?!\d)', f, t)

# ---------- 复合分数 ----------
def conv_complex(t):
    """'(1×4)/(9×9)' -> 分子分母各为一整个分式。必须早于 conv_frac。"""
    def f(m):
        num = m.group(1).strip()
        den = m.group(2).strip()
        return frac(num, den)
    return re.sub(r'\(([^()<>]{1,20})\)\s*/\s*\(([^()<>]{1,20})\)', f, t)

# ---------- 简单分数 ----------
def conv_frac(t):
    """'1/4' -> 分式。排除已生成的 <i>/<b> 内部与 URL。"""
    def f(m):
        return frac(m.group(1), m.group(2))
    return re.sub(r'(?<![\d./<>\w\-])(\d{1,4})\s*/\s*(\d{1,4})(?![\d./>\w])', f, t)

# ---------- 根号 ----------
def conv_sqrt(t):
    """'√12' -> 根号；'√(10²+7²)' -> 根号覆盖括号内容。"""
    # 先处理带括号的
    t = re.sub(r'√\s*[(（]([^()（）]+)[)）]',
               lambda m: sqrt(m.group(1).strip()), t)
    # 再处理裸数字/字母
    t = re.sub(r'√\s*([\d\w²³]+)', lambda m: sqrt(m.group(1)), t)
    return t

# ---------- 上标 ----------
def conv_sup(t):
    """只处理明确的幂语境，不碰已有 ² ³ 字符。"""
    return re.sub(r'(?<=[a-zA-Z\)])(\d)(?=\s*[=＋+\-×÷，。；、）])', r'<sup>\1</sup>', t)


def mathify(t):
    """完整转换。顺序不可调换：
    带分数 -> 复合分数 -> 中文 -> 根号 -> 简单分数
    """
    if not isinstance(t, str) or not t:
        return t
    t = conv_mixed(t)
    t = conv_complex(t)
    t = conv_cn(t)
    t = conv_sqrt(t)
    t = conv_frac(t)
    return t


# ---------- 结构性字段 ----------
STRUCT_FIELDS = ('title', 'point', 'no', 'group')

def plain(t):
    """把已转换的标记还原成纯文本，用于结构性字段。"""
    if not isinstance(t, str):
        return t
    t = re.sub(r'<span class="fr"><i>(.+?)</i><b>(.+?)</b></span>', r'\1/\2', t)
    t = re.sub(r'<span class="sq"><span>(.+?)</span></span>', r'√(\1)', t)
    t = re.sub(r'<sup>(.+?)</sup>', r'^\1', t)
    return t

def mathify_item(item):
    """对整个题目对象做转换，自动跳过结构性字段与 chart（pre 内不能放 HTML）。"""
    SKIP = STRUCT_FIELDS + ('chart', 'chart_note')
    out = {}
    for k, v in item.items():
        if k in SKIP:
            out[k] = plain(v) if isinstance(v, str) else v
        elif isinstance(v, str):
            out[k] = mathify(v)
        elif isinstance(v, list):
            out[k] = [mathify(x) if isinstance(x, str) else x for x in v]
        elif isinstance(v, dict):
            out[k] = mathify_item(v)
        else:
            out[k] = v
    return out


if __name__ == '__main__':
    tests = [
        ('计算：2/3 + 1/9 × 4/9', '计算：[2/3] + [1/9] × [4/9]'),
        ('十分之八的人', '[8/10]的人'),
        ('1又3/4 化成假分数是 7/4', '1[3/4] 化成假分数是 [7/4]'),
        ('r = √12 = 2√3', 'r = √(12) = 2√(3)'),
        ('(1×4)/(9×9) = 4/81', '[[1×4]/[9×9]] = [4/81]'),
        ('√(10² + 7²) = 149', '√(10²+7²) = 149'),
    ]
    for src, _ in tests:
        print(f'{src}\n  -> {mathify(src)}\n')
