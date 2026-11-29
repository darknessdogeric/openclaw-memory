# -*- coding: utf-8 -*-
"""ops_kit.py —— 运营与供应链管理核心模型计算器
内化自 Jacobs & Chase《运营管理》(Operations and Supply Chain Management)
只做数学，不做判断；每个结果都要求使用者自己填口径。
"""
import io, sys, os, math, json, argparse

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


# ---------- 1. Little 定律 ----------
def little(L=None, rate=None, W=None):
    """L = rate * W  （库存 = 流率 x 停留时间）
    三取二求一。单位必须自洽：L=件/人/房，rate=件/单位时间，W=单位时间。
    """
    given = sum(x is not None for x in (L, rate, W))
    if given < 2:
        return {"ok": False, "msg": "至少给两个量"}
    if L is not None and rate is not None and W is None:
        return {"ok": True, "solved": "W(停留时间)", "value": L / rate, "formula": "W = L / rate"}
    if L is not None and W is not None and rate is None:
        return {"ok": True, "solved": "rate(流率)", "value": L / W, "formula": "rate = L / W"}
    if rate is not None and W is not None and L is None:
        return {"ok": True, "solved": "L(在制品/库存)", "value": rate * W, "formula": "L = rate x W"}
    return {"ok": True, "solved": "校验", "value": {"L": L, "rate": rate, "W": W},
            "note": "三量齐备，请自行核对 L ?= rate*W"}


# ---------- 2. 流程分析 ----------
def flow(demand=None, available=None, unit_time=None, servers=1):
    """流程基本量：节拍时间、单资源产能、所需资源数、瓶颈产能
    demand        需求量（单位/期）
    available     可用时间（同一期）
    unit_time     单件加工时间（与 available 同单位）
    servers       并行资源数
    """
    out = {}
    if demand and available:
        out["节拍时间 takt"] = available / demand
    if unit_time:
        out["单资源产能"] = 1.0 / unit_time
        out["单资源周期"] = unit_time
    if demand and available and unit_time:
        need = demand * unit_time / available
        out["理论所需资源数"] = need
        out["向上取整"] = math.ceil(need)
        out["利用率(按取整)"] = need / math.ceil(need)
    if unit_time and servers:
        out["并行 s 台产能"] = servers / unit_time
    return out


def bottleneck(stations):
    """stations = [(名称, 单位加工时间), ...]
    返回瓶颈、流程产能、节拍、各工序利用率
    """
    if not stations:
        return {"ok": False}
    worst = max(stations, key=lambda x: x[1])
    cap = 1.0 / worst[1]
    return {
        "ok": True,
        "瓶颈工序": worst[0],
        "瓶颈单件时间": worst[1],
        "流程产能(单位/时间)": cap,
        "流程节拍": worst[1],
        "各工序利用率": {n: t / worst[1] for n, t in stations},
        "提示": "流程产能永远由瓶颈决定；非瓶颈加资源不增产，只增在制品",
    }


# ---------- 3. 排队论 ----------
def _mm_s(lam, mu, s):
    if lam <= 0 or mu <= 0 or s < 1:
        return {"ok": False, "msg": "参数非法"}
    rho = lam / (s * mu)
    if rho >= 1:
        return {"ok": False, "msg": "rho>=1 系统不稳定（到达超过服务能力）", "rho": rho}
    a = lam / mu
    # P0
    term = sum(a ** n / math.factorial(n) for n in range(s))
    term += (a ** s) / (math.factorial(s) * (1 - rho))
    P0 = 1.0 / term
    Lq = P0 * (a ** s) * rho / (math.factorial(s) * (1 - rho) ** 2)
    Wq = Lq / lam
    W = Wq + 1.0 / mu
    L = lam * W
    # 到达即排队的概率（Erlang C）
    Pw = P0 * (a ** s) / (math.factorial(s) * (1 - rho))
    return {"ok": True, "rho": rho, "P0": P0, "P_需排队": Pw,
            "Lq(队列长度)": Lq, "Wq(排队等待)": Wq, "W(系统内停留)": W, "L(系统内总数)": L,
            "servers": s}


def queue(lam, mu, servers=1):
    return _mm_s(lam, mu, servers)


# ---------- 4. 学习曲线 ----------
def learning(first_cost, rate, units, mode="unit"):
    """first_cost 首件成本；rate 学习率(0<rate<1，如 0.8)；units 第 n 件或累计 n 件
    mode="unit"   -> 第 n 件的成本
    mode="cumulative" -> 前 n 件的累计平均成本（精确求和）
    """
    if not (0 < rate < 1):
        return {"ok": False, "msg": "学习率须在 (0,1)"}
    b = math.log(rate) / math.log(2)
    n = int(units)
    unit_n = first_cost * (n ** b)
    total = sum(first_cost * (i ** b) for i in range(1, n + 1))
    return {
        "ok": True, "b(指数)": b, "学习率": rate,
        "第n件成本": unit_n,
        "前n件累计总成本": total,
        "前n件累计平均成本": total / n,
        "翻倍后成本(2n)": first_cost * ((2 * n) ** b),
        "提示": "b=log(rate)/log(2)；成本降幅按累计产量翻倍计，不按时间",
    }


# ---------- 5. EOQ ----------
def eoq(demand, order_cost, holding_cost):
    if demand <= 0 or order_cost <= 0 or holding_cost <= 0:
        return {"ok": False, "msg": "参数须为正"}
    q = math.sqrt(2 * demand * order_cost / holding_cost)
    return {"ok": True, "EOQ": q, "年订货次数": demand / q,
            "年总成本": math.sqrt(2 * demand * order_cost * holding_cost),
            "提示": "H 为单件年持有成本(不是持有率)；若用持有率 i 则 H=单价*i"}


# ---------- 6. 能力决策：NPV 比较 ----------
def npv(cashflows, rate):
    return sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cashflows))


def capacity_tree(options, discount):
    """options = [{"name":..., "cashflows":[...], "prob": 1.0}, ...]
    每个方案给现金流序列（第0期为投入，负值），按概率加权后折现比较。
    """
    rows = []
    for o in options:
        v = npv(o["cashflows"], discount)
        rows.append({"方案": o["name"], "NPV": v, "概率": o.get("prob", 1.0),
                     "加权NPV": v * o.get("prob", 1.0)})
    rows.sort(key=lambda x: -x["加权NPV"])
    return {"ok": True, "折现率": discount, "排序": rows,
            "提示": "NPV 只做同口径比较；不同风险等级须另加风险调整"}


# ---------- 7. 生产率 ----------
def productivity(output, inputs):
    """output 数值；inputs = {名称: 数量}（须同一计量口径或已折成同一单位）"""
    tot = sum(inputs.values())
    out = {"单要素生产率": {k: output / v for k, v in inputs.items() if v}}
    if tot:
        out["多要素生产率"] = output / tot
    out["提示"] = "跨单位求和多要素生产率只在投入已折算为同一计价单位时成立"
    return out


# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser(description="运营与供应链管理核心模型计算器")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("little"); p.add_argument("--L", type=float); p.add_argument("--rate", type=float); p.add_argument("--W", type=float)
    p = sub.add_parser("flow"); p.add_argument("--demand", type=float); p.add_argument("--available", type=float); p.add_argument("--unit-time", type=float); p.add_argument("--servers", type=int, default=1)
    p = sub.add_parser("queue"); p.add_argument("--lam", type=float, required=True); p.add_argument("--mu", type=float, required=True); p.add_argument("--servers", type=int, default=1)
    p = sub.add_parser("learning"); p.add_argument("--first", type=float, required=True); p.add_argument("--rate", type=float, required=True); p.add_argument("--units", type=int, required=True)
    p = sub.add_parser("eoq"); p.add_argument("--demand", type=float, required=True); p.add_argument("--order-cost", type=float, required=True); p.add_argument("--holding", type=float, required=True)

    a = ap.parse_args()
    if a.cmd == "little":
        r = little(a.L, a.rate, a.W)
    elif a.cmd == "flow":
        r = flow(a.demand, a.available, a.unit_time, a.servers)
    elif a.cmd == "queue":
        r = queue(a.lam, a.mu, a.servers)
    elif a.cmd == "learning":
        r = learning(a.first, a.rate, a.units)
    elif a.cmd == "eoq":
        r = eoq(a.demand, a.order_cost, a.holding)
    else:
        ap.print_help(); return
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
