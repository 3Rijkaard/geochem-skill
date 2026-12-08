# 标准化值与同位素常数

## 球粒陨石 CI 标准化值（ppm）

| 元素 | Sun & McDonough (1989) | McDonough & Sun (1995) | Boynton (1984) |
|---|---|---|---|
| La | 0.237 | 0.237 | 0.310 |
| Ce | 0.612 | 0.613 | 0.808 |
| Pr | 0.095 | 0.0928 | 0.122 |
| Nd | 0.467 | 0.457 | 0.600 |
| Sm | 0.153 | 0.148 | 0.195 |
| Eu | 0.058 | 0.0563 | 0.0735 |
| Gd | 0.2055 | 0.199 | 0.259 |
| Tb | 0.0374 | 0.0361 | 0.0474 |
| Dy | 0.254 | 0.246 | 0.322 |
| Ho | 0.0566 | 0.0546 | 0.0718 |
| Er | 0.1655 | 0.160 | 0.210 |
| Tm | 0.0255 | 0.0247 | 0.0324 |
| Yb | 0.170 | 0.161 | 0.209 |
| Lu | 0.0254 | 0.0246 | 0.0322 |
| Y | 1.57 | 1.57 | — |

出处：Sun & McDonough (1989) 与 McDonough & Sun (1995) 数值取自 pyrolite 0.3.9 内置数据（`CH_SunMcDonough1989.csv`、`CH_McDonoughSun1995.csv`，后者原文件为 ppb 已换算为 ppm）；Boynton (1984) 为文献通用值。默认使用 Sun & McDonough (1989)。

## 原始地幔 PM 标准化值（ppm，Sun & McDonough 1989，pyrolite 内置 verbatim）

| 元素 | 值 | 元素 | 值 |
|---|---|---|---|
| Cs | 0.032 | La | 0.687 |
| Rb | 0.635 | Ce | 1.775 |
| Ba | 6.989 | Pb | 0.185 |
| Th | 0.085 | Pr | 0.276 |
| U | 0.021 | Sr | 21.1 |
| Nb | 0.713 | P | 95 |
| Ta | 0.041 | Nd | 1.354 |
| K | 250 | Zr | 11.2 |
| Hf | 0.309 | Sm | 0.444 |
| Eu | 0.168 | Ti | 1300 |
| Gd | 0.596 | Tb | 0.108 |
| Dy | 0.737 | Y | 4.55 |
| Ho | 0.164 | Er | 0.480 |
| Tm | 0.074 | Yb | 0.493 |
| Lu | 0.074 | | |

## 蛛网图元素顺序（按不相容性递减）

`Cs Rb Ba Th U Nb Ta K La Ce Pb Pr Sr P Nd Zr Hf Sm Eu Ti Dy Y Ho Er Tm Yb Lu`

## 同位素常数

| 常数 | 值 |
|---|---|
| λ(¹⁴⁷Sm) | 6.54 × 10⁻¹² yr⁻¹ |
| λ(⁸⁷Rb) | 1.42 × 10⁻¹¹ yr⁻¹ |
| CHUR ¹⁴³Nd/¹⁴⁴Nd | 0.512638 |
| CHUR ¹⁴⁷Sm/¹⁴⁴Nd | 0.1967 |
| DM ¹⁴³Nd/¹⁴⁴Nd | 0.51315 |
| DM ¹⁴⁷Sm/¹⁴⁴Nd | 0.2137 |
| UR ⁸⁷Sr/⁸⁶Sr | 0.7045 |

## 换算公式

- ¹⁴⁷Sm/¹⁴⁴Nd = 0.6046 × (Sm/Nd)（ppm 比值；文献系数 0.6042–0.6049，此处取 0.6046）
- ⁸⁷Rb/⁸⁶Sr = 2.8936 × (Rb/Sr)（ppm 比值）
- εNd(t) = [(¹⁴³Nd/¹⁴⁴Nd)ₛₐₘₚₗₑ(t) / (¹⁴³Nd/¹⁴⁴Nd)CHUR(t) − 1] × 10⁴
- (¹⁴³Nd/¹⁴⁴Nd)CHUR(t) = 0.512638 − 0.1967 × (e^(λ_Sm·t) − 1)，t 为年龄（yr）
- (⁸⁷Sr/⁸⁶Sr)ᵢ = (⁸⁷Sr/⁸⁶Sr)ₘ − ⁸⁷Rb/⁸⁶Sr × (e^(λ_Rb·t) − 1)
- NHRL（Hart 1984）：²⁰⁷Pb/²⁰⁴Pb = 0.1084 × ²⁰⁶Pb/²⁰⁴Pb + 13.491

## 文献

- Sun, S.-s., McDonough, W.F., 1989. Chemical and isotopic systematics of oceanic basalts: implications for mantle composition and processes. Geol. Soc. London Spec. Publ. 42, 313–345.
- McDonough, W.F., Sun, S.-s., 1995. The composition of the Earth. Chem. Geol. 120, 223–253.
- Boynton, W.V., 1984. Cosmochemistry of the rare earth elements: meteorite studies. Dev. Geochem. 2, 63–114.
- Hart, S.R., 1984. A large-scale isotope anomaly in the Southern Hemisphere mantle. Nature 309, 753–757.
