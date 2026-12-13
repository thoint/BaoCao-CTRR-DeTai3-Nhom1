# -*- coding: utf-8 -*-
"""
BTL Cấu trúc rời rạc - Đề tài 3
Lập lộ trình xe quét rác đi qua mọi đoạn đường đúng một lần
(Đường đi / chu trình Euler - Hierholzer - Bài toán người đưa thư Trung Hoa)

Chạy:  python euler_sweeper.py
Yêu cầu: Python 3.8+, matplotlib (chỉ để vẽ hình; không có vẫn chạy được phần tính toán)
"""
import csv
import heapq
import json
import os
import sys

INF = float("inf")
BASE = os.path.dirname(os.path.abspath(__file__))


# ----------------------------------------------------------------------------
# 1. ĐỌC DỮ LIỆU & KIỂM TRA HỢP LỆ
# ----------------------------------------------------------------------------
def load_nodes(path):
    nodes = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            nodes[int(r["id"])] = (r["name"], float(r["x"]), float(r["y"]))
    return nodes


def load_edges(path, nodes):
    """Trả về danh sách cạnh [(u, v, w)], kiểm tra dữ liệu đầu vào."""
    edges, seen = [], set()
    with open(path, encoding="utf-8") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            u, v, w = int(r["u"]), int(r["v"]), float(r["length_km"])
            if u not in nodes or v not in nodes:
                raise ValueError(f"Dòng {line_no}: đỉnh không tồn tại ({u},{v})")
            if u == v:
                raise ValueError(f"Dòng {line_no}: khuyên (u = v) không hợp lệ")
            if w <= 0:
                raise ValueError(f"Dòng {line_no}: chiều dài phải dương")
            key = (min(u, v), max(u, v))
            if key in seen:
                raise ValueError(f"Dòng {line_no}: cạnh trùng {key}")
            seen.add(key)
            edges.append((u, v, w))
    return edges


# ----------------------------------------------------------------------------
# 2. CẤU TRÚC ĐỒ THỊ, BẬC, LIÊN THÔNG
# ----------------------------------------------------------------------------
def build_adj(vertices, edges):
    """Danh sách kề lưu (đỉnh kề, id cạnh). Dùng id cạnh để hỗ trợ đa đồ thị."""
    adj = {v: [] for v in vertices}
    for eid, (u, v, _) in enumerate(edges):
        adj[u].append((v, eid))
        adj[v].append((u, eid))
    return adj


def degrees(vertices, edges):
    d = {v: 0 for v in vertices}
    for u, v, _ in edges:
        d[u] += 1
        d[v] += 1
    return d


def is_connected(vertices, edges):
    """Kiểm tra liên thông (bỏ qua đỉnh bậc 0) bằng DFS."""
    adj = build_adj(vertices, edges)
    active = [v for v in vertices if adj[v]]
    if not active:
        return True
    seen, stack = {active[0]}, [active[0]]
    while stack:
        x = stack.pop()
        for y, _ in adj[x]:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return all(v in seen for v in active)


def check_euler(vertices, edges):
    """Áp dụng định lý Euler. Trả về (loại, danh sách đỉnh lẻ)."""
    if not is_connected(vertices, edges):
        return "KHONG_LIEN_THONG", []
    deg = degrees(vertices, edges)
    odd = [v for v in vertices if deg[v] % 2 == 1]
    if len(odd) == 0:
        return "CHU_TRINH", odd
    if len(odd) == 2:
        return "DUONG_DI", odd
    return "KHONG_TON_TAI", odd


# ----------------------------------------------------------------------------
# 3. THUẬT TOÁN HIERHOLZER (bản lặp, dùng ngăn xếp)
# ----------------------------------------------------------------------------
def hierholzer(vertices, edges, start):
    """
    Tìm chu trình/đường đi Euler trên (đa) đồ thị vô hướng.
    Ý tưởng: đi theo cạnh chưa dùng cho tới khi kẹt (chắc chắn quay về đỉnh
    xuất phát của chu trình con), rồi lùi (backtrack) và "ghép" các chu trình
    con vào đúng vị trí. Mỗi cạnh được xét O(1) lần  =>  độ phức tạp O(V + E).
    Trả về (dãy đỉnh, dãy id cạnh).
    """
    adj = build_adj(vertices, edges)
    used = [False] * len(edges)
    ptr = {v: 0 for v in vertices}
    stack = [(start, -1)]
    circuit_v, circuit_e = [], []
    while stack:
        v, via = stack[-1]
        while ptr[v] < len(adj[v]) and used[adj[v][ptr[v]][1]]:
            ptr[v] += 1
        if ptr[v] == len(adj[v]):           # kẹt -> lùi, ghi nhận vào kết quả
            stack.pop()
            circuit_v.append(v)
            if via != -1:
                circuit_e.append(via)
        else:
            w, eid = adj[v][ptr[v]]
            used[eid] = True
            stack.append((w, eid))
    circuit_v.reverse()
    circuit_e.reverse()
    if len(circuit_e) != len(edges):
        raise RuntimeError("Hierholzer không phủ hết cạnh (đồ thị không liên thông?)")
    return circuit_v, circuit_e


def verify_route(edges, route_v, route_e):
    """Kiểm chứng: mỗi cạnh dùng đúng 1 lần và các cạnh liên tiếp nối đúng đỉnh."""
    if sorted(route_e) != list(range(len(edges))):
        return False
    for i, eid in enumerate(route_e):
        u, v, _ = edges[eid]
        a, b = route_v[i], route_v[i + 1]
        if {a, b} != {u, v}:
            return False
    return True


# ----------------------------------------------------------------------------
# 4. ĐƯỜNG ĐI NGẮN NHẤT (Chương 8): Dijkstra và Floyd-Warshall
# ----------------------------------------------------------------------------
def dijkstra(vertices, edges, src):
    adj = build_adj(vertices, edges)
    dist = {v: INF for v in vertices}
    dist[src] = 0.0
    pq = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, eid in adj[u]:
            nd = d + edges[eid][2]
            if nd < dist[v] - 1e-12:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def floyd_warshall(vertices, edges):
    """Trả về ma trận khoảng cách và ma trận nxt để truy vết đường đi."""
    dist = {u: {v: (0.0 if u == v else INF) for v in vertices} for u in vertices}
    nxt = {u: {v: None for v in vertices} for u in vertices}
    for u, v, w in edges:
        if w < dist[u][v]:
            dist[u][v] = dist[v][u] = w
            nxt[u][v] = v
            nxt[v][u] = u
    for k in vertices:
        for i in vertices:
            if dist[i][k] == INF:
                continue
            for j in vertices:
                nd = dist[i][k] + dist[k][j]
                if nd < dist[i][j] - 1e-12:
                    dist[i][j] = nd
                    nxt[i][j] = nxt[i][k]
    return dist, nxt


def fw_path(nxt, u, v):
    path = [u]
    while u != v:
        u = nxt[u][v]
        path.append(u)
    return path


# ----------------------------------------------------------------------------
# 5. GHÉP CẶP ĐỈNH BẬC LẺ (bài toán người đưa thư Trung Hoa)
# ----------------------------------------------------------------------------
def all_perfect_matchings(items):
    """Liệt kê mọi cách ghép cặp hoàn hảo. 4 đỉnh -> 3 cách, 6 đỉnh -> 15 cách."""
    if not items:
        yield []
        return
    a = items[0]
    for i in range(1, len(items)):
        b = items[i]
        rest = items[1:i] + items[i + 1:]
        for m in all_perfect_matchings(rest):
            yield [(a, b)] + m


def chinese_postman(vertices, edges, odd, start):
    dist, nxt = floyd_warshall(vertices, edges)
    # đối chiếu Floyd-Warshall với Dijkstra
    for s in odd:
        dj = dijkstra(vertices, edges, s)
        for t in odd:
            assert abs(dj[t] - dist[s][t]) < 1e-9, "Dijkstra và Floyd-Warshall lệch nhau"
    options = []
    for m in all_perfect_matchings(list(odd)):
        cost = sum(dist[a][b] for a, b in m)
        options.append({"pairs": m, "cost": cost})
    best = min(options, key=lambda o: o["cost"])
    # nhân đôi các cạnh dọc đường đi ngắn nhất của từng cặp được ghép
    dup = []
    for a, b in best["pairs"]:
        p = fw_path(nxt, a, b)
        for x, y in zip(p, p[1:]):
            w = min(w for u, v, w in edges if {u, v} == {x, y})
            dup.append((x, y, w))
    new_edges = list(edges) + dup
    deg = degrees(vertices, new_edges)
    assert all(d % 2 == 0 for d in deg.values())
    rv, re_ = hierholzer(vertices, new_edges, start)
    return {
        "options": options, "best": best, "dup": dup,
        "edges_all": new_edges, "route_v": rv, "route_e": re_,
        "dist": dist, "nxt": nxt,
    }


# ----------------------------------------------------------------------------
# 6. VẼ HÌNH
# ----------------------------------------------------------------------------
def draw(nodes, edges, title, path, odd=(), dup=(), route_v=None, route_e=None):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (bỏ qua vẽ hình: chưa cài matplotlib)")
        return
    fig, ax = plt.subplots(figsize=(9, 6.2))
    dup_keys = {}
    for x, y, _ in dup:
        k = (min(x, y), max(x, y))
        dup_keys[k] = dup_keys.get(k, 0) + 1
    for u, v, w in edges:
        (_, x1, y1), (_, x2, y2) = nodes[u], nodes[v]
        k = (min(u, v), max(u, v))
        ax.plot([x1, x2], [y1, y2], color="#7a8896", lw=2, zorder=1)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.07, f"{w:g}", fontsize=7.5,
                color="#1f4e79", ha="center", zorder=3,
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85))
        if k in dup_keys:
            dx, dy = (y2 - y1) * 0.06, -(x2 - x1) * 0.06
            ax.plot([x1 + dx, x2 + dx], [y1 + dy, y2 + dy], color="#d62728",
                    lw=2, ls="--", zorder=2)
    for v, (name, x, y) in nodes.items():
        c = "#d62728" if v in odd else "#2e86c1"
        ax.scatter([x], [y], s=520, color=c, zorder=4, edgecolor="white", lw=1.5)
        ax.text(x, y, str(v), color="white", ha="center", va="center",
                fontsize=9, fontweight="bold", zorder=5)
    if route_v:
        for i in range(0, min(len(route_v) - 1, 0)):
            pass
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.margins(0.08)
    from matplotlib.lines import Line2D
    leg = [Line2D([0], [0], marker="o", color="w", mfc="#2e86c1", ms=11, label="Đỉnh bậc chẵn"),
           Line2D([0], [0], marker="o", color="w", mfc="#d62728", ms=11, label="Đỉnh bậc lẻ"),
           Line2D([0], [0], color="#7a8896", lw=2, label="Đoạn đường (số = km)")]
    if dup:
        leg.append(Line2D([0], [0], color="#d62728", lw=2, ls="--", label="Đoạn phải đi lại"))
    ax.legend(handles=leg, loc="lower center", ncol=4, fontsize=8.5,
              bbox_to_anchor=(0.5, -0.06), frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


# ----------------------------------------------------------------------------
# 7. CHƯƠNG TRÌNH CHÍNH
# ----------------------------------------------------------------------------
def write_route(path, edges_all, route_v, route_e):
    """Ghi lộ trình theo thứ tự từng cạnh. Lần đầu qua một đoạn = 'quet',
    lần thứ hai (đoạn bị nhân đôi) = 'di_lai'."""
    seen = set()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["buoc", "tu", "den", "chieu_dai_km", "loai"])
        for i, eid in enumerate(route_e):
            a, b = route_v[i], route_v[i + 1]
            key = (min(a, b), max(a, b))
            w.writerow([i + 1, a, b, edges_all[eid][2], "di_lai" if key in seen else "quet"])
            seen.add(key)


def fmt_route(route_v, limit=None):
    s = " → ".join(str(v) for v in route_v)
    return s


def run_scenario(name, nodes):
    vertices = sorted(nodes)
    edges = load_edges(os.path.join(BASE, "data", f"edges_{name}.csv"), nodes)
    total = sum(w for _, _, w in edges)
    deg = degrees(vertices, edges)
    kind, odd = check_euler(vertices, edges)
    # Định lý bắt tay: tổng bậc = 2|E| và số đỉnh bậc lẻ là số chẵn
    assert sum(deg.values()) == 2 * len(edges) and len(odd) % 2 == 0
    res = {"scenario": name, "V": len(vertices), "E": len(edges),
           "total_km": round(total, 1), "kind": kind, "odd": odd,
           "degrees": deg}
    print("=" * 70)
    print(f"KỊCH BẢN {name}: |V|={len(vertices)}, |E|={len(edges)}, "
          f"tổng chiều dài mạng = {total:.1f} km")
    print("Bậc các đỉnh:", {v: deg[v] for v in vertices})
    print("Đỉnh bậc lẻ :", odd, f"(có {len(odd)} đỉnh)")
    out = os.path.join(BASE, "out")

    if kind in ("CHU_TRINH", "DUONG_DI"):
        start = odd[0] if kind == "DUONG_DI" else vertices[0]
        rv, re_ = hierholzer(vertices, edges, start)
        ok = verify_route(edges, rv, re_)
        write_route(os.path.join(out, f"route_{name}.csv"), edges, rv, re_)
        print("Kết luận:", "có chu trình Euler" if kind == "CHU_TRINH"
              else "có đường đi Euler (không khép kín)")
        print(f"Hierholzer xuất phát từ {start}: ({len(re_)} cạnh, kiểm chứng = {ok})")
        print(fmt_route(rv))
        res.update({"start": start, "route": rv, "verified": ok,
                    "travel_km": round(total, 1), "extra_km": 0.0, "extra_pct": 0.0})
        draw(nodes, edges, f"Kịch bản {name}: mạng đường (đỉnh đỏ = bậc lẻ)",
             os.path.join(out, f"graph_{name}.png"), odd=odd)
    elif kind == "KHONG_TON_TAI":
        start = vertices[0]
        print("Kết luận: KHÔNG tồn tại đường đi/chu trình Euler -> dùng bài toán người đưa thư Trung Hoa")
        cp = chinese_postman(vertices, edges, odd, start)
        print(f"Số cách ghép cặp {len(odd)} đỉnh lẻ: {len(cp['options'])}")
        for i, o in enumerate(sorted(cp["options"], key=lambda o: o["cost"]), 1):
            tag = "  <== TỐI ƯU" if o is cp["best"] else ""
            pr = ", ".join(f"({a},{b})" for a, b in o["pairs"])
            print(f"  Cách {i:2d}: {pr:28s} chi phí = {o['cost']:.1f} km{tag}")
        extra = cp["best"]["cost"]
        dup_total = sum(w for _, _, w in cp["dup"])
        assert abs(dup_total - extra) < 1e-6
        rv, re_ = cp["route_v"], cp["route_e"]
        travel = sum(cp["edges_all"][e][2] for e in re_)
        ok = verify_route(cp["edges_all"], rv, re_)
        write_route(os.path.join(out, f"route_{name}.csv"), cp["edges_all"], rv, re_)
        print("Các đoạn đường phải đi lại:",
              [(a, b, w) for a, b, w in cp["dup"]])
        print(f"Chu trình xuất phát từ {start}: {len(re_)} cạnh, kiểm chứng = {ok}")
        print(fmt_route(rv))
        print(f"Tổng quãng đường thực tế = {travel:.1f} km; lý tưởng = {total:.1f} km; "
              f"đi lại thêm = {extra:.1f} km ({100*extra/total:.1f}%)")
        res.update({
            "start": start, "route": rv, "verified": ok,
            "travel_km": round(travel, 1), "extra_km": round(extra, 1),
            "extra_pct": round(100 * extra / total, 1),
            "n_matchings": len(cp["options"]),
            "options": [{"pairs": o["pairs"], "cost": round(o["cost"], 1)}
                        for o in sorted(cp["options"], key=lambda o: o["cost"])],
            "dup": [(a, b, w) for a, b, w in cp["dup"]],
            "pair_paths": {f"{a}-{b}": fw_path(cp["nxt"], a, b) for a, b in cp["best"]["pairs"]},
            "dist_odd": {f"{a}-{b}": round(cp["dist"][a][b], 1) for a in odd for b in odd if a < b},
        })
        draw(nodes, edges, f"Kịch bản {name}: đỉnh đỏ = bậc lẻ, nét đứt = đoạn phải đi lại",
             os.path.join(out, f"graph_{name}.png"), odd=odd, dup=cp["dup"])
    else:
        print("Đồ thị không liên thông - cần xử lý từng thành phần liên thông riêng")
    return res


def main():
    os.makedirs(os.path.join(BASE, "out"), exist_ok=True)
    nodes = load_nodes(os.path.join(BASE, "data", "nodes.csv"))
    results = [run_scenario(k, nodes) for k in ("A", "B", "C")]
    with open(os.path.join(BASE, "out", "results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1, default=str)
    print("\nĐã ghi out/results.json và các hình out/graph_*.png")


if __name__ == "__main__":
    sys.exit(main())
