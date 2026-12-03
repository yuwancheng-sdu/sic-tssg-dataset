# TSSG-SiC 文献编码手册（coding manual）

本文档定义：从一篇 TSSG-SiC 论文里**提取什么、怎么判、判不了的怎么办**。
配套文件：`data/cases.csv`（一行 = 一个 case）、`data/index.csv`（一篇 = 一行登记）。
> 旧目录 `../s2/` 已弃用，本项目此后一律在 `tssg/` 内操作。

---

## 1. 分析单元（case）

- **一个 case = 一个 (论文 × 配置)**。一个论文可以拆出多个 case。
- **拆 case 规则**：
  1. 论文对某个工艺输入做扫描、且对每个取值报了输出（例如“生长速率 vs 转速”表格、4 个线圈位置各一张温场图）→ **每个取值一个 case**，`config_name` 写清是哪个取值。
  2. 只给了多张温场图（每配置一张）但速率只报一次 → **主 case 拿速率**，其余 case 只填 ΔT 等输入、输出留空，`scope=case`，进审计计数（N3），不进 Pareto。
  3. 某个结论是整篇全局性的（如“观察到包裹”未按配置拆分）→ 填到**主 case**，`scope=paper`。

---

## 2. 字段优先级

**必填（core）**：solvent、additive、rot_crystal_rpm、offcut_deg、polarity、crystal_diameter_mm，以及输出里**报了的**那一两个（rate / step_bunching_present / surface_rough_reported / solvent_inclusion / polytype_inclusion / polytype）。

**选填（optional，报了才填）**：其余全部。**没报就留空，绝不补零。**

### 输入字段

| 字段 | 说明 |
|---|---|
| solvent | 主溶剂：Si / Si-Cr / Si-Fe / Si-Nd / Si-Ti / Si-Al / Si-Pr / Si-Ce / Si-La / Si-Sc / other |
| additive | 添加剂及含量，如 `Cr 40 at%`、`Al 1 at%`（无逗号） |
| T_setpoint_C | 设定温度或坩埚温度，℃ |
| delta_T_K | 坩埚侧与界面温差，K |
| delta_T_source | text / figure / thermocouple / simulation / derived / na |
| T_wall_C, T_int_center_C | 云图提取的坩埚内壁、界面中心温度 |
| rot_crystal_rpm, rot_crucible_rpm | 转速；坩埚反向记为负 |
| solution_height_mm, crystal_diameter_mm | 溶液高度、晶体直径 |
| offcut_deg, polarity | 偏角（度）；Si-face / C-face |
| pressure_pa | 炉压，统一记 Pa（原文其它单位自行换算） |
| crucible_type | graphite / SiC-coated / SiC-C gradient / porous graphite / other |
| growth_time_h | 生长时长，小时 |

### 输出字段（每个都带类型）

| 字段 | 类型 | 说明 |
|---|---|---|
| growth_rate_um_per_h | 数值 | 生长速率**均值**，µm/h（headline，Pareto 的"速率"轴用） |
| rate_peak_um_per_h | 数值 | 峰值（通常中心） |
| rate_edge_um_per_h | 数值 | 边缘值 |
| rate_uniformity | 数值 | 边缘/峰值，0–1，越接近 1 越平 |
| interface_shape | 类别 | convex(凸向熔体)/flat/concave/wavy/faceted，判断不了留空 |
| step_bunching_present | 二元 | 见 §3 |
| surface_rough_reported | 二元 | 见 §3 |
| solvent_inclusion | 二元 | 见 §3 |
| solvent_inclusion_density | 数值 | 包裹密度（若给出） |
| polytype_inclusion | 二元 | 见 §3 |
| polytype | 类别 | 4H / 3C / 6H / mixed |
| micropipe / micropipe_density | 二元 / 数值 | 微管有无及密度 |
| TSD / TSD_density | 二元 / 数值 | 螺纹位错 |
| BPD / BPD_density | 二元 / 数值 | 基平面位错 |
| stacking_fault | 二元 | 层错 |
| crack | 二元 | 开裂 |
| doping_type | 类别 | N / Al / B / undoped |
| carrier_cm3, resistivity_ohm_cm | 数值 | 载流子浓度、电阻率 |
| XRD_FWHM_arcsec | 数值 | 摇摆曲线半峰宽 |

**速率取值与存档**

- `rate_source` 取值：`text` / `table` / `figure-auto`（脚本自动抠） / `figure-manual`（人读） / `relative-only`（只有相对倍数，不进回归） / `none`。
- 完整速率轮廓另存 `data/rate_profiles.csv`（`case_id, paper_id, fig, position_mm, rate_um_per_h, source`），主表只放上面四个汇总数。
- 数字优先绝对 µm/h；只有相对值的标 `relative-only` 并在分析里单独处理。

---

## 3. 核心编码规则（κ 计分的四个二元变量）

> **总原则：只依据“明确陈述或图上明确可见”，不推断。拿不准 = 留空并在 notes 写 ambiguous。**
> **“未提及”永远不等于“无”**——这条本身就是审计结论的一部分，直接写进论文。
> **只认正文文字，不认“我从图上看出来的”**：图上的形态观察单独记录、不进模型，否则又引入看图判粗糙的主观性。

### step_bunching_present（0/1）

- **1**：正文明确出现 step bunching / macrostep(s) / 台阶束化 / 宏台阶（针对所生长晶体）。
- **0**：明确说无台阶束化 / 无宏台阶 / smooth step flow。
- **空白**：未提及。

### surface_rough_reported（0/1）

- **1**：明确出现 rough / roughened / 表面粗糙（针对所生长晶体）。
- **0**：明确 smooth / mirror-like / specular / 平坦 / 光滑。
- **空白**：未提及。

### solvent_inclusion（0/1）

- **1**：出现 solvent inclusion / Si inclusion / Si droplet / 溶媒包裹 / 溶剂包裹 / 硅包裹，或图中有液滴。
- **0**：明确 inclusion-free / no inclusions / 无包裹。
- **空白**：未提及。

### polytype_inclusion（0/1）

- **1**：出现 3C inclusion / 3C-SiC / 6H inclusion / polytype inclusion / polytype mixing / 混合多型 / 多型夹杂。
- **0**：明确 pure 4H / single polytype / 单一晶型。
- **空白**：未提及。

> 每个标 1 的字段，`notes` 必须贴**原文关键词 + 页码**；标 0 的贴“明确无”的依据。这就是 κ 的客观证据链。

---

## 4. 质量分级（每 case）

- **A**：有 ΔT（任何来源）+ 至少一个数值输出（rate 或缺陷密度）+ solvent + 转速 + 偏角/极性。
- **B**：缺 ΔT 或缺一个输入，但有核心输出。
- **C**：仅定性，无数值输出；只在审计计数里用，不进 Pareto。

---

## 5. 双人标注与 κ

1. 两名编码者**独立**对 `step_bunching_present`、`surface_rough_reported`、`solvent_inclusion`、`polytype_inclusion` 四个二元变量编码，覆盖**至少 20%、目标 100%** 的 case。
2. 报告 **Cohen's κ** 与一致率；分歧逐条讨论裁决，`notes` 记录裁决理由。
3. κ < 0.6 说明 rubric 有歧义，先改手册再重标。

---

## 6. 常见歧义与裁决

- “rough” 出现在实验部分 vs 讨论部分 → 以**结果/结论**为准，讨论里的评价只做旁证。
- 图上有液滴但正文没提 → 标 1，`notes` 注明“figure only”，且单独统计（不并入正文文字来源的那批）。
- 多型夹杂只写了“3C”没写 inclusion → 看上下文；拿不准留空。
- 同一论文不同 case 共享的全局结论 → `scope=paper`，只挂在主 case。
- 数值型宏台阶高度等罕见量 → 记入 `notes`，不单独设列。

---

## 7. “缺失即信息”记录

每篇登记时，在 `index.csv` 的 notes 里记录**核心字段缺失情况**，例如：
`缺ΔT；缺生长时长；有rate但无温度场`。
这些缺失计数最终汇总成审计部分（“报告缺口”）的证据。
