# -*- coding: utf-8 -*-
"""build_all.py - graphify 全量建图编排器（一次性，放在 output 下，不进 toolbox 根）
★ 按目录粒度跑，每个目录一个 graphify-out，最后用 merge-graphs 合并
"""
import io, os, sys, json, subprocess, time, shutil
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
GRAPHS = os.path.join(WORK, "graphs")
LOGS = os.path.join(WORK, "logs")
for d in (WORK, GRAPHS, LOGS):
    os.makedirs(d, exist_ok=True)

DEV = r"D:\产业发展部"
KB = r"D:\B166ER-openclaw\workspace\anyi-ops-kb"

# (优先级, 目录) —— 优先级小的先跑
PRIORITY = [
    # P0 安逸集团自身的核心文件
    (0, os.path.join(DEV, "重要文件")),
    (0, os.path.join(DEV, "综合汇报材料")),
    (0, os.path.join(DEV, "给董事长的单独汇报")),
    (0, os.path.join(DEV, "意见建议")),
    (0, os.path.join(DEV, "安逸集团集团组织架构")),
    (0, os.path.join(DEV, "集团制度与授权体系")),
    (0, os.path.join(DEV, "十五五规划")),
    (0, os.path.join(DEV, "品牌战略")),
    (0, os.path.join(DEV, "集团品牌资料")),
    (0, os.path.join(DEV, "数智化")),
    (0, os.path.join(DEV, "改造测算")),
    # P1 酒店行业
    (1, os.path.join(DEV, "酒店行业研判")),
    (1, os.path.join(DEV, "行业观点")),
    (1, os.path.join(DEV, "外部相关资料")),
    (1, os.path.join(DEV, "新业态服务商调研")),
    (1, os.path.join(DEV, "酒店调研及会议纪要")),
    (1, os.path.join(DEV, "酒店摸排")),
    (1, os.path.join(DEV, "经营分析会")),
    (1, os.path.join(DEV, "战略与改革")),
    # P2 知识库核心
    (2, os.path.join(KB, "00_安逸集团知识库总览")),
    (2, os.path.join(KB, "00_全域商业市场认知")),
    (2, os.path.join(KB, "01_集团文件")),
    (2, os.path.join(KB, "04_行业研究")),
    (2, os.path.join(KB, "04_情报")),
    (2, os.path.join(KB, "04_方法论")),
    (2, os.path.join(KB, "06_调研")),
    (2, os.path.join(KB, "11_方法论")),
    (2, os.path.join(KB, "12_战略研究")),
    (2, os.path.join(KB, "10_政策追踪")),
    (2, os.path.join(KB, "08_培训手册")),
    (2, os.path.join(KB, "03_组织人事")),
    # P3 旗下酒店
    (3, os.path.join(DEV, "旗下酒店", "华龙宾馆")),
    (3, os.path.join(DEV, "旗下酒店", "花园宾馆改造")),
    (3, os.path.join(DEV, "旗下酒店", "总府皇冠假日酒店")),
    (3, os.path.join(DEV, "旗下酒店", "国堰宾馆")),
    (3, os.path.join(DEV, "旗下酒店", "川宾改造")),
    (3, os.path.join(DEV, "旗下酒店", "安逸茶山")),
    (3, os.path.join(DEV, "旗下酒店", "各子公司10月汇报材料(全) - 2026年子公司口径")),
    (3, os.path.join(DEV, "旗下酒店", "锦宾国际")),
    (3, os.path.join(DEV, "旗下酒店", "乐山锦江嘉州宾馆")),
    (3, os.path.join(DEV, "旗下酒店", "古尔沟华美达")),
    (3, os.path.join(DEV, "旗下酒店", "天府山庄")),
    # P4 其他
    (4, os.path.join(DEV, "新媒体业务")),
    (4, os.path.join(DEV, "培训资料")),
    (4, os.path.join(DEV, "安逸臻选")),
    (4, os.path.join(DEV, "国堰品牌拓展")),
    (4, os.path.join(DEV, "合作方资料")),
    (4, os.path.join(DEV, "人事组织职能绩效")),
    (4, os.path.join(DEV, "考核与工作计划")),
    (4, os.path.join(DEV, "年底冲刺措施")),
    (4, os.path.join(DEV, "出差咨询")),
    (4, os.path.join(DEV, "集团产业发展部")),
    (4, os.path.join(DEV, "集团科创部")),
    # P5 知识库大块（最后）
    (5, os.path.join(KB, "07_战略与改革")),
    (5, os.path.join(KB, "02_项目")),
    (5, os.path.join(KB, "08_入职后情报_2026-08-03至08-08")),
]

def tag(p):
    return (p.replace(":", "").replace("\\", "__").replace(" ", "_")
             .replace("(", "").replace(")", "").replace(".", "_"))[-90:]

def run_one(item):
    pri, d = item
    name = tag(d)
    out = os.path.join(GRAPHS, name)
    log = os.path.join(LOGS, name + ".log")
    if os.path.exists(os.path.join(out, "graph.json")):
        return {"dir": d, "status": "cached", "name": name}
    if not os.path.isdir(d):
        return {"dir": d, "status": "missing"}
    env = dict(os.environ)
    env["GRAPHIFY_BACKEND"] = "deepseek"
    t0 = time.time()
    try:
        r = subprocess.run([EXE, d, "--model", "deepseek-chat", "--no-viz"],
                           capture_output=True, timeout=5400, env=env)
        txt = (r.stdout + r.stderr).decode("utf-8", "replace")
        open(log, "w", encoding="utf-8").write(txt)
        src_out = os.path.join(d, "graphify-out")
        if os.path.isdir(src_out):
            if os.path.isdir(out):
                shutil.rmtree(out, ignore_errors=True)
            shutil.move(src_out, out)
        return {"dir": d, "status": "ok" if r.returncode == 0 else "rc%d" % r.returncode,
                "name": name, "sec": round(time.time()-t0, 1),
                "tail": txt.strip().split("\n")[-1][:160]}
    except Exception as e:
        return {"dir": d, "status": "err", "name": name, "err": str(e)[:160]}

def main():
    items = sorted(PRIORITY, key=lambda x: x[0])
    print("共 %d 个目录待建图，线程池 6" % len(items), flush=True)
    done = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(run_one, items):
            done.append(res)
            print("[%s] %-70s %s" % (res.get("status"), res.get("name", "")[-68:], res.get("sec", "")), flush=True)
            json.dump(done, open(os.path.join(WORK, "status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = [d for d in done if d["status"] in ("ok", "cached")]
    print("\n完成 %d / %d" % (len(ok), len(items)), flush=True)
    json.dump(done, open(os.path.join(WORK, "status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
