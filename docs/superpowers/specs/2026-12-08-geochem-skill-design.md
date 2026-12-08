# geochem-skill 设计文档

日期：2026-12-08
状态：已批准（用户在对话中确认设计并同意执行）

## 目标

创建一个名为 `geochem-skill` 的 Qoder skill，托管于公开 GitHub 仓库。用户自行处理实验数据（Excel .xlsx 格式），在 Qoder 对话中触发该 skill，由 AI 按 skill 规范读取数据、编写 Python 代码并生成 SCI 期刊风格的地球化学图件。

## 需求摘要（对话确认）

- 图件类型：主量元素图解（TAS、Harker）、稀土/微量元素蛛网图（REE 配分模式图、PM 标准化蛛网图）、构造判别图解（Pearce 系列）、同位素图解（Sr-Nd、Pb-Pb）
- 数据格式：Excel (.xlsx)，每行一个样品，列名为标准元素符号/氧化物
- 使用方式：对话式——AI 按 skill 流程代写代码出图
- 图件风格：英文标注，SCI 期刊风，默认导出 300 dpi PNG + PDF 矢量图
- GitHub：公开仓库，名称 `geochem-skill`；账号邮箱 2478998940@qq.com（Chrome 已登录）
- 本地路径：`D:\geochem-skill`

## 技术选型

候选方案：
- A（选定）：matplotlib + pandas + numpy + openpyxl。所有判别图边界与标准化数据内置在 references/。可控性最强、依赖最少、期刊排版完全掌控。
- B：pyrolite 库。自带 TAS/REE 模板，但依赖较重、维护滞后、定制受限。不采用。
- C：A 为主 + 可选 pyrolite。首版不采用，保持简单。

Python 环境：`D:\geochem-skill\.venv` 虚拟环境（系统 Python 3.12，C:\Program Files\Python312）。本机 Miniconda 目录不完整（无 conda.exe），故用 venv。SKILL.md 规定统一使用 `.venv\Scripts\python`。

## 仓库结构

```
geochem-skill/
├── SKILL.md                # skill 定义：触发条件、对话式工作流程
├── README.md               # 简介与安装说明
├── LICENSE                 # MIT
├── references/             # AI 出图时查阅的知识库
│   ├── normalization.md    # 标准化值（球粒陨石 CI、原始地幔 PM、CHUR/DM 参数）
│   ├── diagram-fields.md   # TAS/判别图边界坐标与出处文献
│   └── style-guide.md      # SCI 期刊级出图规范
├── templates/              # 4 类图件的参考代码模板（AI 参照改编，保证一致性）
│   ├── plot_major.py       # TAS + Harker
│   ├── plot_trace.py       # REE 配分模式图 + 微量元素蛛网图
│   ├── plot_discrimination.py  # 构造判别图
│   └── plot_isotope.py     # Sr-Nd、Pb-Pb 图解
└── data/demo.xlsx          # 演示数据，建好后立刻可测试
```

## SKILL.md 工作流

触发词：TAS / Harker / 蛛网图 / REE / 判别图 / 同位素图 / 地球化学图等。

1. 读取用户指定的 Excel → 打印列名、样品数、缺失值检查 → 与用户确认列名映射
2. 确认图件类型、样品分组（颜色/符号）、标准化基准（CI/PM/Boynton 可选）
3. 参照 templates/ 编写绘图代码 → 生成预览 PNG → 用户确认
4. 导出 300 dpi PNG + PDF，命名规范 `<图类型>_<数据文件名>.png/.pdf`

## 图件规范要点

- 主量：TAS（Le Bas 1986 火山岩分类 + Middlemost 1994 深成岩分类可选）、Harker（SiO2 为 x 轴多子图）
- 稀土：球粒陨石 CI 标准化（Sun & McDonough 1989 / Boynton 1984 可选），log y 轴，La→Lu
- 微量元素：原始地幔 PM 标准化（Sun & McDonough 1989），按不相容性递减排序
- 判别图：Pearce 1996 花岗岩（Y-Nb、Yb-Ta、Rb-Y+Nb、Rb-Yb+Ta）、Pearce & Norry 1979 玄武岩（Zr-Ti、Zr/Y-Zr），边界坐标内置
- 同位素：Sr-Nd（87Sr/86Sr vs 143Nd/144Nd，含 εNd 计算与 CHUR/DM 参考线）、Pb-Pb（207Pb/204Pb vs 206Pb/204Pb + NHRL），支持可选年龄列做初始值校正
- 排版：serif 字体（Times New Roman → STIXGeneral 回退）、坐标轴标签带单位（wt.% / ppm / 比值）、图例、300 dpi PNG + PDF 双格式

## GitHub 配置步骤

1. 安装 gh CLI（winget，后台进行）
2. `gh auth login` 浏览器授权（用户 Chrome 已登录，配合输码一次）
3. 从 `gh api user` 获取 GitHub 用户名，配置 git user.name/email
4. 本地 git init、提交全部文件
5. `gh repo create geochem-skill --public --source . --push`

## 验证方案

- 用 data/demo.xlsx（含主量、微量、同位素列）逐一运行 4 个模板脚本
- 检查 PNG/PDF 正常生成、图面要素齐全（坐标轴、图例、边界场、标注）
- 推送后检查 GitHub 仓库内容完整

## 本地安装

- 将 SKILL.md 所在目录安装到 Qoder 个人技能目录（实施时确认 Qoder 技能发现机制），使对话中可直接触发
