"""기계재료 대표 응력-변형률 곡선 (대표값 기반 개략 곡선)."""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.transforms import Bbox

for f in fm.findSystemFonts():
    if "NotoSansCJK-Regular" in f or "NotoSansCJK-Bold" in f:
        fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

# name, E[GPa], σy, σu, εu(균일), εf(파단), 파단 직전 응력 저하율, color, dash, plateau(항복 연신)
MATS = [
    ("SUS304",       193, 255, 600, 0.49, 0.55, 0.10, "#257de0", "-",  0),
    ("SUS303",       193, 240, 620, 0.44, 0.50, 0.10, "#f47230", "--", 0),
    ("SM45C (N)",    205, 410, 660, 0.13, 0.23, 0.18, "#00b894", "-",  0.015),
    ("쾌삭황동 C3604", 97, 300, 430, 0.18, 0.25, 0.10, "#f2a600", "-.", 0),
    ("A6061-T6",      69, 275, 310, 0.08, 0.12, 0.06, "#ee7fac", "-",  0),
    ("A5052-H32",     70, 195, 230, 0.07, 0.12, 0.07, "#008a17", "--", 0),
    ("AZ31B-H24",     45, 215, 290, 0.13, 0.15, 0.03, "#6a4ce2", ":",  0),
    ("SPCC",         205, 210, 330, 0.25, 0.40, 0.12, "#ec4647", (0, (7, 2, 1.5, 2)), 0),
]
LFS = 11  # 라벨 글꼴(pt) — velog 본문 폭(약 768px)에서 읽히는 크기


# 곡선 다발 안쪽 항복점 라벨 위치 (데이터 좌표: ε %, σ MPa)
PIN_Y = {"SUS304": (0.3, 488), "쾌삭황동 C3604": (1.38, 500), "A6061-T6": (1.13, 263), "SUS303": (0.86, 120), "SM45C (N)": (0.66, 446)}
PIN_U = {"AZ31B-H24": (33, 252)}
PIN = {} if True else {
    "SM45C (N)": (1.05, 452),
    "SUS304": (0.36, 470),
    "쾌삭황동 C3604": (1.2, 386),
    "SUS303": (0.86, 252),
    "A6061-T6": (1.6, 266),
}


def curve(E_gpa, sy, su, eu, ef, drop, plateau):
    E = E_gpa * 1000.0
    pts = []
    if plateau:
        # 상·하항복점 + 뤼더스 연신 (탄소강 노멀라이징 특유)
        upper = sy * 1.04
        pts += [(0, 0), (upper / E, upper), (upper / E + 0.0008, sy)]
        e0 = upper / E + 0.0008
        for e in np.linspace(e0, e0 + plateau, 60)[1:]:
            pts.append((e, sy))
        ep_start = e0 + plateau - sy / E
        epu = eu - su / E
        for x in np.linspace(0, 1, 120)[1:]:
            s = sy + (su - sy) * (1 - (1 - x) ** 2.4)
            ep = ep_start + (epu - ep_start) * x
            pts.append((ep + s / E, s))
    else:
        epu = eu - su / E
        n = math.log(epu / 0.002) / math.log(su / sy)
        s0 = sy * 0.55  # 비례한도 근처부터 Ramberg-Osgood
        for s in np.linspace(0, su, 400):
            ep = 0.002 * (s / sy) ** n if s > 0 else 0
            pts.append((s / E + ep, s))
    for x in np.linspace(0, 1, 60)[1:]:
        pts.append((eu + (ef - eu) * x, su - su * drop * x ** 2.2))
    a = np.array(pts)
    # 긴 선분(탄성 직선 등)을 잘게 나눠 충돌 검사가 빠짐없이 되도록
    xs, ys = [a[0, 0]], [a[0, 1]]
    for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
        nseg = 1 + int(abs(y1 - y0) / 8) + int(abs(x1 - x0) / 0.0015)
        for t in np.linspace(0, 1, nseg + 1)[1:]:
            xs.append(x0 + (x1 - x0) * t); ys.append(y0 + (y1 - y0) * t)
    return np.array(xs) * 100, np.array(ys)  # % , MPa


def yield_point(E_gpa, sy, plateau):
    E = E_gpa * 1000.0
    if plateau:
        return (sy * 1.04 / E + 0.0008 + 0.002) * 100, sy
    return (sy / E + 0.002) * 100, sy


def seg_intersect(p1, p2, q1, q2):
    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = ccw(q1, q2, p1), ccw(q1, q2, p2)
    d3, d4 = ccw(p1, p2, q1), ccw(p1, p2, q2)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


def bbox_hits_poly(bb, poly):
    xs, ys = poly[:, 0], poly[:, 1]
    inside = (xs >= bb.x0) & (xs <= bb.x1) & (ys >= bb.y0) & (ys <= bb.y1)
    if inside.any():
        return True
    edges = [((bb.x0, bb.y0), (bb.x1, bb.y0)), ((bb.x1, bb.y0), (bb.x1, bb.y1)),
             ((bb.x1, bb.y1), (bb.x0, bb.y1)), ((bb.x0, bb.y1), (bb.x0, bb.y0))]
    # 박스를 지나가는 세그먼트 검사 (근방 점만)
    near = np.where((xs > bb.x0 - 60) & (xs < bb.x1 + 60) & (ys > bb.y0 - 60) & (ys < bb.y1 + 60))[0]
    for i in near:
        for j in (i - 1, i):
          if j < 0 or j + 1 >= len(poly):
            continue
          p1, p2 = poly[j], poly[j + 1]
          for e in edges:
            if seg_intersect(p1, p2, e[0], e[1]):
                return True
    return False


def seg_hits_box(a, b, bb):
    if (bb.x0 <= a[0] <= bb.x1 and bb.y0 <= a[1] <= bb.y1) or (bb.x0 <= b[0] <= bb.x1 and bb.y0 <= b[1] <= bb.y1):
        return True
    c = [(bb.x0, bb.y0), (bb.x1, bb.y0), (bb.x1, bb.y1), (bb.x0, bb.y1)]
    return any(seg_intersect(a, b, c[i], c[(i + 1) % 4]) for i in range(4))


def crossings(a, b, polys, skip_near=None):
    n = 0
    for pi, poly in enumerate(polys):
        xs, ys = poly[:, 0], poly[:, 1]
        lo_x, hi_x = min(a[0], b[0]) - 2, max(a[0], b[0]) + 2
        lo_y, hi_y = min(a[1], b[1]) - 2, max(a[1], b[1]) + 2
        idx = np.where((xs >= lo_x - 40) & (xs <= hi_x + 40) & (ys >= lo_y - 40) & (ys <= hi_y + 40))[0]
        for i in idx:
            if i + 1 >= len(poly):
                continue
            p1, p2 = poly[i], poly[i + 1]
            if skip_near is not None and np.hypot(*(p1 - skip_near)) < 6:
                continue
            if seg_intersect(a, b, p1, p2):
                n += 1
    return n


def place_labels(fig, ax, anchors, polys_disp, fixed_boxes):
    """anchors: list of dict(xy_data, text, color, ha?) -> 리드선 라벨을 겹침 없이 배치."""
    renderer = fig.canvas.get_renderer()
    axbb = ax.get_window_extent(renderer)
    placed = []
    results = []
    # 크기 측정
    for a in anchors:
        t = ax.text(0, 0, a["text"], fontsize=a.get("fs", LFS), linespacing=1.25)
        bb = t.get_window_extent(renderer)
        a["w"], a["h"] = bb.width + 8, bb.height + 6
        t.remove()
    order = sorted(range(len(anchors)), key=lambda i: (0 if "pos" in anchors[i] else 1, anchors[i].get("prio", 0)))
    for i in order:
        a = anchors[i]
        best = None
        if "pos" in a:
            c = ax.transData.transform(a["pos"])
            bb = Bbox.from_bounds(c[0] - a["w"] / 2, c[1] - a["h"] / 2, a["w"], a["h"])
            d = ax.transData.transform(a["xy"])
            ex = min(max(d[0], bb.x0), bb.x1); ey = min(max(d[1], bb.y0), bb.y1)
            end = np.array([ex, ey])
            start = d + (end - d) * (5 / max(np.hypot(*(end - d)), 1e-6))
            cr = crossings(start, end, polys_disp)
            warn = []
            if any(bbox_hits_poly(bb.padded(3), poly) for poly in polys_disp): warn.append("box-curve")
            if any(Bbox.intersection(bb.padded(4), p) is not None for p in placed + fixed_boxes): warn.append("box-box")
            if any(seg_hits_box(start, end, p.padded(2)) for p in placed): warn.append("leader-box")
            print(f"pinned {a['text']}: crossings={cr} {warn}")
            placed.append(bb)
            results.append(dict(i=i, bb=bb, line=(start, end), cr=cr))
            continue
        for xy in a.get("xys", [a["xy"]]):
          ax_disp = ax.transData.transform(xy)
          for r in range(26, 900, 8):
              for k in range(48):
                  ang = 2 * math.pi * k / 48
                  cx, cy = ax_disp[0] + r * math.cos(ang), ax_disp[1] + r * math.sin(ang)
                  x0, y0 = cx - a["w"] / 2, cy - a["h"] / 2
                  bb = Bbox.from_bounds(x0, y0, a["w"], a["h"])
                  if bb.x0 < axbb.x0 + 4 or bb.x1 > axbb.x1 - 4 or bb.y0 < axbb.y0 + 4 or bb.y1 > axbb.y1 - 4:
                      continue
                  if any(Bbox.intersection(bb.padded(4), p) is not None for p in placed + fixed_boxes):
                      continue
                  pad = bb.padded(3)
                  if any(bbox_hits_poly(pad, poly) for poly in polys_disp):
                      continue
                  # 리드선 끝점: 박스 경계에서 앵커 쪽
                  ex = min(max(ax_disp[0], bb.x0), bb.x1)
                  ey = min(max(ax_disp[1], bb.y0), bb.y1)
                  start = ax_disp + (np.array([ex, ey]) - ax_disp) * (5 / max(np.hypot(ex - ax_disp[0], ey - ax_disp[1]), 1e-6))
                  cr = crossings(start, np.array([ex, ey]), polys_disp)
                  # 이미 놓인 리드선과 교차
                  lc = sum(seg_intersect(start, np.array([ex, ey]), s, e) for s, e in [rr["line"] for rr in results])
                  # 리드선이 다른 라벨 박스를 지나가는지
                  end = np.array([ex, ey])
                  lb = sum(1 for p in placed if seg_hits_box(start, end, p.padded(2)))
                  lb += sum(1 for rr in results if seg_hits_box(rr["line"][0], rr["line"][1], bb.padded(3)))
                  cost = 2.2 * r + 450 * cr + (100000 * (lb + lc))
                  if best is None or cost < best[0]:
                      best = (cost, bb, (start, np.array([ex, ey])), cr)
              if best is not None and best[0] < 2.2 * r:
                  break
        assert best is not None, a["text"]
        placed.append(best[1])
        results.append(dict(i=i, bb=best[1], line=best[2], cr=best[3]))
    return results


def main(out_main, out_zoom):
    fig, ax = plt.subplots(figsize=(8.6, 7.6), dpi=240)
    fig.subplots_adjust(left=0.1, right=0.98, top=0.86, bottom=0.09)
    BRK, FR = 2.0, 0.40
    def fwd(x):
        x = np.asarray(x, float)
        return np.where(x <= BRK, x / BRK * FR, FR + (x - BRK) / (60 - BRK) * (1 - FR))
    def inv_(u):
        u = np.asarray(u, float)
        return np.where(u <= FR, u / FR * BRK, BRK + (u - FR) / (1 - FR) * (60 - BRK))
    ax.set_xscale("function", functions=(fwd, inv_))
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 760)
    ax.set_xticks([0, 0.5, 1, 1.5, 2, 10, 20, 30, 40, 50, 60])
    ax.set_xticklabels(["0", "0.5", "1", "1.5", "2", "10", "20", "30", "40", "50", "60"])
    ax.axvline(BRK, color=AXIS, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(BRK, 748, "← 0~2% 확대 | 2% 이후 압축 →", color=INK2, fontsize=10, va="top", ha="center",
            bbox=dict(fc="white", ec="none", pad=1))
    ax.set_yticks(range(0, 751, 100))
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=10)
    ax.set_xlabel("공칭 변형률 ε (%)", color=INK2, fontsize=12)
    ax.set_ylabel("공칭 응력 σ (MPa)", color=INK2, fontsize=12)
    ax.tick_params(labelsize=11)
    fig.text(0.1, 0.955, "기계재료 대표 응력-변형률 곡선 (상온 인장)", fontsize=17, color=INK, weight="bold")
    fig.text(0.1, 0.922, "●: 0.2% 항복강도 σy   ▲: 인장강도 σu   ×: 파단(연신율)", fontsize=11, color=INK2)
    fig.text(0.1, 0.895, "대표값 기반 개략 곡선 · 실측 시험 데이터 아님", fontsize=11, color=INK2)

    curves = []
    for name, E, sy, su, eu, ef, drop, col, ls, pl in MATS:
        x, y = curve(E, sy, su, eu, ef, drop, pl)
        ax.plot(x, y, color=col, lw=2.2, ls=ls, solid_capstyle="round", zorder=3)
        curves.append((x, y))
    from matplotlib.lines import Line2D
    handles = [Line2D([0], [0], color=m[7], lw=2.4, ls=m[8]) for m in MATS]
    leg = ax.legend(handles, [m[0] for m in MATS], loc="lower right", fontsize=LFS, frameon=True,
                    framealpha=1, edgecolor=GRID, ncol=2, handlelength=2.6, columnspacing=1.2,
                    borderpad=0.6, bbox_to_anchor=(0.995, 0.01))

    fig.canvas.draw()
    polys_disp = [ax.transData.transform(np.column_stack(c)) for c in curves]

    anchors = []
    for (name, E, sy, su, eu, ef, drop, col, ls, pl), (x, y) in zip(MATS, curves):
        yx, yy = yield_point(E, sy, pl)
        ux, uy = eu * 100, su
        fx, fy = x[-1], y[-1]
        ax.plot([yx], [yy], "o", ms=7, color=col, mec="white", mew=1.6, zorder=5)
        ax.plot([ux], [uy], "^", ms=8, color=col, mec="white", mew=1.6, zorder=5)
        ax.plot([fx], [fy], "x", ms=8, color=col, mew=2.2, zorder=5)
        ya = dict(xy=(yx, yy), text=f"σy {sy}", color=col, prio=-2 if name.startswith("SUS") else 0)
        if name in PIN_Y:
            ya["pos"] = PIN_Y[name]
        anchors.append(ya)
        ua = dict(xy=(ux, uy), text=f"{name}  σu {su} · 연신 {round(ef*100)}%", color=col,
                  prio=0 if ux < 30 else 1)
        if name in PIN_U:
            ua["pos"] = PIN_U[name]
        anchors.append(ua)

    # 마커도 피하도록 마커 박스를 고정 장애물로
    fixed = []
    for a in anchors:
        d = ax.transData.transform(a["xy"])
        fixed.append(Bbox.from_bounds(d[0] - 6, d[1] - 6, 12, 12))

    fixed.append(leg.get_window_extent(fig.canvas.get_renderer()).padded(6))
    res = place_labels(fig, ax, anchors, polys_disp, fixed)
    inv = ax.transData.inverted()
    total_cross = 0
    for r in res:
        a = anchors[r["i"]]
        bb = r["bb"]
        c = inv.transform(((bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2))
        s, e = inv.transform(r["line"][0]), inv.transform(r["line"][1])
        ax.plot([s[0], e[0]], [s[1], e[1]], color=a["color"], lw=0.9, zorder=4)
        ax.text(c[0], c[1], a["text"], ha="center", va="center", fontsize=LFS, color=INK, zorder=6,
                bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=a["color"], lw=1.0))
        total_cross += r["cr"]
    print("leader-curve crossings:", total_cross)
    for r1 in res:
        for r2 in res:
            if r1 is r2: continue
            if seg_hits_box(r1["line"][0], r1["line"][1], r2["bb"]):
                print("VIOLATION leader", anchors[r1["i"]]["text"], "-> box", anchors[r2["i"]]["text"])
        print("  ", anchors[r1["i"]]["text"], "cr", r1["cr"])
    fig.savefig(out_main, facecolor="white")
    plt.close(fig)

    # ---- 탄성 구간 확대 ----
    fig, ax = plt.subplots(figsize=(8.6, 6.6), dpi=240)
    fig.subplots_adjust(left=0.1, right=0.98, top=0.84, bottom=0.11)
    ax.set_xlim(0, 0.8)
    ax.set_ylim(0, 510)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=10)
    ax.set_xlabel("공칭 변형률 ε (%)", color=INK2, fontsize=12)
    ax.set_ylabel("공칭 응력 σ (MPa)", color=INK2, fontsize=12)
    ax.tick_params(labelsize=11)
    fig.text(0.1, 0.945, "탄성 구간 확대 — 기울기 = 탄성계수 E (강성)", fontsize=17, color=INK, weight="bold")
    fig.text(0.1, 0.9, "기울기가 낮을수록 같은 하중에서 더 많이 늘어난다 · ●: 0.2% 항복강도", fontsize=11, color=INK2)
    curves = []
    for name, E, sy, su, eu, ef, drop, col, ls, pl in MATS:
        x, y = curve(E, sy, su, eu, ef, drop, pl)
        m = x <= 0.82
        ax.plot(x[m], y[m], color=col, lw=2.2, ls=ls, zorder=3)
        curves.append((x[m], y[m]))
    fig.canvas.draw()
    polys_disp = [ax.transData.transform(np.column_stack(c)) for c in curves]
    anchors, fixed = [], []
    for (name, E, sy, su, eu, ef, drop, col, ls, pl), (x, y) in zip(MATS, curves):
        yx, yy = yield_point(E, sy, pl)
        if yx <= 0.8:
            ax.plot([yx], [yy], "o", ms=7, color=col, mec="white", mew=1.6, zorder=5)
            d = ax.transData.transform((yx, yy))
            fixed.append(Bbox.from_bounds(d[0] - 6, d[1] - 6, 12, 12))
        # 라벨 앵커: 탄성 직선 위 (σ = 0.6σy)
        group = {"SM45C (N)": "강재·SUS (SM45C·SPCC·SUS303·SUS304)  E 193~205 GPa",
                 "A6061-T6": "알루미늄 (A6061·A5052)  E 69~70 GPa",
                 "쾌삭황동 C3604": "쾌삭황동 C3604  E 97 GPa",
                 "AZ31B-H24": "마그네슘 AZ31B  E 45 GPa"}
        if name in group:
            xys = [(f * sy / (E * 10), f * sy) for f in (0.25, 0.35, 0.45, 0.55, 0.65)]
            anchors.append(dict(xy=xys[2], xys=xys, text=group[name], color=INK2 if name in ("SM45C (N)", "A6061-T6") else col))
    from matplotlib.lines import Line2D
    leg = ax.legend([Line2D([0], [0], color=m[7], lw=2.4, ls=m[8]) for m in MATS], [m[0] for m in MATS],
                    loc="lower right", fontsize=LFS - 1, ncol=2, framealpha=1, edgecolor=GRID, handlelength=2.4)
    fig.canvas.draw()
    fixed.append(leg.get_window_extent(fig.canvas.get_renderer()).padded(6))
    res = place_labels(fig, ax, anchors, polys_disp, fixed)
    inv = ax.transData.inverted()
    for r in res:
        a = anchors[r["i"]]
        bb = r["bb"]
        c = inv.transform(((bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2))
        s, e = inv.transform(r["line"][0]), inv.transform(r["line"][1])
        ax.plot([s[0], e[0]], [s[1], e[1]], color=a["color"], lw=0.9, zorder=4)
        ax.text(c[0], c[1], a["text"], ha="center", va="center", fontsize=LFS, color=INK, zorder=6,
                bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=a["color"], lw=1.0))
    fig.savefig(out_zoom, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    import sys
    main(sys.argv[1], sys.argv[2])
