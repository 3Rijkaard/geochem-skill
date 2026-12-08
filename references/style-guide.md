# 出图规范（SCI 期刊风格）

## 全局 rcParams（scripts/geochem_style.py 已实现，AI 改编代码时必须沿用）

- font.family = serif；候选顺序 Times New Roman → STIXGeneral → DejaVu Serif
- mathtext.fontset = stix
- 坐标轴标签字号 10 pt，刻度 9 pt，图例 8 pt，线宽 0.8
- savefig.dpi = 300，bbox_inches = tight

## 坐标轴与标注

- 英文标注；氧化物 wt.%，微量元素 ppm，比值无量纲
- 上标用 LaTeX 式写法：`SiO$_2$ (wt.%)`、`$^{87}$Sr/$^{86}$Sr`
- REE/蛛网图 y 轴 log 刻度，标注 "Sample / Chondrite" 或 "Sample / Primitive Mantle"
- 判别图按各自约定用 log-log 或线性（见 diagram-fields.md）
- 图例放图内空白处，不加边框（legend.frameon=False）

## 样品符号

- 按分组列（默认 `Group`）自动分配颜色与符号；颜色顺序 tab10，符号循环 o s ^ D v
- 图例显示分组名；分组多于 10 时提醒用户精简
- 若数据有 `Symbol` 列则优先使用该列自定义符号

## 导出

- 同时导出 300 dpi PNG 与 PDF（矢量）
- 命名：`<图类型>_<数据文件名>.png/.pdf`，例如 `TAS_demo.png`、`REE_demo.pdf`
- 默认输出目录 `output/`（gitignored）

## 常见坑

- TAS 图必须先做无水归一化（主量氧化物重算到 100%），否则边界不可比
- REE/蛛网图缺元素时跳过该元素，不插值
- 标准化基准要在图注/图例注明（如 "Normalized to CI chondrite (Sun & McDonough, 1989)"）
- Fe 全铁列名支持 Fe2O3T / FeOT / FeO*，Harker 图中按 Fe2O3T 处理
