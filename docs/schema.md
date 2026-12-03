# SiC 溶液生长数据集 · 数据字典（Schema）

数据集：`data/cases.csv`（**754 行 × 55 列**）。每行 = 一篇论文 × 一个生长配置（case）。
文件格式：UTF-8（含 BOM）编码、逗号分隔的 CSV；含逗号、引号或换行的字段值按标准 CSV 引号规则（RFC 4180）包裹，可用任何标准 CSV 解析器（Python `csv`、R `read.csv`、pandas）直接读取。
语义约定：**所有字段缺失留空 `""`，不补零；二元定性字段只认正文明确陈述，未提及≠无（留空）。**

数值字段说明：标为 `float` 的字段在原文给出区间时，以区间文本保留（如 `1750-1850`、`5e5-2e6`、`15~25`），不强制拆分为单值；需要数值建模时请按 `float` 解析，区间值需自行处理或剔除。

## 数值字段取值说明

数值字段可能以文本形式给出范围（如 `1750-1850`）、半定量符号（如 `<100`），或在原文无数字时给出简短定性描述；表中类型为名义类型，空值一律表示“未报告”。

## A. 记录标识

| 字段 | 类型 | 说明 |
|---|---|---|
| `case_id` | str | 唯一 case 标识，形如 `P478-C8`（paper-case） |
| `paper_id` | str | 论文标识，对应 `data/index_master.csv` |
| `doi` | str | 论文 DOI（小写，无 `https://doi.org/` 前缀） |
| `first_author` | str | 第一作者姓名（多为全名，少数仅为姓氏） |
| `year` | int | 发表年份 |
| `journal` | str | 期刊名 |
| `group` | str | 课题组/机构（预留，发布表中为空） |

## B. 配置

| 字段 | 类型 | 说明 |
|---|---|---|
| `config_name` | str | 参数扫描 case 的变量短标签（如 `D=200`、`w=50`、`15% Nd`）；单配置论文留空 |
| `scope` | str | `paper`（整篇一个配置）/ `case`（多个配置之一） |

## C. 生长条件

| 字段 | 类型 | 单位 | 说明 |
|---|---|---|---|
| `solvent` | cat | — | 主体溶剂：`Si` / `Si-Cr` / `Si-Ti` / `Si-Fe` / `Si-Al` / `Si-Nd` / `Si-Pr` / `Si-La` / `Si-Ce` / `Si-Sc` / `other` |
| `additive` | str | — | 添加剂及浓度原文（如 `Al 4 at%`、`Cr 40 at% + Al 4 at%`） |
| `solvent_full` | str | — | 完整溶剂体系（基溶剂+全部组元，如 `Si-Cr-Al`、`Si-Cr-Al-Ce`）；`other` = 未归一化的非标准溶剂；空白 = 未报告溶剂 |
| `T_setpoint_C` | float | °C | 生长设定/名义温度 |
| `delta_T_K` | float / range-text | K | 温差（单值，或区间文本如 `3-5`；**文献无统一符号约定**，正/负含义按原文，不做归一） |
| `delta_T_source` | cat | — | ΔT 来源：`text` / `figure` / `thermocouple` / `simulation` / `derived` |
| `T_wall_C` | float | °C | 坩埚壁/热区温度 |
| `T_int_center_C` | float | °C | 界面/中心温度 |
| `rot_crystal_rpm` | float | rpm | 籽晶转速（负=反向） |
| `rot_crucible_rpm` | float | rpm | 坩埚转速 |
| `solution_height_mm` | float | mm | 溶液高度 |
| `crystal_diameter_mm` | float | mm | 晶体直径 |
| `offcut_deg` | float | ° | 籽晶偏角（on-axis=0） |
| `polarity` | cat | — | 生长面：`Si-face` / `C-face` / `m-face` / `(10-12)` 等 |
| `pressure_pa` | float | Pa | 气压（惰性气氛） |
| `crucible_type` | cat | — | `graphite` / `SiC-coated` / `other` 等 |
| `growth_time_h` | float | h | 生长时长 |

## D. 生长速率

| 字段 | 类型 | 单位 | 说明 |
|---|---|---|---|
| `growth_rate_um_per_h` | float / range-text | µm/h | 平均/名义生长速率（数值，或区间文本，**统一用 `X-Y` 格式**，如 `140-1920`） |
| `rate_peak_um_per_h` | float | µm/h | 峰值速率 |
| `rate_edge_um_per_h` | float | µm/h | 边缘速率 |
| `rate_uniformity` | float | — | 均匀性（边缘/峰值 或 标准差），多在图中需数字化 |
| `rate_source` | cat | — | `text` / `figure` / `table` / `derived`（厚度÷时间）/ `relative-only` / `simulation` / `none` |
| `rate_note` | str | — | 速率口径、区间、单位换算备注 |
| `interface_shape` | cat | — | `flat` / `convex` / `concave` / `wavy` |

## E. 结晶学与缺陷结果（字段取值 1/0/improved/空）

> **二值缺陷字段取值（2026 重判后）**：`1` = 该缺陷作为**负面结果**存在（明确报告有、且未被改善）；`0` = 明确无该缺陷；`improved` = 该缺陷被新溶剂/新设计**显著改善或抑制**（从原 `1` 重判而来，不记入负样本）；空白 = 未报告。此改动用于消除"改善类论文被误判为存在缺陷"的报告偏倚。

| 字段 | 类型 | 含义（=1） |
|---|---|---|
| `step_bunching_present` | bin | 出现台阶束化/宏台阶 |
| `surface_rough_reported` | bin | 表面粗糙（非镜面） |
| `solvent_inclusion` | bin | 出现溶剂包裹 |
| `solvent_inclusion_density` | str | 包裹密度（原文值或定性描述） |
| `polytype_inclusion` | bin | 出现异质多型夹杂（4H 里混 3C/6H/15R 等） |
| `polytype` | cat | 主晶型：`4H` / `6H` / `3C` / `15R` / `2H` / `mixed` |
| `micropipe` | bin | 微管 |
| `micropipe_density` | str | 微管密度（cm⁻² 等） |
| `TSD` | bin | 螺纹穿透位错 |
| `TSD_density` | str | TSD 密度 |
| `BPD` | bin | 基面位错 |
| `BPD_density` | str | BPD 密度 |
| `stacking_fault` | bin | 层错 |
| `crack` | bin | 开裂 |

**二元编码规则**：`1`=正文明确陈述"有"，`0`=明确陈述"无/未观察到"，空=未提及（≠无）。每个 0/1 均在 `notes` 附原文关键词+页码。

## F. 电学/结构表征

| 字段 | 类型 | 单位 | 说明 |
|---|---|---|---|
| `doping_type` | cat | — | `n` / `p` / `semi-insulating` / `undoped` |
| `carrier_cm3` | float | cm⁻³ | 载流子浓度 |
| `resistivity_ohm_cm` | float | Ω·cm | 电阻率 |
| `XRD_FWHM_arcsec` | float | arcsec | 摇摆曲线半高宽 |

## G. 质量与溯源

| 字段 | 类型 | 说明 |
|---|---|---|
| `quality_grade` | cat | 数据完整度：`A`（速率+ΔT+缺陷齐全）/ `B`（有速率或主要定性项）/ `C`（支持性/无生长数据）/ 空白（未分级） |
| `notes` | str | 编码证据：原文关键词+页码、口径说明、单位换算 |
| `coder1` | str | 第一编码员（预留，发布表中为空） |
| `coder2` | str | 第二编码员（预留；双编码取值在 `kappa_fulltext*.json`） |

## 关键口径

1. **速率口径不统一**：正文均值、厚度÷时间、图峰值、仿真有效速率混存；`rate_source` 区分，仿真速率在分析中已剔除。
2. **ΔT 无统一符号约定**：报告 ΔT 的 96 个 case 中 8 个为负（籽晶−碳源）、78 个为正（碳源−籽晶）、1 个为零、9 个以区间给出；跨论文 ΔT 不可直接比较。
3. **负样本**：缺陷类字段 = 晶体生长的"杂质相"（负样本）；754 例中 52% 记录至少一个非理想结果（在有结果字段的 529 例中占 75%）。

## 版本与更新日志

**v1.0.0**（2026-12）：首次发布。
- 数据校验阶段发现 8 个 case 的生长温度误存为开尔文，已换算为 °C 并修正：
  `P041-C2`、`P158-C1`、`P313-C1`–`P313-C4`、`P317-C1`、`P429-C4`。
- 速率字段统一为 µm/h（`growth_rate_um_per_h` / `rate_peak_um_per_h` / `rate_edge_um_per_h`）。
- 溶剂字段完成归一化（`Si-Sc`、`Si-Al` 等漏分类已修正）。
