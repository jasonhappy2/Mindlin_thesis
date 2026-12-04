"""华侨大学学位论文（硕士）格式规范符合性检查

依据：土木工程学院 2024 级中期检查附件7
  《华侨大学研究生学位论文的基本要求及撰写格式规范》
   1.3     硕士论文正文不少于 3 万字
   1.4.1   组成 14 项：封面/决议/声明/序言/摘要/目录/图表清单/正文/参考文献/
           附录/索引/致谢/个人简历/AI 工具声明
   1.5.1   页边距 上 3.8 下 3.8 左 3.2 右 3.2 cm
   1.5.2   页码：下居中、Times New Roman 五号、无修饰线；前置罗马、正文阿拉伯
   1.5.3   页眉：居中五号；偶数页“华侨大学硕士（博士）学位论文”、奇数页一级标题
   2.3     中文摘要 500~800 汉字；关键词 3~8 个，分号间隔；另有英文摘要
   目录    列至二级节标题

用法：python3 tools/查华大规范_ai.py
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PDF = os.path.join(ROOT, "main.pdf")
MAIN = os.path.join(ROOT, "main.tex")
ABS = os.path.join(ROOT, "abstract.tex")

if not os.path.exists(PDF):
    print("缺 main.pdf，请先编译：latexmk -xelatex main.tex")
    sys.exit(2)

txt = subprocess.run(["pdftotext", "-layout", PDF, "-"],
                     capture_output=True, text=True).stdout
han = len(re.findall(r"[\u4e00-\u9fff]", txt))
main = open(MAIN, encoding="utf-8").read()

abs_t = open(ABS, encoding="utf-8").read()
m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", abs_t, flags=re.S)
zh = re.sub(r"\$[^$]*\$", "", m.group(1)) if m else ""
zh_n = len(re.findall(r"[\u4e00-\u9fff]", zh))
m_en = re.search(r"\\begin\{abstractEn\}(.*?)\\end\{abstractEn\}", abs_t, flags=re.S)
en_n = len(re.findall(r"[A-Za-z][A-Za-z'-]*", m_en.group(1))) if m_en else 0
kw = re.search(r"\\keywords\{([^}]*)\}", abs_t)
kw_n = (kw.group(1).count("；") + 1) if kw else 0

parts = [
    ("目录", "\\tableofcontents"),
    ("参考文献", "\\bibliography{"),
    ("致谢", "acknowledgements"),
    ("个人简历", "\\include{cv}"),
    ("AI 工具声明", "\\include{ai}"),
]

print("=== 篇幅（规范 1.3：硕士 ≥3 万字）===")
print("  全文汉字数 = %d  / 30000  （%.0f%%）" % (han, han / 30000 * 100))
print("  还差 = %d 字" % max(0, 30000 - han))
print()
print("=== 摘要与关键词（规范 2.3）===")
ok = 500 <= zh_n <= 800
print("  中文摘要 %d 汉字（500~800）%s" % (zh_n, "✓" if ok else "✗"))
print("  英文摘要 %d 词 %s" % (en_n, "✓" if en_n > 150 else "✗ 偏少"))
print("  关键词 %d 个（3~8）%s" % (kw_n, "✓" if 3 <= kw_n <= 8 else "✗"))
print()
print("=== 组成（规范 1.4.1 第 9~14 项）===")
for name, pat in parts:
    print("  %-10s %s" % (name, "✓" if pat in main else "✗ 缺"))
print()
print("=== 结构（目录列至二级节）===")
print("  章 %d、一级节 %d、二级节 %d、三级节 %d %s" % (
    len(re.findall(r"\\chapter\{", main)), len(re.findall(r"\\section\{", main)),
    len(re.findall(r"\\subsection\{", main)), len(re.findall(r"\\subsubsection\{", main)),
    "✓" if "\\subsubsection{" not in main else "✗ 有三级标题"))
