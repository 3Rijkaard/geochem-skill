# 判别图边界坐标与出处

所有坐标来自公开软件包的已核实数据，禁止凭记忆修改。

## TAS 岩石分类图

来源：pyrolite 0.3.9（`pyrolite/data/models/TAS/config_lemaitre.json` = Le Bas 变体；`config.json` = Middlemost 1994 变体），pyrolite 引用 Le Bas et al. (1992) 与 Middlemost (1994)。

坐标单位为 (SiO₂ wt.%, Na₂O+K₂O wt.%)，样品需先做无水归一化到 100%。

### Le Bas 变体（火山岩名/深成岩名）

| 字段 | 名称 | 多边形顶点 |
|---|---|---|
| Ba | Alkalic Basalt / Alkalic Gabbro | (45,5) (52,5) (45,2) |
| Bs | Subalkalic Basalt / Subalkalic Gabbro | (45,2) (52,5) (52,0) (45,0) |
| F | Foidite / Foidolite | (35,9) (37,14) (52.5,18) (52.5,14) (48.4,11.5) (45,9.4) (41,7) (41,3) (37,3) |
| Pc | Picrite / Peridotgabbro | (41,3) (45,3) (45,2) (45,0) (41,0) |
| B | Basalt（= Ba ∪ Bs） | (45,0) (45,5) (52,5) (52,0) |
| O1 | Basaltic Andesite / Gabbroic Diorite | (52,0) (52,5) (57,5.9) (57,0) |
| O2 | Andesite / Diorite | (57,0) (57,5.9) (63,7) (63,0) |
| O3 | Dacite / Granodiorite | (63,0) (63,7) (69,8) (77.3,0) |
| S1 | Trachybasalt / Monzogabbro | (45,5) (49.4,7.3) (52,5) |
| S2 | Basaltic Trachyandesite / Monzodiorite | (49.4,7.3) (53,9.3) (57,5.9) (52,5) |
| S3 | Trachyandesite / Monzonite | (53,9.3) (57.6,11.7) (61,8.6) (63,7) (57,5.9) |
| T1 | Trachyte / Syenite | (57.6,11.7) (61,13.5) (63,16.2) (69,13) (61,8.6) |
| T2 | Trachydacite / Quartz Monzonite | (61,8.6) (69,13) (69,8) (63,7) |
| U1 | Tephrite / Foid Gabbro | (41,3) (41,7) (45,9.4) (49.4,7.3) (45,5) (45,3) |
| U2 | Phonotephrite / Foid Monzodiorite | (45,9.4) (48.4,11.5) (53,9.3) (49.4,7.3) |
| U3 | Tephriphonolite / Foid Monzosyenite | (48.4,11.5) (52.5,14) (57.6,11.7) (53,9.3) |
| Ph | Phonolite / Foid Syenite | (52.5,14) (52.5,18) (57,18) (63,16.2) (61,13.5) (57.6,11.7) |
| R | Rhyolite / Granite | (69,8) (69,13) (85.9,6.8) (87.5,4.7) (77.3,0) |

Middlemost 1994 变体仅 R/T1/T2 三字段不同：R = (69,8) (71.8,13.5) (85.9,6.8) (87.5,4.7) (77.3,0)；T1 = (57.6,11.7) (61,13.5) (63,16.2) (71.8,13.5) (61,8.6)；T2 = (61,8.6) (71.8,13.5) (69,8) (63,7)。

## Pearce et al. (1984) 花岗岩判别图

来源：GeoPyTool（github.com/GeoPyTool/GeoPyTool，`geopytool/Pearce.py`）对原图（Pearce, Harris & Tindle, 1984, J. Petrol. 25, 956–983）的数字化。坐标为线性 ppm，图用 log-log 轴。常被误称"Pearce 1996 判别图"，正确出处为 Pearce et al. (1984)；Pearce (1996) 为玄武岩判别图综述。

### Rb vs Y+Nb（x=Y+Nb, y=Rb, ppm）

边界线段：
- syn-COLG/VAG: (2,80)→(55,300)
- VAG/WPG: (55,300)→(400,2000)
- VAG/ORG: (55,300)→(51.5,8)
- ORG/syn-COLG: (51.5,8)→(50,1)
- WPG/ORG: (51.5,8)→(2000,400)

场多边形（用于填充色）：syn-COLG: (2,80)(55,300)(400,2000)(2,2000)；WPG: (400,2000)(55,300)(51.5,8)(2000,400)(2000,2000)；VAG: (2,80)(55,300)(51.5,8)(50,1)(2,1)；ORG: (50,1)(51.5,8)(2000,400)(2000,1)。
场标签（log10 坐标）：syn-COLG (1,3)、VAG (1,1)、WPG (2.4,2.4)、ORG (3,1)。

### Rb vs Yb+Ta（x=Yb+Ta, y=Rb, ppm）

边界线段：
- syn-COLG/VAG: (0.5,140)→(6,200)
- VAG/WPG: (6,200)→(50,2000)
- VAG/ORG: (6,200)→(6,8)
- ORG/syn-COLG: (6,8)→(6,1)
- WPG/ORG: (6,8)→(200,400)

场多边形：syn-COLG: (0.5,140)(6,200)(50,2000)(0.5,2000)；WPG: (50,2000)(6,200)(6,8)(200,400)(200,2000)；VAG: (0.5,140)(6,200)(6,8)(6,1)(0.5,1)；ORG: (6,1)(6,8)(200,400)(200,1)。
场标签（log10）：syn-COLG (0.5,3)、VAG (0.5,1)、WPG (1.5,2.4)、ORG (2,1)。

### Y vs Nb（x=Y, y=Nb, ppm）

边界线段：
- WPG/ORG: (1,2000)→(50,10)
- VAG+syn-COLG/ORG: (40,1)→(50,10)
- WPG/(VAG+syn-COLG): (50,10)→(1000,100)
- syn-COLG/VAG 内分界: (25,25)→(1000,400)

场多边形：WPG: (1,2000)(25,25)(1000,400)(1000,2000)；ORG: (1000,400)(25,25)(50,10)(1000,100)；VAG_or_syn-COLG: (40,1)(50,10)(1000,100)(1000,1)。
场标签（log10）：syn-COLG (0.5,1.5)、VAG (0.5,2)、WPG (2,2)、ORG (2.2,0.5)。

### Yb vs Ta（x=Yb, y=Ta, ppm）

边界线段：
- syn-COLG/WPG: (0.55,20)→(3,2)
- syn-COLG/VAG: (0.1,0.35)→(3,2)
- VAG/WPG: (3,2)→(5,1)
- VAG/ORG: (5,0.05)→(5,1)
- WPG/ORG: (5,1)→(100,7)
- WPG2/syn-COLG: (3,2)→(100,20)

场多边形：syn-COLG: (0.55,20)(3,2)(0.1,0.35)(0.1,20)；WPG1: (0.55,20)(3,2)(100,20)；VAG: (0.1,0.35)(3,2)(5,1)(5,0.05)(0.1,0.05)；WPG2: (100,20)(3,2)(5,1)(100,7)；ORG: (5,0.05)(5,1)(100,7)(100,0.05)。
场标签（log10）：syn-COLG (-0.5,0.1)、VAG (-0.5,-1)、WPG (0.7,1)、ORG (1.5,0)。

## Pearce & Cann (1973) Zr-Ti 判别图（玄武岩）

来源：BIRDS 项目（github.com/DarioTorresSanchez/BIRDS，`birds/diagrams/templates/tectonic_bivariate.py`），边界采用 Vermeesch (2006a) 对原图做线性判别分析（LDA）得到的锚点（Vermeesch 2006 表 6），坐标空间为对数比 alr：a = ln(Zr/(10⁶−Zr−Ti))，b = ln(Ti/(10⁶−Zr−Ti))（Zr、Ti 为 ppm）：

- 上界（OIB/MORB）：(-13.0, -4.28) → (-7.0, -4.45)
- 下界（MORB/IAB）：(-13.0, -5.36) → (-7.0, -4.72)

转换回 ppm：Zr = 10⁶·eᵃ/(1+eᵃ+eᵇ)，Ti = 10⁶·eᵇ/(1+eᵃ+eᵇ)。画图时沿线段在 t∈[-0.6, 1.6] 采样 200 点再转换（BIRDS 做法）。坐标轴 log-log，x 范围 10–1000 ppm Zr，y 范围 500–30000 ppm Ti。场标签：OIB（上界上方）、MORB（两界之间）、IAB（下界下方）。

## Pearce & Gale (1977) Zr/Y-Ti/Y 判别图（玄武岩）

来源：BIRDS 项目，边界坐标 (Ti/Y, Zr/Y) = (513, 0) → (313, 7.5)，出自 Rollinson & Pease (2021) 图 5.2a 图注印刷坐标并经 BIRDS 对原图测量核实。轴范围 x: 0–1200 Ti/Y，y: 0–18 Zr/Y（线性轴）。左侧（低 Ti/Y）= 板块边缘玄武岩（>90%，Verma 2010 复评），右侧 = 板内玄武岩（>89%）。边界不向 Zr/Y > 7.5 外推。

## 文献

- Le Bas, M.J., Le Maitre, R.W., Streckeisen, A., Zanettin, B., 1986. A chemical classification of volcanic rocks based on the total alkali-silica diagram. J. Petrol. 27, 745–750.
- Le Bas, M.J., Le Maitre, R.W., Woolley, A.R., 1992. The construction of the Total Alkali-Silica chemical classification of volcanic rocks. Mineral. Petrol. 46, 1–22.
- Middlemost, E.A.K., 1994. Naming materials in the magma/igneous rock system. Earth-Sci. Rev. 37, 215–224.
- Pearce, J.A., Harris, N.B.W., Tindle, A.G., 1984. Trace element discrimination diagrams for the tectonic interpretation of granitic rocks. J. Petrol. 25, 956–983.
- Pearce, J.A., Cann, J.R., 1973. Tectonic setting of basic volcanic rocks determined using trace element analysis. Earth Planet. Sci. Lett. 19, 290–300.
- Pearce, J.A., Gale, G.H., 1977. Identification of ore-deposition environment from trace-element geochemistry of associated igneous host rocks. Geol. Soc. London Spec. Publ. 7, 14–24.
- Vermeesch, P., 2006. Tectonic discrimination diagrams revisited. Geochem. Geophys. Geosyst. 7, Q06017.
- Rollinson, H., Pease, V., 2021. Using Geochemical Data, 2nd ed. Cambridge University Press.
- Verma, S.P., 2010. Statistical evaluation of bivariate, ternary and discriminant model tectonomagmatic discrimination diagrams. Turk. J. Earth Sci. 19, 185–238.
