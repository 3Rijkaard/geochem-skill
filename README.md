# geochem-skill

Qoder 地球化学绘图 skill：对话式生成 SCI 期刊风格的地球化学图件（英文标注，300 dpi PNG + PDF）。

## 图件类型

- 主量元素：TAS 岩石分类图（Le Bas et al. 1986 / Middlemost 1994）、Harker 图解
- 稀土/微量元素：球粒陨石标准化 REE 配分模式图、原始地幔标准化微量元素蛛网图
- 构造判别图：Pearce et al. 1984 花岗岩（Rb-Y+Nb、Rb-Yb+Ta、Y-Nb、Yb-Ta）、Pearce & Cann 1973（Zr-Ti）、Pearce & Gale 1977（Zr/Y-Ti/Y）
- 同位素：Sr-Nd 图解（支持 εNd 与初始 Sr 校正）、Pb-Pb 图解（含 NHRL）

## 结构

- `SKILL.md` — skill 定义与工作流
- `references/` — 标准化值、判别图边界（含出处溯源）、出图规范
- `scripts/` — 绘图模板（可独立运行，也是 AI 对话出图的参照）
- `data/demo.xlsx` — 演示数据

## 在 Qoder 中使用

将本仓库安装到 Qoder 个人技能目录（`~/.qoder-cn/skills/geochem-skill/`），重启会话或 `/skills reload` 后在对话中说"帮我画 TAS 图"并给出 Excel 路径。

## 独立运行脚本

```bash
python -m venv .venv
.venv/Scripts/python -m pip install pandas openpyxl matplotlib numpy
.venv/Scripts/python scripts/plot_major.py data/demo.xlsx --output output
```

## 数据约定

Excel 每行一个样品，列名为标准符号：主量 `SiO2 TiO2 Al2O3 Fe2O3T MnO MgO CaO Na2O K2O P2O5`（wt.%）；微量 `La Ce ... Lu Y Cs Rb Ba Th U Nb Ta K Pb Sr P Zr Hf Ti`（ppm）；同位素 `87Sr/86Sr 143Nd/144Nd 206Pb/204Pb 207Pb/204Pb`（比值）。

## 许可

MIT
