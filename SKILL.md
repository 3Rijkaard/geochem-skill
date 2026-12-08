---
name: geochem-skill
description: 地球化学数据绘图。当用户需要绘制 TAS 岩石分类图、Harker 图解、球粒陨石标准化稀土配分模式图、原始地幔标准化微量元素蛛网图、Pearce 构造判别图（Rb-Y+Nb、Rb-Yb+Ta、Y-Nb、Yb-Ta、Zr-Ti、Zr/Y-Ti/Y）、Sr-Nd 或 Pb-Pb 同位素图解，或提供 Excel（.xlsx）格式的主量/微量/同位素数据要求出图时使用。Use for geochemistry plotting: TAS, Harker, REE patterns, spider diagrams, Pearce discrimination diagrams, and Sr-Nd/Pb isotope diagrams from Excel data.
---

# 地球化学绘图

为用户的 Excel 地球化学数据（主量 wt.%、微量 ppm、同位素比值）生成 SCI 期刊风格图件：英文标注，serif 字体，300 dpi PNG + PDF 双格式。

## 工作流程

1. 确认数据文件路径，用 pandas 读取 Excel（`pd.read_excel`，注意 sheet 名），打印：形状、全部列名、缺失值统计、样品数。
2. 与用户确认列名映射（标准列名见下），如有缺失或别名列先与用户确认如何处理，不擅自改名。
3. 询问并确认：图件类型、样品分组列（默认 `Group`）、标准化基准（REE 图默认 Sun & McDonough 1989 CI）、同位素图是否需要年龄校正（需 `Sm Nd Rb Sr` 列与年龄列）。
4. 参照 `scripts/` 中的模板编写绘图代码。优先直接运行模板脚本（如 `plot_major.py <excel>`）；需要定制时复制模板函数到工作脚本再改，保留其 rcParams、坐标轴与导出逻辑。
5. 生成预览图后展示给用户；用户确认后再导出最终 PNG（300 dpi）+ PDF。
6. 命名与存放：`<图类型>_<数据文件名>.png/.pdf`，默认放数据文件旁的 `output/` 目录。

## Python 环境

- 统一使用 `D:\geochem-skill\.venv\Scripts\python.exe`（Windows）。
- 若该环境不存在，用系统 Python 创建 venv 并安装：`python -m pip install pandas openpyxl matplotlib numpy`。
- 缺包时先安装再运行，不要用其他解释器。

## 数据约定

- 每行一个样品；主量列：`SiO2 TiO2 Al2O3 Fe2O3T MnO MgO CaO Na2O K2O P2O5`（wt.%）；微量列用元素符号（ppm）：`La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Y Cs Rb Ba Th U Nb Ta K Pb Sr P Zr Hf Ti`；同位素列：`87Sr/86Sr 143Nd/144Nd 206Pb/204Pb 207Pb/204Pb`。
- TAS 图必须将主量氧化物做无水归一化到 100% 后再投点（模板默认已做）。
- REE/蛛网图：缺失元素跳过不插值；y 轴 log；图注注明标准化基准。

## 图件类型速查

| 用户意图 | 模板 | 关键参数 |
|---|---|---|
| TAS 分类图 | `scripts/plot_major.py` | `--model lebas`（默认，火山岩）/`middlemost`（深成岩） |
| Harker 图解 | `scripts/plot_major.py` | 自动输出 9 个子图 |
| REE 配分模式图 | `scripts/plot_trace.py --diagram ree` | `--norm sun89/ms95/boynton` |
| 微量元素蛛网图 | `scripts/plot_trace.py --diagram spider` | PM 标准化固定为 Sun & McDonough 1989 |
| Pearce 花岗岩判别图 | `scripts/plot_discrimination.py` | `--diagram rb_ynb/rb_ybta/y_nb/yb_ta` |
| 玄武岩判别图 | `scripts/plot_discrimination.py` | `--diagram zr_ti`（Pearce & Cann 1973）、`zr_ytiy`（Pearce & Gale 1977） |
| Sr-Nd 图解 | `scripts/plot_isotope.py --diagram srnd` | `--age-col` 触发 εNd/初始 Sr 校正 |
| Pb-Pb 图解 | `scripts/plot_isotope.py --diagram pbpb` | 自动绘制 NHRL |

判别图常被误称 "Pearce 1996"，正确出处为 Pearce et al. (1984)（花岗岩）；边界坐标与溯源见 `references/diagram-fields.md`。

## 出图规范

- 遵循 `references/style-guide.md`：serif 字体（Times New Roman → STIXGeneral 回退）、英文标注、单位注明（wt.% / ppm / 比值）、图例无边框、符号按分组着色。
- 所有模板统一 `import geochem_style`（与模板同目录）后调用 `apply_style()` 与 `save_figure(fig, name, outdir, base)`。
- 数据点颜色按 tab10 循环、符号 o/s/^/D/v 循环；多于 10 组提醒用户精简分组。

## Resources

- `references/normalization.md` — 标准化值与同位素常数、换算公式（写同位素/REE 图前必读）
- `references/diagram-fields.md` — 判别图边界坐标与文献出处（画判别图前必读）
- `references/style-guide.md` — 出图排版规范
- `scripts/` — 4 个绘图模板 + 共享风格模块（可直接运行，也可作改编蓝本）
- `data/demo.xlsx` — 演示数据（12 样品 2 分组），用于自检模板
