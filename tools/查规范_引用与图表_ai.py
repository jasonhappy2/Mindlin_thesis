"""论文体例机械核查（引用↔文末条目、图表必须被正文引用、浮动体题注齐全）

依据：academic-writing-skills-zh-cn/references/paper-zh-conventions.md
  第 9 条  文末条目须与正文标注一一对应，编号连续、无跳号
  第 17 条 图表必须在正文引用，编号与正文一致，不留孤立图表

用法：python3 tools/查规范_引用与图表_ai.py [main.tex] [references.bib]
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
tex_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "main.tex")
bib_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "references.bib")

tex = open(tex_path, encoding="utf-8").read()
bib = open(bib_path, encoding="utf-8").read() if os.path.exists(bib_path) else ""

cites = set()
for m in re.finditer(r"\\cite[pt]?\{([^}]*)\}", tex):
    for k in m.group(1).split(","):
        if k.strip():
            cites.add(k.strip())
bibkeys = set(re.findall(r"@\w+\{([^,]+),", bib))

print("=== 第 9 条：正文标注 ↔ 文末条目 ===")
print("  正文不同 cite 键 =", len(cites), " bib 条目 =", len(bibkeys))
missing = sorted(cites - bibkeys)
print("  cite 但 bib 缺（会排成 ?）:", missing if missing else "无")
unused = sorted(bibkeys - cites)
print("  bib 有但正文未引（备料库，不算错）= %d" % len(unused))
for k in unused:
    print("     ", k)

print()
print("=== 第 17 条：图表必须在正文引用 ===")
labels = set(m.group(1) for m in re.finditer(r"\\label\{(fig:[^}]*|tab:[^}]*)\}", tex))
refs = set(m.group(1) for m in re.finditer(r"\\(?:ref|autoref|eqref)\{([^}]*)\}", tex))
orphan = sorted(labels - refs)
print("  图/表 label 数 =", len(labels), " 未被正文引用 =", len(orphan))
for k in orphan:
    print("     ", k)

print()
print("=== 浮动体题注（编号连续的前提）===")
nfig = len(re.findall(r"\\begin\{figure\}", tex))
ntab = len(re.findall(r"\\begin\{table\}", tex))
ncap = len(re.findall(r"\\caption", tex))
print("  figure =", nfig, " table =", ntab, " caption =", ncap,
      " 无题注浮动体 =", nfig + ntab - ncap)

bad = bool(missing) or bool(orphan) or (nfig + ntab - ncap) != 0
print()
print("结论：", "有问题，见上" if bad else "全部通过")
sys.exit(1 if bad else 0)
