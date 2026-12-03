import io
p = r"D:\B166ER-openclaw\workspace\toolbox\gongwen_src\产发部2026年工作总结及2027年工作计划.md"
c = io.open(p, encoding="utf-8").read()
n = c.count("**")
io.open(p, "w", encoding="utf-8").write(c.replace("**", ""))
print("STRIPPED", n)
