import sys
for p in sys.argv[1:]:
    t = open(p, "rb").read().decode("utf-8")
    print("=== " + p.split("\\")[-1].split("/")[-1])
    for i, line in enumerate(t.split("\n"), 1):
        if "�" in line:
            for j, ch in enumerate(line):
                if ch == "�":
                    print("  行%d 列%d: ...%s" % (i, j, line[max(0,j-28):j+28]))