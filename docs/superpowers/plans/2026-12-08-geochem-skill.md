# geochem-skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 创建 Qoder skill `geochem-skill`（对话式地球化学绘图：TAS/Harker、REE/蛛网图、Pearce 判别图、Sr-Nd/Pb 同位素图），托管到公开 GitHub 仓库，并在本机 Qoder 安装可用。

**Architecture:** 标准 Qoder skill 包：SKILL.md 定义触发与工作流；references/ 存放标准化值、判别图边界、出图规范（按需加载）；scripts/ 存放 4 个可直接运行、也可供 AI 改编的绘图模板；data/demo.xlsx 为验证数据。绘图栈为 matplotlib + pandas + openpyxl（不用 pyrolite 运行时，仅提取其数据）。

**Tech Stack:** Python 3.12 venv、pandas、openpyxl、matplotlib、numpy；git + gh CLI（代理 127.0.0.1:7897）

**Spec:** `docs/superpowers/specs/2026-12-08-geochem-skill-design.md`

## Global Constraints

- 图件英文标注；每图同时导出 300 dpi PNG + PDF；命名 `<图类型>_<数据文件名>.<ext>`
- Python 环境统一为 `D:\geochem-skill\.venv\Scripts\python.exe`（由 `C:\Program Files\Python312\python.exe` 创建）
- 所有判别图边界与标准化数据必须使用本计划内嵌的坐标/数值（已从 pyrolite 0.3.9、GeoPyTool、BIRDS(Vermeesch 2006) 提取并交叉核对）；禁止凭记忆改写任何科学数值
- GitHub 相关 git/gh 命令必须配置代理 `http://127.0.0.1:7897`（本机直连 GitHub 失败）
- SKILL.md：`name` 为连字符小写 `geochem-skill`；`description` 单行且 ≤1024 字符；正文 <500 行；不使用 emoji
- 仓库公开；LICENSE 为 MIT；git 身份：邮箱 `2478998940@qq.com`，用户名待用户提供（Task 1 获取）
- 设计偏差（已在数据收集阶段确认，需在交付说明中向用户点明）：原设计中的"Pearce & Norry 1979 Zr-Ti、Zr/Y-Zr"改为——Zr-Ti 图正确出处为 **Pearce & Cann 1973**（边界用 Vermeesch 2006 LDA 锚点），Zr/Y-Zr 因无可靠数字化边界来源，替换为同族 **Pearce & Gale 1977 Zr/Y-Ti/Y**（边界出自 Rollinson & Pease 2021 图 5.2a 标注坐标，经 BIRDS 项目核对原图）

## File Structure

| 文件 | 职责 |
|---|---|
| `SKILL.md` | 触发条件、对话式工作流、数据约定、资源索引 |
| `references/normalization.md` | CI/PM 标准化值（S&M 1989、M&S 1995、Boynton 1984）、同位素常数与公式 |
| `references/diagram-fields.md` | TAS/Pearce 判别图边界坐标 + 出处溯源 |
| `references/style-guide.md` | 期刊级出图规范（字体/符号/导出） |
| `scripts/geochem_style.py` | 共享 rcParams 与 save_figure 助手（被其余脚本 import） |
| `scripts/plot_major.py` | TAS + Harker |
| `scripts/plot_trace.py` | REE 配分模式图 + 微量元素蛛网图 |
| `scripts/plot_discrimination.py` | Pearce et al. 1984 花岗岩 4 图 + P&C 1973 Zr-Ti + P&G 1977 |
| `scripts/plot_isotope.py` | Sr-Nd 图解（含 εNd/初始 Sr 校正）+ Pb-Pb + NHRL |
| `data/demo.xlsx` | 12 样品演示数据（生成脚本运行一次后保留 xlsx） |
| `README.md` / `LICENSE` / `.gitignore` | 仓库标配 |

---

### Task 1: GitHub 身份与认证

**Files:** 无

**Interfaces:**
- Produces: 环境变量/事实 `GITHUB_USER`（后续任务用于 git config、LICENSE、仓库 URL）

- [ ] **Step 1: 验证 gh CLI 安装**

Run: `gh --version`
Expected: 输出版本号 ≥ 2.x（winget 后台任务 b0jhle7gd 已 exit 0；若 gh 不在 PATH，用 `"C:\Program Files\GitHub CLI\gh.exe"` 全路径）

- [ ] **Step 2: 向用户索取 GitHub 用户名**

询问：`你的 GitHub 用户名是什么？（用于 git 配置、LICENSE 与仓库归属；授权时也会用到）`
记录为 `GITHUB_USER`。用户可能只给了邮箱（2478998940@qq.com），此时 Step 4 用 `gh api user --jq .login` 获取。

- [ ] **Step 3: 配置 git 身份（全局）**

```bash
git config --global user.name "<GITHUB_USER>"
git config --global user.email "2478998940@qq.com"
git config --global http.proxy http://127.0.0.1:7897
git config --global https.proxy http://127.0.0.1:7897
```

- [ ] **Step 4: gh 登录（浏览器授权，需用户配合一次）**

Run（后台）: `gh auth login --hostname github.com --git-protocol https --web --skip-ssh-key`
从输出中提取一次性代码（形如 `XXXX-XXXX`），告知用户：打开弹出的浏览器页面（已登录 Chrome），输入该代码并授权。
Expected: 命令以 "Logged in as <username>" 结束。若 `--web` 流程在非交互终端卡住，改为让用户在自己的终端执行 `gh auth login`。

- [ ] **Step 5: 确认身份**

Run: `gh api user --jq .login`
Expected: 输出与 GITHUB_USER 一致。

---

### Task 2: 仓库脚手架

**Files:**
- Create: `.gitignore`、`LICENSE`、`README.md`
- Exist: `docs/superpowers/specs/2026-12-08-geochem-skill-design.md`（已写）

**Interfaces:**
- Consumes: `GITHUB_USER`（Task 1）
- Produces: git 仓库（后续任务每次 commit）

- [ ] **Step 1: git init**

```bash
cd /d/geochem-skill && git init -b main
```

- [ ] **Step 2: 写 .gitignore**

```gitignore
__pycache__/
*.pyc
.venv/
output/
*.png
*.pdf
.DS_Store
```

- [ ] **Step 3: 写 LICENSE（MIT）**

```text
MIT License

Copyright (c) 2026 <GITHUB_USER>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- [ ] **Step 4: 写 README.md**

```markdown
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
```

- [ ] **Step 5: 提交**

```bash
cd /d/geochem-skill && git add .gitignore LICENSE README.md docs && git commit -m "docs: scaffold repo with design spec"
```

---

### Task 3: Python 虚拟环境

**Files:** `.venv/`（gitignored，不提交）

- [ ] **Step 1: 创建 venv**

Run: `cd /d/geochem-skill && /c/Program\ Files/Python312/python -m venv .venv`

- [ ] **Step 2: 安装依赖**

Run: `cd /d/geochem-skill && .venv/Scripts/python -m pip install --quiet pandas openpyxl matplotlib numpy`

- [ ] **Step 3: 验证**

Run: `.venv/Scripts/python -c "import pandas, openpyxl, matplotlib, numpy; print(pandas.__version__, matplotlib.__version__, numpy.__version__)"`
Expected: 三个版本号，无报错。

---

### Task 4: references/normalization.md

**Files:**
- Create: `references/normalization.md`

**Interfaces:**
- Produces: 文档（被 SKILL.md 引用，被 plot_trace.py/plot_isotope.py 使用其数值）

- [ ] **Step 1: 写入文件（内容如下，数值为 pyrolite 0.3.9 内置数据 verbatim，Boynton 1984 为文献标准值）**

````markdown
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

出处：Sun & McDonough (1989) 与 McDonough & Sun (1995) 数值取自 pyrolite 0.3.9 内置数据（`CH_SunMcDonough1989.csv`、`CH_McDonoughSun1995.csv`）；Boynton (1984) 为文献通用值。默认使用 Sun & McDonough (1989)。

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
````

- [ ] **Step 2: 数值核对**

用已提取的 pyrolite CSV（`C:\Users\admin\AppData\Local\Temp\pyrolite_pkg\extracted\pyrolite\data\geochem\refcomp\`）逐元素比对上表（脚本比对或目视）；M&S 1995 文件单位为 ppb，写入时已 ×10⁻³ 转 ppm。
Expected: 无差异（除 Boynton 列为文献值外）。

- [ ] **Step 3: 提交**

```bash
git add references/normalization.md && git commit -m "docs: add normalization values and isotope constants"
```

---

### Task 5: references/diagram-fields.md

**Files:**
- Create: `references/diagram-fields.md`

- [ ] **Step 1: 写入文件（坐标均为已核实来源 verbatim）**

````markdown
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
````

- [ ] **Step 2: 数值核对**

对照提取源逐表检查：pyrolite JSON（Task 4 Step 2 同路径）、GeoPyTool `Pearce.py`（`C:\Users\admin\AppData\Local\Temp\GeoPyTool\geopytool\Pearce.py` 行 17–96）、BIRDS（`C:\Users\admin\AppData\Local\Temp\BIRDS\birds\diagrams\templates\tectonic_bivariate.py` 行 248–270、366–378）。
Expected: 无差异。

- [ ] **Step 3: 提交**

```bash
git add references/diagram-fields.md && git commit -m "docs: add discrimination diagram field coordinates with provenance"
```

---

### Task 6: references/style-guide.md

**Files:**
- Create: `references/style-guide.md`

- [ ] **Step 1: 写入文件**

````markdown
# 出图规范（SCI 期刊风格）

## 全局 rcParams（scripts/geochem_style.py 已实现，AI 改编代码时必须沿用）

- font.family = serif；候选顺序 Times New Roman → STIXGeneral → DejaVu Serif
- mathtext.fontset = stix
- 坐标轴标签字号 10 pt，刻度 9 pt，图例 8 pt，线宽 0.8
- savefig.dpi = 300，bbox_inches = tight

## 坐标轴与标注

- 英文标注；氧化物 wt.%，微量元素 ppm，比值无量纲
- 上标用 LaTeX 式写法：`SiO$_2$ (wt.%)`、`$^{87}$Sr/$^{86}$Sr`
- REE/蛛网图 y 轴 log 刻度，标注 "Sample/Chondrite" 或 "Sample/Primitive Mantle"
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
- Fe 全铁列名支持 Fe2O3T / FeOT / FeO*，Harker 图中不参与归一化假设（按 Fe2O3T 处理）
````

- [ ] **Step 2: 提交**

```bash
git add references/style-guide.md && git commit -m "docs: add plotting style guide"
```

---

### Task 7: 演示数据 data/demo.xlsx

**Files:**
- Create: `data/demo.xlsx`（生成后提交；生成脚本为一次性，不保留）

- [ ] **Step 1: 用 venv python 运行生成代码**

将以下代码存为临时文件 `/d/geochem-skill/tmp_make_demo.py` 并运行：

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 12
groups = np.array(["Mafic"] * 6 + ["Felsic"] * 6)
ages = np.array([250.0] * 6 + [150.0] * 6)
rng_s = lambda lo, hi, size: rng.uniform(lo, hi, size)

df = pd.DataFrame({"Sample": [f"Sample-{i:02d}" for i in range(1, n + 1)],
                   "Group": groups, "Age_Ma": ages})

# major oxides (wt.%)
major = pd.DataFrame({
    "SiO2": np.concatenate([rng_s(48, 55, 6), rng_s(68, 76, 6)]),
    "TiO2": np.concatenate([rng_s(0.8, 1.3, 6), rng_s(0.1, 0.4, 6)]),
    "Al2O3": np.concatenate([rng_s(15, 18, 6), rng_s(13, 15, 6)]),
    "Fe2O3T": np.concatenate([rng_s(8, 11, 6), rng_s(1.5, 4, 6)]),
    "MnO": np.concatenate([rng_s(0.12, 0.2, 6), rng_s(0.03, 0.08, 6)]),
    "MgO": np.concatenate([rng_s(5, 9, 6), rng_s(0.3, 1.5, 6)]),
    "CaO": np.concatenate([rng_s(8, 11, 6), rng_s(1, 3, 6)]),
    "Na2O": np.concatenate([rng_s(2.5, 3.5, 6), rng_s(3, 4, 6)]),
    "K2O": np.concatenate([rng_s(0.5, 1.5, 6), rng_s(3.5, 5, 6)]),
    "P2O5": np.concatenate([rng_s(0.1, 0.3, 6), rng_s(0.05, 0.15, 6)]),
})
df = pd.concat([df, major], axis=1)

# trace elements (ppm): build from CI chondrite (S&M 1989) multipliers
CI = {"La": 0.237, "Ce": 0.612, "Pr": 0.095, "Nd": 0.467, "Sm": 0.153,
      "Eu": 0.058, "Gd": 0.2055, "Tb": 0.0374, "Dy": 0.254, "Ho": 0.0566,
      "Er": 0.1655, "Tm": 0.0255, "Yb": 0.170, "Lu": 0.0254, "Y": 1.57}
REE = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
for el in REE + ["Y"]:
    maf = rng_s(8, 40, 6)
    fels = rng_s(15, 120, 6)
    if el == "Eu":
        fels = fels * 0.45  # negative Eu anomaly
    df[el] = np.concatenate([maf, fels]) * CI[el] * (1 + rng.normal(0, 0.05, n))

PM = {"Cs": 0.032, "Rb": 0.635, "Ba": 6.989, "Th": 0.085, "U": 0.021,
      "Nb": 0.713, "Ta": 0.041, "K": 250.0, "Pb": 0.185, "Sr": 21.1,
      "P": 95.0, "Zr": 11.2, "Hf": 0.309, "Ti": 1300.0}
spider_extra = ["Cs", "Rb", "Ba", "Th", "U", "Nb", "Ta", "K", "Pb", "Sr", "P", "Zr", "Hf", "Ti"]
for el in spider_extra:
    if el in ("Nb", "Ta"):
        maf = rng_s(0.2, 0.6, 6)          # subduction-related Nb-Ta trough
    elif el in ("Ba", "Sr", "P"):
        fels = rng_s(0.2, 0.8, 6)         # felsic Ba/Sr/P troughs
        maf = rng_s(5, 30, 6)
    elif el == "Pb":
        maf = rng_s(8, 20, 6)             # arc Pb enrichment
        fels = rng_s(10, 40, 6)
    elif el in ("Rb", "K", "Th", "U", "Cs"):
        maf = rng_s(1, 6, 6)
        fels = rng_s(40, 120, 6)
    else:
        maf = rng_s(2, 12, 6)
        fels = rng_s(0.3, 2.5, 6)
    df[el] = np.concatenate([maf, fels]) * PM[el] * (1 + rng.normal(0, 0.05, n))

# isotopes
df["87Sr/86Sr"] = np.concatenate([rng_s(0.7040, 0.7050, 6), rng_s(0.7070, 0.7120, 6)])
df["143Nd/144Nd"] = np.concatenate([rng_s(0.51270, 0.51290, 6), rng_s(0.51230, 0.51260, 6)])
df["206Pb/204Pb"] = np.concatenate([rng_s(18.3, 19.5, 6), rng_s(18.5, 19.8, 6)])
df["207Pb/204Pb"] = 0.1084 * df["206Pb/204Pb"] + 13.491 + rng.normal(0, 0.03, n)

df.to_excel("data/demo.xlsx", index=False)
print(df.dtypes)
print("saved data/demo.xlsx with", len(df), "rows")
```

Run: `.venv/Scripts/python tmp_make_demo.py`
Expected: 打印列类型与 "saved data/demo.xlsx with 12 rows"。

- [ ] **Step 2: 验证可读**

Run: `.venv/Scripts/python -c "import pandas as pd; d=pd.read_excel('data/demo.xlsx'); print(d.shape); print(d.columns.tolist())"`
Expected: (12, 48) 左右；含 Sample/Group/Age_Ma/主量/微量/同位素列。

- [ ] **Step 3: 删除临时脚本并提交**

```bash
rm tmp_make_demo.py
git add data/demo.xlsx && git commit -m "data: add demo dataset (12 samples, 2 groups)"
```

---

### Task 8: scripts/geochem_style.py + scripts/plot_major.py

**Files:**
- Create: `scripts/geochem_style.py`、`scripts/plot_major.py`

**Interfaces:**
- Produces: `geochem_style.apply_style()`（无参）、`geochem_style.save_figure(fig, name, outdir, base)`；`plot_major.py` 为 CLI 脚本（被 Task 9–11 脚本沿用同一风格接口）
- Consumes: `data/demo.xlsx`（Task 7）

- [ ] **Step 1: 写 scripts/geochem_style.py**

```python
"""Shared matplotlib style and export helpers for geochem plots."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

SERIF_FONTS = ["Times New Roman", "STIXGeneral", "DejaVu Serif"]


def apply_style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": SERIF_FONTS,
        "mathtext.fontset": "stix",
        "axes.linewidth": 0.8,
        "axes.labelsize": 10,
        "axes.titlesize": 11,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 8,
        "legend.frameon": False,
        "figure.dpi": 120,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


def save_figure(fig, name, outdir, base):
    """Export <name>_<base>.png (300 dpi) and .pdf into outdir."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        path = outdir / f"{name}_{base}.{ext}"
        fig.savefig(path)
        print(f"saved: {path}")
```

- [ ] **Step 2: 写 scripts/plot_major.py**

```python
"""TAS classification diagram and Harker plots for major-element data.

Usage:
  python plot_major.py <excel> [--output DIR] [--group-col Group] \
      [--model lebas|middlemost] [--no-normalize]
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from geochem_style import apply_style, save_figure

MAJORS = ["SiO2", "TiO2", "Al2O3", "Fe2O3T", "MnO", "MgO", "CaO", "Na2O", "K2O", "P2O5"]

TAS_FIELDS = {
    "lebas": {
        "F": ("Foidite", [(35, 9), (37, 14), (52.5, 18), (52.5, 14), (48.4, 11.5),
                          (45, 9.4), (41, 7), (41, 3), (37, 3)]),
        "Pc": ("Picrobasalt", [(41, 3), (45, 3), (45, 2), (45, 0), (41, 0)]),
        "Ba": ("Alkali basalt", [(45, 5), (52, 5), (45, 2)]),
        "Bs": ("Subalkali basalt", [(45, 2), (52, 5), (52, 0), (45, 0)]),
        "O1": ("Basaltic andesite", [(52, 0), (52, 5), (57, 5.9), (57, 0)]),
        "O2": ("Andesite", [(57, 0), (57, 5.9), (63, 7), (63, 0)]),
        "O3": ("Dacite", [(63, 0), (63, 7), (69, 8), (77.3, 0)]),
        "S1": ("Trachybasalt", [(45, 5), (49.4, 7.3), (52, 5)]),
        "S2": ("Basaltic trachy-andesite", [(49.4, 7.3), (53, 9.3), (57, 5.9), (52, 5)]),
        "S3": ("Trachyandesite", [(53, 9.3), (57.6, 11.7), (61, 8.6), (63, 7), (57, 5.9)]),
        "T1": ("Trachyte", [(57.6, 11.7), (61, 13.5), (63, 16.2), (69, 13), (61, 8.6)]),
        "T2": ("Trachydacite", [(61, 8.6), (69, 13), (69, 8), (63, 7)]),
        "U1": ("Tephrite", [(41, 3), (41, 7), (45, 9.4), (49.4, 7.3), (45, 5), (45, 3)]),
        "U2": ("Phonotephrite", [(45, 9.4), (48.4, 11.5), (53, 9.3), (49.4, 7.3)]),
        "U3": ("Tephriphonolite", [(48.4, 11.5), (52.5, 14), (57.6, 11.7), (53, 9.3)]),
        "Ph": ("Phonolite", [(52.5, 14), (52.5, 18), (57, 18), (63, 16.2), (61, 13.5), (57.6, 11.7)]),
        "R": ("Rhyolite", [(69, 8), (69, 13), (85.9, 6.8), (87.5, 4.7), (77.3, 0)]),
    },
    "middlemost": {
        "R": ("Rhyolite / Granite", [(69, 8), (71.8, 13.5), (85.9, 6.8), (87.5, 4.7), (77.3, 0)]),
        "T1": ("Trachyte / Syenite", [(57.6, 11.7), (61, 13.5), (63, 16.2), (71.8, 13.5), (61, 8.6)]),
        "T2": ("Trachydacite / Quartz monzonite", [(61, 8.6), (71.8, 13.5), (69, 8), (63, 7)]),
    },
}
FIELD_COLORS = {
    "F": "#e8d8f0", "Pc": "#d0e8c8", "Ba": "#f5e0c8", "Bs": "#c8e0e8",
    "O1": "#f0e0b8", "O2": "#e8c8c8", "O3": "#d8c8e8", "S1": "#e0e8c8",
    "S2": "#c8e8d0", "S3": "#e0d0c8", "T1": "#c8d0e8", "T2": "#d0c8e0",
    "U1": "#e8e0c0", "U2": "#d8e0d0", "U3": "#e0d8c8", "Ph": "#d0d8e8",
    "R": "#f0d0d0",
}


def _resolve_columns(df, names):
    found = [c for c in df.columns if c in names]
    missing = [n for n in names if n not in found]
    return found, missing


def load_majors(path):
    df = pd.read_excel(path)
    cols, missing = _resolve_columns(df, MAJORS)
    if missing:
        sys.exit(f"missing major-oxide columns: {missing}")
    return df, cols


def normalize_anhydrous(df, cols):
    df = df.copy()
    df[cols] = df[cols].div(df[cols].sum(axis=1), axis=0) * 100.0
    return df


def plot_tas(ax, df, group_col, model):
    fields = dict(TAS_FIELDS["lebas"])
    fields.update(TAS_FIELDS.get(model, {}))
    for key, (name, poly) in fields.items():
        xs, ys = zip(*poly)
        ax.fill(xs, ys, color=FIELD_COLORS.get(key, "#eeeeee"),
                edgecolor="0.4", linewidth=0.6, alpha=0.55, zorder=0)
        cx, cy = np.mean(xs), np.mean(ys)
        ax.text(cx, cy, name, ha="center", va="center", fontsize=7,
                style="italic", color="0.25", zorder=1)
    alkalis = df["Na2O"] + df["K2O"]
    for group, sub in df.groupby(group_col):
        ax.scatter(sub["SiO2"], sub["Na2O"] + sub["K2O"], s=45,
                   edgecolor="k", linewidth=0.5, label=group, zorder=3)
    ax.set_xlabel(r"SiO$_2$ (wt.%)")
    ax.set_ylabel(r"Na$_2$O + K$_2$O (wt.%)")
    ax.set_xlim(35, 80)
    ax.set_ylim(0, 18)
    ax.legend()


def plot_harker(df, group_col, base, outdir):
    oxides = [c for c in MAJORS if c != "SiO2"]
    fig, axes = plt.subplots(3, 3, figsize=(10, 8.5))
    axes = axes.ravel()
    for ax, ox in zip(axes, oxides):
        for group, sub in df.groupby(group_col):
            ax.scatter(sub["SiO2"], sub[ox], s=30, edgecolor="k",
                       linewidth=0.4, label=group)
        ax.set_xlabel(r"SiO$_2$ (wt.%)")
        ax.set_ylabel(f"{ox} (wt.%)")
    axes[0].legend()
    fig.tight_layout()
    save_figure(fig, "Harker", outdir, base)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("excel")
    ap.add_argument("--output", default="output")
    ap.add_argument("--group-col", default="Group")
    ap.add_argument("--model", choices=["lebas", "middlemost"], default="lebas")
    ap.add_argument("--no-normalize", action="store_true")
    args = ap.parse_args()

    apply_style()
    df, cols = load_majors(args.excel)
    if args.group_col not in df.columns:
        sys.exit(f"group column '{args.group_col}' not found")
    if not args.no_normalize:
        df = normalize_anhydrous(df, cols)

    base = Path(args.excel).stem
    fig, ax = plt.subplots(figsize=(7, 6))
    plot_tas(ax, df, args.group_col, args.model)
    fig.tight_layout()
    save_figure(fig, "TAS", args.output, base)
    plt.close(fig)

    plot_harker(df, args.group_col, base, args.output)


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: 运行验证**

Run: `cd /d/geochem-skill/scripts && ../.venv/Scripts/python plot_major.py ../data/demo.xlsx --output ../output`
Expected: 输出 "saved: ...TAS_demo.png/.pdf" 与 "Harker_demo.png/.pdf"；6 个 Mafic 点落入玄武岩区附近，6 个 Felsic 点落入流纹岩/花岗岩区。

- [ ] **Step 4: 用 Read 工具查看 output/TAS_demo.png 与 Harker_demo.png**

检查：字段多边形完整、图例/坐标轴标注齐全、样品按组着色、无重叠异常。

- [ ] **Step 5: 提交**

```bash
git add scripts/geochem_style.py scripts/plot_major.py && git commit -m "feat: add TAS and Harker plotting templates"
```

---

### Task 9: scripts/plot_trace.py

**Files:**
- Create: `scripts/plot_trace.py`

**Interfaces:**
- Consumes: `geochem_style`（Task 8）、标准化值（Task 4 的数值内嵌于本脚本）
- Produces: CLI：`plot_trace.py <excel> [--diagram ree|spider] [--norm sun89|ms95|boynton] [--group-col Group] [--output output]`

- [ ] **Step 1: 写 scripts/plot_trace.py**

```python
"""REE patterns and primitive-mantle spider diagrams.

Usage:
  python plot_trace.py <excel> [--diagram ree|spider] [--norm sun89|ms95|boynton] ...
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from geochem_style import apply_style, save_figure

REE_ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
SPIDER_ORDER = ["Cs", "Rb", "Ba", "Th", "U", "Nb", "Ta", "K", "La", "Ce", "Pb",
                "Pr", "Sr", "P", "Nd", "Zr", "Hf", "Sm", "Eu", "Ti", "Dy", "Y",
                "Ho", "Er", "Tm", "Yb", "Lu"]

NORM = {
    "sun89": {
        "La": 0.237, "Ce": 0.612, "Pr": 0.095, "Nd": 0.467, "Sm": 0.153,
        "Eu": 0.058, "Gd": 0.2055, "Tb": 0.0374, "Dy": 0.254, "Ho": 0.0566,
        "Er": 0.1655, "Tm": 0.0255, "Yb": 0.170, "Lu": 0.0254, "Y": 1.57,
        "Cs": 0.032, "Rb": 0.635, "Ba": 6.989, "Th": 0.085, "U": 0.021,
        "Nb": 0.713, "Ta": 0.041, "K": 250.0, "Pb": 0.185, "Sr": 21.1,
        "P": 95.0, "Zr": 11.2, "Hf": 0.309, "Ti": 1300.0,
    },
    "ms95": {
        "La": 0.237, "Ce": 0.613, "Pr": 0.0928, "Nd": 0.457, "Sm": 0.148,
        "Eu": 0.0563, "Gd": 0.199, "Tb": 0.0361, "Dy": 0.246, "Ho": 0.0546,
        "Er": 0.160, "Tm": 0.0247, "Yb": 0.161, "Lu": 0.0246, "Y": 1.57,
    },
    "boynton": {
        "La": 0.310, "Ce": 0.808, "Pr": 0.122, "Nd": 0.600, "Sm": 0.195,
        "Eu": 0.0735, "Gd": 0.259, "Tb": 0.0474, "Dy": 0.322, "Ho": 0.0718,
        "Er": 0.210, "Tm": 0.0324, "Yb": 0.209, "Lu": 0.0322,
    },
}

PM_NORM = {
    "Cs": 0.032, "Rb": 0.635, "Ba": 6.989, "Th": 0.085, "U": 0.021,
    "Nb": 0.713, "Ta": 0.041, "K": 250.0, "La": 0.687, "Ce": 1.775,
    "Pb": 0.185, "Pr": 0.276, "Sr": 21.1, "P": 95.0, "Nd": 1.354,
    "Zr": 11.2, "Hf": 0.309, "Sm": 0.444, "Eu": 0.168, "Ti": 1300.0,
    "Gd": 0.596, "Tb": 0.108, "Dy": 0.737, "Y": 4.55, "Ho": 0.164,
    "Er": 0.480, "Tm": 0.074, "Yb": 0.493, "Lu": 0.074,
}
NORM_LABEL = {"sun89": "CI chondrite (Sun & McDonough, 1989)",
              "ms95": "CI chondrite (McDonough & Sun, 1995)",
              "boynton": "Chondrite (Boynton, 1984)"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("excel")
    ap.add_argument("--diagram", choices=["ree", "spider"], default="ree")
    ap.add_argument("--norm", choices=list(NORM), default="sun89")
    ap.add_argument("--group-col", default="Group")
    ap.add_argument("--output", default="output")
    args = ap.parse_args()

    apply_style()
    df = pd.read_excel(args.excel)
    if args.group_col not in df.columns:
        sys.exit(f"group column '{args.group_col}' not found")

    if args.diagram == "ree":
        order = REE_ORDER
        norm = NORM[args.norm]
        ylabel = "Sample / Chondrite"
        name = f"REE_{args.norm}"
    else:
        order = SPIDER_ORDER
        norm = PM_NORM
        ylabel = "Sample / Primitive Mantle"
        name = "Spider"

    present = [e for e in order if e in df.columns]
    if len(present) < 5:
        sys.exit("too few trace-element columns found")

    fig, ax = plt.subplots(figsize=(8, 5.5))
    x = range(len(present))
    for group, sub in df.groupby(args.group_col):
        for _, row in sub.iterrows():
            vals = [row[e] / norm[e] if pd.notna(row[e]) and norm[e] else None
                    for e in present]
            ax.plot(x, vals, marker="o", markersize=3.5, linewidth=0.9,
                    label=group if not any(l.get_label() == group for l in ax.get_lines()) else None)
    ax.set_xticks(list(x))
    ax.set_xticklabels(present)
    ax.set_yscale("log")
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, name, args.output, Path(args.excel).stem)
    print(f"normalization: {NORM_LABEL.get(args.norm, 'PM (Sun & McDonough, 1989)')}")
```

- [ ] **Step 2: 运行验证**

Run: `cd /d/geochem-skill/scripts && ../.venv/Scripts/python plot_trace.py ../data/demo.xlsx --diagram ree --output ../output && ../.venv/Scripts/python plot_trace.py ../data/demo.xlsx --diagram spider --output ../output`
Expected: 输出 REE_sun89_demo.png/.pdf、Spider_demo.png/.pdf；Mafic 组 LREE 富集，Felsic 组 Eu 负异常可见。

- [ ] **Step 3: 用 Read 查看两张 PNG**

检查：log y 轴、元素顺序正确、图例只出现每分组一次。

- [ ] **Step 4: 提交**

```bash
git add scripts/plot_trace.py && git commit -m "feat: add REE pattern and spider diagram templates"
```

---

### Task 10: scripts/plot_discrimination.py

**Files:**
- Create: `scripts/plot_discrimination.py`

**Interfaces:**
- Consumes: `geochem_style`（Task 8）、边界数据（Task 5 内嵌）
- Produces: CLI：`plot_discrimination.py <excel> [--diagram rb_ynb|rb_ybta|y_nb|yb_ta|zr_ti|zr_ytiy] [--group-col Group] [--output output]`

- [ ] **Step 1: 写 scripts/plot_discrimination.py**

```python
"""Tectonic discrimination diagrams.

Usage:
  python plot_discrimination.py <excel> --diagram rb_ynb ...
Diagrams: rb_ynb (Rb vs Y+Nb), rb_ybta (Rb vs Yb+Ta), y_nb (Y vs Nb),
  yb_ta (Yb vs Ta) after Pearce et al. (1984);
  zr_ti (Zr vs Ti) after Pearce & Cann (1973) / Vermeesch (2006);
  zr_ytiy (Zr/Y vs Ti/Y) after Pearce & Gale (1977).
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from geochem_style import apply_style, save_figure

# Pearce et al. (1984): linear ppm coordinates on log-log axes.
PEARCE84 = {
    "rb_ynb": {
        "x": "Y+Nb", "y": "Rb",
        "fields": {
            "syn-COLG": [(2, 80), (55, 300), (400, 2000), (2, 2000)],
            "WPG": [(400, 2000), (55, 300), (51.5, 8), (2000, 400), (2000, 2000)],
            "VAG": [(2, 80), (55, 300), (51.5, 8), (50, 1), (2, 1)],
            "ORG": [(50, 1), (51.5, 8), (2000, 400), (2000, 1)],
        },
        "labels": {"syn-COLG": (10, 1000), "VAG": (10, 10),
                   "WPG": (250, 250), "ORG": (1000, 10)},
        "xlim": (1, 3000), "ylim": (1, 3000),
    },
    "rb_ybta": {
        "x": "Yb+Ta", "y": "Rb",
        "fields": {
            "syn-COLG": [(0.5, 140), (6, 200), (50, 2000), (0.5, 2000)],
            "WPG": [(50, 2000), (6, 200), (6, 8), (200, 400), (200, 2000)],
            "VAG": [(0.5, 140), (6, 200), (6, 8), (6, 1), (0.5, 1)],
            "ORG": [(6, 1), (6, 8), (200, 400), (200, 1)],
        },
        "labels": {"syn-COLG": (3, 1000), "VAG": (3, 10),
                   "WPG": (30, 250), "ORG": (100, 10)},
        "xlim": (0.1, 500), "ylim": (1, 3000),
    },
    "y_nb": {
        "x": "Y", "y": "Nb",
        "fields": {
            "WPG": [(1, 2000), (25, 25), (1000, 400), (1000, 2000)],
            "ORG": [(1000, 400), (25, 25), (50, 10), (1000, 100)],
            "VAG+syn-COLG": [(40, 1), (50, 10), (1000, 100), (1000, 1)],
        },
        "labels": {"WPG": (100, 100), "ORG": (100, 10), "VAG+syn-COLG": (10, 30)},
        "xlim": (1, 2000), "ylim": (0.1, 2000),
    },
    "yb_ta": {
        "x": "Yb", "y": "Ta",
        "fields": {
            "syn-COLG": [(0.55, 20), (3, 2), (0.1, 0.35), (0.1, 20)],
            "WPG": [(0.55, 20), (3, 2), (100, 20)],
            "VAG": [(0.1, 0.35), (3, 2), (5, 1), (5, 0.05), (0.1, 0.05)],
            "ORG": [(5, 0.05), (5, 1), (100, 7), (100, 0.05)],
        },
        "labels": {"syn-COLG": (0.3, 2), "VAG": (0.3, 0.1),
                   "WPG": (5, 2), "ORG": (30, 0.1)},
        "xlim": (0.05, 200), "ylim": (0.02, 50),
    },
}

FIELD_COLOR = {"syn-COLG": "#f2d5c9", "WPG": "#c9e0c9", "VAG": "#c9d5e8",
               "ORG": "#e8e0c9", "VAG+syn-COLG": "#e0d5e8"}


def _xy(df, key, add=False):
    if key == "Y+Nb":
        return df["Y"] + df["Nb"]
    if key == "Yb+Ta":
        return df["Yb"] + df["Ta"]
    return df[key]


def plot_pearce84(df, args, cfg):
    x = _xy(df, cfg["x"], add=True)
    y = _xy(df, cfg["y"])
    fig, ax = plt.subplots(figsize=(7, 6))
    for fname, poly in cfg["fields"].items():
        xs, ys = zip(*poly)
        ax.fill(xs, ys, color=FIELD_COLOR.get(fname, "#eeeeee"),
                edgecolor="0.4", linewidth=0.6, alpha=0.5, zorder=0)
        lx, ly = cfg["labels"][fname]
        ax.text(lx, ly, fname, ha="center", va="center", fontsize=8,
                style="italic", color="0.25", zorder=1)
    for group, sub in df.groupby(args.group_col):
        ax.scatter(x.loc[sub.index], y.loc[sub.index], s=45,
                   edgecolor="k", linewidth=0.5, label=group, zorder=3)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(cfg["xlim"])
    ax.set_ylim(cfg["ylim"])
    ax.set_xlabel(f"{cfg['x']} (ppm)")
    ax.set_ylabel(f"{cfg['y']} (ppm)")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, args.diagram, args.output, Path(args.excel).stem)


# Pearce & Cann (1973) Zr-Ti via Vermeesch (2006) LDA anchors (alr space)
_PC_ANCHORS = {
    "upper": ((-13.0, -4.28), (-7.0, -4.45)),   # OIB / MORB
    "lower": ((-13.0, -5.36), (-7.0, -4.72)),   # MORB / IAB
}


def _pc_boundary(segment, n=200):
    (a0, b0), (a1, b1) = segment
    t = np.linspace(-0.6, 1.6, n)
    a = a0 + (a1 - a0) * t
    b = b0 + (b1 - b0) * t
    ea, eb = np.exp(a), np.exp(b)
    denom = 1 + ea + eb
    return 1e6 * ea / denom, 1e6 * eb / denom


def plot_zr_ti(df, args):
    if not {"Zr", "Ti"}.issubset(df.columns):
        sys.exit("Zr and Ti columns required")
    fig, ax = plt.subplots(figsize=(7, 6))
    for seg in _PC_ANCHORS.values():
        zr, ti = _pc_boundary(seg)
        ax.plot(zr, ti, color="0.35", lw=1.2, zorder=1)
    for group, sub in df.groupby(args.group_col):
        ax.scatter(sub["Zr"], sub["Ti"], s=45, edgecolor="k",
                   linewidth=0.5, label=group, zorder=3)
    at_zr = 60.0
    upper = _pc_boundary(_PC_ANCHORS["upper"])
    lower = _pc_boundary(_PC_ANCHORS["lower"])
    top = float(np.interp(at_zr, upper[0], upper[1]))
    bottom = float(np.interp(at_zr, lower[0], lower[1]))
    for name, h in (("OIB", top * 1.9), ("MORB", np.sqrt(top * bottom)),
                    ("IAB", bottom / 2.2)):
        ax.text(at_zr, h, name, fontsize=10, style="italic", color="0.25",
                ha="center", va="center")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(10, 1000)
    ax.set_ylim(500, 30000)
    ax.set_xlabel("Zr (ppm)")
    ax.set_ylabel("Ti (ppm)")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "ZrTi", args.output, Path(args.excel).stem)


def plot_zr_ytiy(df, args):
    if not {"Zr", "Y", "Ti"}.issubset(df.columns):
        sys.exit("Zr, Y and Ti columns required")
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.plot([513, 313], [0, 7.5], color="0.35", lw=1.4, zorder=1)
    ax.text(200, 5.0, "plate margin\nbasalts", fontsize=9, style="italic",
            ha="center", va="center", color="0.25")
    ax.text(750, 10.5, "within-plate\nbasalts", fontsize=9, style="italic",
            ha="center", va="center", color="0.25")
    x = df["Ti"] / df["Y"]
    y = df["Zr"] / df["Y"]
    for group, sub in df.groupby(args.group_col):
        ax.scatter(x.loc[sub.index], y.loc[sub.index], s=45,
                   edgecolor="k", linewidth=0.5, label=group, zorder=3)
    ax.set_xlim(0, 1200)
    ax.set_ylim(0, 18)
    ax.set_xlabel("Ti/Y")
    ax.set_ylabel("Zr/Y")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "ZrY_TiY", args.output, Path(args.excel).stem)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("excel")
    ap.add_argument("--diagram", choices=["rb_ynb", "rb_ybta", "y_nb", "yb_ta",
                                          "zr_ti", "zr_ytiy"], required=True)
    ap.add_argument("--group-col", default="Group")
    ap.add_argument("--output", default="output")
    args = ap.parse_args()

    apply_style()
    df = pd.read_excel(args.excel)
    if args.group_col not in df.columns:
        sys.exit(f"group column '{args.group_col}' not found")
    if args.diagram == "zr_ti":
        plot_zr_ti(df, args)
    elif args.diagram == "zr_ytiy":
        plot_zr_ytiy(df, args)
    else:
        cfg = PEARCE84[args.diagram]
        plot_pearce84(df, args, cfg)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 运行验证（6 个图）**

Run: `cd /d/geochem-skill/scripts && for d in rb_ynb rb_ybta y_nb yb_ta zr_ti zr_ytiy; do ../.venv/Scripts/python plot_discrimination.py ../data/demo.xlsx --diagram $d --output ../output; done`
Expected: 各输出 saved 行；Mafic 组落入 VAG 区（Rb 图）、MORB-IAB 之间（Zr-Ti）、plate margin 侧（Zr/Y-Ti/Y）。

- [ ] **Step 3: 用 Read 抽查 rb_ynb_demo.png 与 zr_ti_demo.png**

检查：场多边形与标签、log 轴、图例。

- [ ] **Step 4: 提交**

```bash
git add scripts/plot_discrimination.py && git commit -m "feat: add Pearce discrimination diagram templates"
```

---

### Task 11: scripts/plot_isotope.py

**Files:**
- Create: `scripts/plot_isotope.py`

**Interfaces:**
- Consumes: `geochem_style`（Task 8）、常数（Task 4 内嵌）
- Produces: CLI：`plot_isotope.py <excel> [--diagram srnd|pbpb] [--group-col Group] [--age-col Age_Ma] [--output output]`

- [ ] **Step 1: 写 scripts/plot_isotope.py**

```python
"""Sr-Nd and Pb-Pb isotope diagrams with optional age corrections.

Usage:
  python plot_isotope.py <excel> --diagram srnd [--age-col Age_Ma] ...
For age correction, Sm, Nd (ppm) needed for epsilon-Nd; Rb, Sr (ppm)
needed for initial 87Sr/86Sr. Values without age stay measured.
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from geochem_style import apply_style, save_figure

LAMBDA_SM = 6.54e-12   # 1/yr
LAMBDA_RB = 1.42e-11   # 1/yr
CHUR_ND = 0.512638
CHUR_SM_ND = 0.1967
DM_ND = 0.51315


def eps_nd(nd, sm, nd_ppm, age_ma):
    t = age_ma * 1e6
    sm_nd = 0.6046 * sm / nd_ppm
    chur_t = CHUR_ND - CHUR_SM_ND * (np.exp(LAMBDA_SM * t) - 1)
    nd_i = nd - sm_nd * (np.exp(LAMBDA_SM * t) - 1)
    return (nd_i / chur_t - 1) * 1e4, nd_i


def sr_initial(sr, rb, sr_ppm, age_ma):
    t = age_ma * 1e6
    rb_sr = 2.8936 * rb / sr_ppm
    return sr - rb_sr * (np.exp(LAMBDA_RB * t) - 1)


def plot_srnd(df, args):
    if not {"87Sr/86Sr", "143Nd/144Nd"}.issubset(df.columns):
        sys.exit("87Sr/86Sr and 143Nd/144Nd columns required")
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.axhline(CHUR_ND, color="0.4", lw=0.8, ls="--", zorder=0)
    ax.axhline(DM_ND, color="0.6", lw=0.8, ls=":", zorder=0)
    ax.text(0.7020, CHUR_ND + 0.00005, "CHUR", fontsize=8, color="0.3")
    ax.text(0.7020, DM_ND + 0.00005, "DM", fontsize=8, color="0.3")

    age = df[args.age_col] if args.age_col and args.age_col in df.columns else None
    for group, sub in df.groupby(args.group_col):
        x = sub["87Sr/86Sr"].to_numpy(float)
        y = sub["143Nd/144Nd"].to_numpy(float)
        if age is not None and {"Sm", "Nd", "Rb", "Sr"}.issubset(df.columns):
            a = age.loc[sub.index].to_numpy(float)
            x = np.array([sr_initial(*v) for v in zip(x, sub["Rb"], sub["Sr"], a)])
            _, y = np.array([eps_nd(*v) for v in zip(y, sub["Sm"], sub["Nd"], a)])[:, :2].T
            tag = " (initial)"
        else:
            tag = ""
        ax.scatter(x, y, s=45, edgecolor="k", linewidth=0.5,
                   label=f"{group}{tag}", zorder=3)
    ax.set_xlabel(r"$^{87}$Sr/$^{86}$Sr")
    ax.set_ylabel(r"$^{143}$Nd/$^{144}$Nd")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "SrNd", args.output, Path(args.excel).stem)


def plot_pbpb(df, args):
    if not {"206Pb/204Pb", "207Pb/204Pb"}.issubset(df.columns):
        sys.exit("206Pb/204Pb and 207Pb/204Pb columns required")
    fig, ax = plt.subplots(figsize=(7, 6))
    x = df["206Pb/204Pb"]
    ax.plot([15.5, 20.5], [0.1084 * 15.5 + 13.491, 0.1084 * 20.5 + 13.491],
            color="0.4", lw=0.8, ls="--", zorder=0)
    ax.text(15.7, 0.1084 * 15.7 + 13.491 + 0.06, "NHRL", fontsize=8, color="0.3")
    for group, sub in df.groupby(args.group_col):
        ax.scatter(sub["206Pb/204Pb"], sub["207Pb/204Pb"], s=45,
                   edgecolor="k", linewidth=0.5, label=group, zorder=3)
    ax.set_xlabel(r"$^{206}$Pb/$^{204}$Pb")
    ax.set_ylabel(r"$^{207}$Pb/$^{204}$Pb")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "PbPb", args.output, Path(args.excel).stem)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("excel")
    ap.add_argument("--diagram", choices=["srnd", "pbpb"], required=True)
    ap.add_argument("--group-col", default="Group")
    ap.add_argument("--age-col", default=None)
    ap.add_argument("--output", default="output")
    args = ap.parse_args()

    apply_style()
    df = pd.read_excel(args.excel)
    if args.group_col not in df.columns:
        sys.exit(f"group column '{args.group_col}' not found")
    if args.diagram == "srnd":
        plot_srnd(df, args)
    else:
        plot_pbpb(df, args)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 运行验证**

Run: `cd /d/geochem-skill/scripts && ../.venv/Scripts/python plot_isotope.py ../data/demo.xlsx --diagram srnd --output ../output && ../.venv/Scripts/python plot_isotope.py ../data/demo.xlsx --diagram srnd --age-col Age_Ma --output ../output && ../.venv/Scripts/python plot_isotope.py ../data/demo.xlsx --diagram pbpb --output ../output`
Expected: 三组输出；带年龄版图例显示 "(initial)"，Mafic 组在 CHUR 上方、Felsic 组在下方；Pb-Pb 点沿 NHRL 分布。

- [ ] **Step 3: 用 Read 查看 SrNd_demo.png 与 PbPb_demo.png**

检查：参考线、图例、坐标轴。

- [ ] **Step 4: 提交**

```bash
git add scripts/plot_isotope.py && git commit -m "feat: add Sr-Nd and Pb-Pb isotope diagram templates"
```

---

### Task 12: SKILL.md

**Files:**
- Create: `SKILL.md`

- [ ] **Step 1: 写 SKILL.md（description 为单行，≤1024 字符）**

````markdown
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
````

- [ ] **Step 2: 校验（skill-creator 检查单）**

- `SKILL.md` 存在；frontmatter 以 `---` 起止；`name: geochem-skill` 符合 `^[a-z0-9-]+$`
- `description` 单行 ≤1024 字符（用 python 检查：`len` 两行内拼接后 ≤1024）
- 正文 <500 行；无 `TODO:` 残留
Run: `.venv/Scripts/python -c "s=open('SKILL.md',encoding='utf-8').read(); fm=s.split('---')[1]; d=[l for l in fm.splitlines() if l.startswith('description:')][0]; print('desc len:', len(d)); print('body lines:', s.count(chr(10)))"`
Expected: desc len < 1100（含前缀），body lines < 500。

- [ ] **Step 3: 提交**

```bash
git add SKILL.md && git commit -m "feat: add geochem-skill SKILL.md definition"
```

---

### Task 13: GitHub 仓库创建与推送

**Files:** 无（远端操作）

**Interfaces:**
- Consumes: Task 1 的 gh 认证与 git 代理配置

- [ ] **Step 1: 检查工作区状态**

Run: `cd /d/geochem-skill && git status && git log --oneline | head -15`
Expected: 干净工作区；≥10 个提交。

- [ ] **Step 2: 创建公开仓库并推送**

```bash
cd /d/geochem-skill && gh repo create geochem-skill --public --source=. --remote=origin --push
```
Expected: 创建 `github.com/<GITHUB_USER>/geochem-skill` 并推送成功。若 `--push` 因代理问题失败，先 `git push -u origin main` 重试（代理已在 Task 1 配置为全局）。

- [ ] **Step 3: 验证远端**

Run: `gh repo view geochem-skill --json nameWithOwner,visibility,url --jq .`
Expected: `{"nameWithOwner": "<GITHUB_USER>/geochem-skill", "visibility": "PUBLIC", ...}`。

- [ ] **Step 4: 检查线上文件**

Run: `gh api repos/<GITHUB_USER>/geochem-skill/contents --jq '.[].name'`
Expected: 列出 SKILL.md、README.md、LICENSE、references/、scripts/、data/、docs/。

---

### Task 14: 本地安装到 Qoder 并端到端验证

**Files:**
- Create: `C:\Users\admin\.qoder-cn\skills\geochem-skill\`（Qoder 用户级技能目录，skill-creator 规定路径）

- [ ] **Step 1: 复制 skill 文件到用户技能目录**

```bash
mkdir -p /c/Users/admin/.qoder-cn/skills/geochem-skill && cp -r SKILL.md references scripts data /c/Users/admin/.qoder-cn/skills/geochem-skill/
```
（不复制 .git、.venv、docs、output。README/LICENSE 属仓库文档，skill 包内不放，符合 skill-creator "No extraneous files" 要求。）

- [ ] **Step 2: 端到端冒烟测试（用已安装副本的模板在全新目录跑一次）**

Run: `cd /d/geochem-skill && .venv/Scripts/python scripts/plot_major.py data/demo.xlsx --output output && .venv/Scripts/python scripts/plot_trace.py data/demo.xlsx --diagram ree --output output && .venv/Scripts/python scripts/plot_discrimination.py data/demo.xlsx --diagram rb_ynb --output output && .venv/Scripts/python scripts/plot_isotope.py data/demo.xlsx --diagram srnd --output output`
Expected: 4 组 saved 输出，无异常。

- [ ] **Step 3: 清理测试输出并最终提交（如有变更）**

```bash
rm -rf output && git status --short && git add -A && git commit -m "chore: final cleanup" && git push
```

- [ ] **Step 4: 告知用户启用方式**

向用户说明：重启会话或执行 `/skills reload`；然后可在对话中直接说"画 TAS 图"并附数据路径；独立运行方式见 README。

---

## Self-Review

**Spec coverage:**
- 主量（TAS/Harker）→ Task 8 ✓；REE/蛛网图 → Task 9 ✓；判别图 → Task 10 ✓；同位素 → Task 11 ✓
- Excel 数据 → 全部脚本用 pd.read_excel ✓；对话式工作流 → SKILL.md（Task 12）✓
- SCI 风格/300dpi+PDF → geochem_style.py + style-guide ✓；GitHub 公开仓库 → Task 13 ✓
- 本地 Qoder 可用 → Task 14 ✓；设计偏差（P&N 1979 → P&C 1973 + P&G 1977）在 Global Constraints 注明 ✓

**Placeholder scan:** 无 TBD/TODO；所有代码与数据完整内嵌。

**Type consistency:** `geochem_style.apply_style()` / `save_figure(fig, name, outdir, base)` 签名在 Task 8 定义、Task 9–11 使用一致；`--group-col`/`--output` 参数名四个脚本一致；字段字典键（rb_ynb 等）在 Task 5 文档与 Task 10 脚本一致。
