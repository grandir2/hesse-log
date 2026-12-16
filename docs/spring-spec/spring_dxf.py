# 압축 코일 스프링 도면 DXF 생성 (스프링 설계 지침서 부록 A)
# pip install ezdxf  /  치수 단위 mm, 1:1로 그린다 (출력 축척은 CAD에서 지정)
import ezdxf
from ezdxf.enums import TextEntityAlignment

S = dict(  # ← 권장안 값으로 바꾼다
    d=0.70, d_tol="±0.02", OD=8.40, OD_tol="±0.30", L0=19.5, L0_tol="±0.5",
    Nt=12.0, end="closed",  # closed / open
    spec=[  # 시방서 표 (도면+시방서 모드: 선경·외경·자유장은 "-")
        ("항목", "규격", "공차"), ("스프링 종류", "압축 코일 스프링", ""),
        ("재질", "SUS304-WPB", ""), ("선경", "-", "-"), ("외경", "-", "-"),
        ("평균경", "7.70 mm", "참고"), ("자유장", "-", "-"),
        ("전체 코일수", "12.0 turns", "±0.25"), ("유효 코일수", "10.0 turns", "참고"),
        ("스프링 상수", "약 46.3 gf/mm (0.454 N/mm)", "참고"), ("고체장", "Max. 9.54 mm", ""),
        ("끝단 형식", "Closed / Non-ground", ""), ("권방향", "임의", ""), ("표면 처리", "세척/탈지", ""),
    ],
    file="spring.dxf",
)

doc = ezdxf.new("R2010", setup=True)
doc.styles.add("KOR", font="malgun.ttf")          # 한글 글꼴 (없으면 CAD에서 대체 글꼴 지정)
doc.dimstyles.get("Standard").dxf.dimtxsty = "KOR"
for name, color, lt in [("OUTLINE", 7, "CONTINUOUS"), ("CENTER", 1, "CENTER"), ("DIM", 3, "CONTINUOUS"), ("TEXT", 4, "CONTINUOUS")]:
    doc.layers.add(name, color=color, linetype=lt)
m = doc.modelspace()
d, OD, L0, Nt = S["d"], S["OD"], S["L0"], S["Nt"]
r = OD / 2
h = max(OD, L0) / 40                                   # 문자 높이 (도면 크기 비례)
dim = dict(dimstyle="Standard", override={"dimtxt": h, "dimasz": h * 0.8, "dimexo": h * 0.3, "dimexe": h * 0.5, "dimgap": h * 0.3}, dxfattribs={"layer": "DIM"})
O = dict(layer="OUTLINE")

# 측면도: 외형선 + 코일(앞면 선)
m.add_line((-r, 0), (-r, L0), dxfattribs=O); m.add_line((r, 0), (r, L0), dxfattribs=O)
n_close = 1.0 if S["end"] == "closed" else 0.0         # 양 끝 각 1권 밀착
n_act = Nt - 2 * n_close
pitch = (L0 - (2 * n_close + 1) * d) / max(n_act, 1)
ys = [d / 2 + i * d for i in range(int(n_close) + 1)]  # 아래 밀착권
y = ys[-1]
for _ in range(int(round(n_act))):
    y += pitch; ys.append(y)
ys += [L0 - d / 2 - i * d for i in reversed(range(int(n_close)))]
for y0 in ys:                                          # 코일 한 권 = 기울어진 선 (반 피치)
    m.add_line((-r, y0 - d / 2), (r, min(y0 + d / 2, L0)), dxfattribs=O)
m.add_line((0, -h * 2), (0, L0 + h * 2), dxfattribs={"layer": "CENTER"})
m.add_linear_dim(base=(-r - h * 4, 0), p1=(-r, 0), p2=(-r, L0), angle=90, text=f"자유장 {L0:g} {S['L0_tol']}", **dim).render()
m.add_linear_dim(base=(r + h * 6, 0), p1=(r, L0 - d), p2=(r, L0), angle=90, text=f"선경 {d:.2f} {S['d_tol']}", **dim).render()

# 정면도: 외경·내경 원 + 외경 치수
cy = -OD - h * 6
m.add_circle((0, cy), r, dxfattribs=O); m.add_circle((0, cy), r - d, dxfattribs=O)
m.add_line((-r - h * 2, cy), (r + h * 2, cy), dxfattribs={"layer": "CENTER"})
m.add_line((0, cy - r - h * 2), (0, cy + r + h * 2), dxfattribs={"layer": "CENTER"})
m.add_linear_dim(base=(0, cy - r - h * 4), p1=(-r, cy), p2=(r, cy), text=f"외경 {OD:.2f} {S['OD_tol']}", **dim).render()

# 시방서 표 (도면 오른쪽)
x0, y0, rh = r + h * 14, L0 + h * 2, h * 2.2
cw = [h * 9, h * 21, h * 5]
rows = S["spec"]
T = dict(layer="TEXT", style="KOR", height=h)
for i, row in enumerate(rows):
    yy = y0 - i * rh
    m.add_line((x0, yy), (x0 + sum(cw), yy), dxfattribs={"layer": "TEXT"})
    xx = x0
    for c, txt in zip(cw, row):
        if txt:
            m.add_text(txt, dxfattribs=T).set_placement((xx + h * 0.5, yy - rh / 2), align=TextEntityAlignment.MIDDLE_LEFT)
        xx += c
yb = y0 - len(rows) * rh
m.add_line((x0, yb), (x0 + sum(cw), yb), dxfattribs={"layer": "TEXT"})
xx = x0
for c in [0] + cw:
    xx += c; m.add_line((xx, y0), (xx, yb), dxfattribs={"layer": "TEXT"})

doc.saveas(S["file"])
print("saved", S["file"])
