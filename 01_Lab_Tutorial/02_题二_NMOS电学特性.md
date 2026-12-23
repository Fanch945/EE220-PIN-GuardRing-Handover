# 第 2 册 · 题二：基于 ATLAS 的 NMOS 器件直流特性仿真

> 对应任务书：**题二 NMOS 晶体管（电学特性）**｜工具：ATLAS + TonyPlot
> 参考 deck：`t2_atlas_nmos_iv.in`（**未实跑**，按本册做时边做边核对检查点）
> 前置：题一产出的 `t1_nmos.str`（四电极），且**必须先通过 §2 的"冒烟检查"**

---

## 1 一句话目标 + 学完你会什么

**一句话**：把题一"做"出来的 NMOS 结构接上电源，扫出**输出特性曲线族**（Id–Vds，多条 Vgs）和**转移特性**（Id–Vgs），并从中**提取阈值电压 Vth**，最后用理论公式解释这些曲线。

学完你会：

1. 看懂 `init infile=` 载入结构后发生了什么（读入网格/掺杂/电极）；
2. 会挑物理模型并说出每个模型"模拟什么物理"（迁移率、复合、禁带变窄）；
3. 理解 `solve / log / outf / load / tonyplot -overlay` 这套"多次扫描 → 多条曲线"的组织方式；
4. 会提取 Vth（并知道**不同口径结果不同，必须写清**）；
5. 会用**平方律、Vth 公式**与仿真结果对照，写出差异分析。

---

## 2 ⚠️ 先做"冒烟检查"：确认 `t1_nmos.str` 真能开关（3 分钟）

> 本机 2026-12-15 实测：题一的结构能跑通、ATLAS 也能读入，但 **Id 不随 Vg 变化**（详见题一教程 §9）。
> 在这种结构上做本题的 I–V 扫描，只会得到"电阻曲线"。所以**动手前先花 3 分钟测一下**：

```deck
go atlas
init infile=t1_nmos.str
models conmob fldmob srh auger bgn
method newton trap maxtrap=6
solve init
solve vdrain=0.1
solve vgate=0.0
solve vgate=1.0
quit
```

在输出窗里找 `Electrode` 表，比较 `Vg=0` 与 `Vg=1` 两行的 **`drain Jt(A/um)`**：

| 结果 | 判断 | 下一步 |
|---|---|---|
| Vg=1 的电流明显大于 Vg=0（比如 ≥10 倍，或 Vg=0 时接近 0） | ✅ 有栅控，可以继续本题 | 往下走 |
| 两个电流几乎一样（如都 ≈6.7e-4 A/μm） | ❌ 栅没控制住 | **停**，按题一 §9 的四步排查（先看 Net Doping 云图） |
| Vg=0 就很大且不随 Vg 变、Id–Vd 线性 | ❌ 源漏"电阻直通" | 同上，多半是注入掩模/结深问题 |

**为什么值得花这 3 分钟**：本题所有结论都建立在"结构是一颗能开关的 MOSFET"上；结构不对，你扫的曲线全是"电阻的 I–V"，后面 Vth 也提取不出来，白跑几轮扫描。

---

## 3 任务书要求 → 交付物

> 任务书（题二）：加载题一生成的 NMOS 结构文件，选用合适的迁移率与复合模型并配置界面态密度；(1) 不同 Vgs 下扫 Vds → 叠加绘制 Id–Vds 输出特性曲线族，分析截止区/线性区/饱和区；(2) 恒定 Vds 扫 Vgs → Id–Vgs 转移特性，提取阈值电压 Vth。

| # | 交付物 | 产物文件 | 验收标准 |
|---|---|---|---|
| 1 | 输出特性曲线族图 | `t2_idvds_family.png` | 多条曲线按 Vgs 标注；单调分离；纵轴标 `A/μm` |
| 2 | 每个栅压一份 log | `t2_idvds_vg10.log`、`vg15`、`vg20` | 每条曲线都有独立 log |
| 3 | 转移特性图 | `t2_idvgs.png` | Id–Vgs 完整；对数纵轴更佳；标出 Vth |
| 4 | 转移特性 log | `t2_idvgs.log` | `log outf=` 在 `solve` 之前 |
| 5 | Vth 数值与口径 | 报告表格 | 写明定义（恒定电流法/最大斜率法）与数值 |
| 6 | 模型说明 | 报告 §模型 | 逐项说明为什么选 conmob/fldmob/srh/auger/bgn 与 qf |
| 7 | 区域分析 | 报告 §曲线 | 指出截止/线性/饱和区在图上对应哪段 |

---

## 4 物理背景（萌新版）

### 4.1 MOSFET 怎么"开关"

- P 型衬底上有两个 n+ 区（源、漏），中间是沟道；沟道上方隔薄氧化层放着栅极。
- **Vgs 为正且超过 Vth**：栅极电场把电子吸到沟道表面 → 形成 N 型导电沟道 → 源漏之间导通。
- **Vds** 把电子从源拉到漏 → 形成漏电流 Id。
- **三区**（以固定 Vgs 扫 Vds 看）：
  - **截止区**（Vgs<Vth）：几乎没电流；
  - **线性区**（Vds 小，Vds < Vgs−Vth）：沟道均匀，Id ≈ (W/L)·μn·Cox·(Vgs−Vth)·Vds —— 像电阻；
  - **饱和区**（Vds > Vgs−Vth）：漏端沟道夹断，Id 基本不随 Vds 变（一阶平方律：Id ≈ (W/2L)·μn·Cox·(Vgs−Vth)²）。
- **Vth 的物理意义**：沟道刚好"反型"所需的栅压。它由**栅功函数/固定电荷（VFB）、衬底掺杂、栅氧厚度（Cox）**决定：

```
Vth = VFB + 2φF + sqrt(2·ε_s·q·N_A·(2φF)) / C_ox
φF = (kT/q) ln(N_A/n_i)        C_ox = ε_ox / t_ox
```

- **体效应**：源极电位不为 0 时（本题源接地，所以不明显），Vth 会升高。

### 4.2 二维仿真里的"电流单位"

ATLAS 的二维结构在"深度方向"被当作 1 μm，所以**电流是线密度 A/μm**（电压 V/μm，电容 F/μm）。
报告里写 Id 必须标 `A/μm`；要换算成实际器件再乘宽度 W（μm）。

---

## 5 软件地图：ATLAS 在这一题怎么用

| 你要做的事 | ATLAS 语句 | 说明 |
|---|---|---|
| 载入题一的结构 | `init infile=t1_nmos.str` | 读入网格、掺杂、电极名（**不需要再写 `mesh`**） |
| 选物理模型 | `models conmob fldmob srh auger bgn` | 见 §6 Step 2 逐个解释 |
| 设界面态 | `interface qf=3e10 s.n=1e4 s.p=1e4` | 等效界面电荷/复合速度 |
| 数值方法 | `method newton trap maxtrap=6` | Newton 迭代 + 步长折半（trap） |
| 解初始状态 | `solve init` | 所有电极 0 V 的平衡解 |
| 加偏压并扫描 | `solve vdrain=0 vstep=0.1 vfinal=3 name=drain` | 从 0 扫到 3 V，步长 0.1 |
| 存某个偏压的解 | `solve vgate=1.0 outf=t2_vg10.str` | 存成结构文件，后面 `load` 回来复用 |
| 写曲线日志 | `log outf=xxx.log` … `log off` | 扫描过程中每个点的端电流都记下来 |
| 把解读回 | `load infile=t2_vg10.str` | 回到该栅压状态 |
| 出图 | `tonyplot -overlay a.log b.log c.log` | 多条曲线叠一张图 |
| 提取参数 | `extract …` | 取 Vth 等（只在 DeckBuild 生效） |

TonyPlot 里：
- `Plot → Display`：选横纵坐标（X: Vdrain / Vgate；Y: `-Id` 或 `Id` 注意符号）；
- 用 `Marker`、`Label` 标注 Vgs、Vth；
- `File → Export → Image/Data` 导 PNG / CSV；`File → Save Set Files` 存 `.set`。

> 符号约定：ATLAS 里 `i."drain"` 常为负（电流流出漏极的符号约定），画图时取 `-Id` 或 `abs(Id)` 得到正的漏电流；报告里说清楚。

---

## 6 分步操作

### Step 1：载入结构，先看 ATLAS 读到了什么

```deck
go atlas
init infile=t1_nmos.str
```

**Run 后看输出窗**：

```
Reading MASTER format file t1_nmos.str from ATHENA.
 Read 5932 nodes.
 Read 11526 triangles.
 Read 6 regions.
 Read 4 electrodes.
Electrode geometry information:
  No.  Name       x.min      x.max      y.min      y.max
    1 gate        3.500E-01  1.650E+00 -2.851E-01 -6.911E-02
    2 source      0.000E+00  2.800E-01 -7.755E-01  6.950E-02
    3 drain       1.720E+00  2.000E+00 -7.755E-01  6.950E-02
    4 substrate   0.000E+00  2.000E+00  2.000E+00  2.000E+00
```

**你要从这段读出三件事**：
1. 节点数 5932 < 20000（OK）；
2. 四个电极的名字与几何范围对得上题一（gate 在 0.35~1.65，source 0~0.28，drain 1.72~2.0）；
3. 网格质量：`Obtuse triangles` 占比（本结构约 2.6%）——过高时收敛会变差。

**不对怎么办**：报 "Read 3 electrodes" 或名字不对 → 回题一检查 `electrode` 是否都成功（`Electrode is set`）。

---

### Step 2：物理模型——逐个说清"它在模拟什么"

```deck
models conmob fldmob srh auger bgn
```

| 模型 | 模拟什么 | 为什么本题要它 | 可用"关掉它"做对照 |
|---|---|---|---|
| `conmob` | 迁移率随**掺杂浓度**升高而下降 | 源漏是重掺杂（5e15 剂量），载流子迁移率会被杂质散射降低 | 关掉 → 电流偏大 |
| `fldmob` | 迁移率随**电场**升高而下降（速度饱和） | 沟道横向电场在 Vds 大时不可忽略 | 关掉 → 饱和区电流偏大 |
| `srh` | Shockley-Read-Hall **复合**（缺陷/陷阱辅助） | 决定亚阈区斜率与漏电；任务书要求"复合模型" | 也可用 `consrh`（浓度依赖寿命） |
| `auger` | **俄歇复合**（三载流子过程） | 重掺杂区（源漏）复合显著 | — |
| `bgn` | **禁带变窄**（重掺杂时有效带隙变小） | 重掺杂区必须开，否则 Vth/电流偏差 | 关掉 → 看 Vth 漂多少（很好的对照） |

> **报告写法**：不要只写"我选了这些模型"。按表格逐行写"这个模型对应什么物理机制、我为什么启用它、关掉它结果差多少"。
> 课程要求是"选用**合适**的迁移率与复合模型"——"合适"体现在你能说出理由并做过对照。

---

### Step 3：界面电荷（`interface`）——注意 `qf` 不是"界面态密度"

```deck
interface qf=3e10 s.n=1e4 s.p=1e4
```

| 参数 | 含义 | 说明 |
|---|---|---|
| `qf` | **固定电荷面密度**（fixed charge，cm⁻²）——ATLAS 的 `interface` 语句里就是它 | **不是**界面态/陷阱密度；正电荷使 Vth 往负方向漂 |
| `s.n` / `s.p` | 电子/空穴的**表面复合速度**（cm/s） | 影响表面复合与亚阈电流；和"陷阱态密度"也不是一回事 |

**阈值漂移公式（带单位，写报告用）**：`ΔVth ≈ −q·ΔQF / Cox`
- QF 用 **cm⁻²**；q=1.6×10⁻¹⁹ C；Cox=εox/tox 用 **F/cm²**（εox=3.45×10⁻¹³ F/cm，tox 用 cm）。
- 例：tox=100 nm=1×10⁻⁵ cm → Cox=3.45×10⁻⁸ F/cm²；ΔQF=1×10¹¹ cm⁻² → qΔQF=1.6×10⁻⁸ C/cm² → **ΔVth≈−0.46 V**（tox=10 nm 时约 −4.6 V）。
- 所以 `qf` 由 3e10 → 1e11（Δ=7e10 cm⁻²）→ |ΔVth|≈0.32 V（tox≈100 nm 时）。**cm⁻² 别写成 cm⁻³**。

> **任务书说"配置界面态密度"怎么理解？** 如果指的是**固定电荷**（ATLAS 的 `interface qf=`），上面就是入口；
> 如果指的是**界面陷阱态**（interface traps，态密度单位 cm⁻²·eV⁻¹，要设能级分布/俘获截面），那要用另外的语句（如 `inttrap`）建模——**`qf` 不是陷阱密度**，两者别混。
> 本册用 `qf`（固定电荷）+ `s.n/s.p`（表面复合速度）做"界面"对照；报告里写清你配的到底是哪一个量。

**建议做的对照**：把 `qf` 改成 0 / 1e11，各扫一次 Id–Vgs，按上面的 ΔVth 公式核对（方向 + 数量级）。

---

### Step 4：接触与数值方法

```deck
contact name=substrate
contact name=source
contact name=gate
contact name=drain
method newton trap maxtrap=6
```

- 这几行 `contact` 是对电极接触属性的确认（不写也不影响默认：源/漏/衬底为理想欧姆接触；栅为理想栅接触）。
  想模拟金属功函数影响时，可写成 `contact name=gate workf=4.1` 之类——**改功函数会直接移动 Vth**。
- `method newton`：默认的非线性迭代（Newton）；`trap` 允许偏压步长自动折半；`maxtrap=6` 把折半上限从 4 提到 6（更稳）。
- 如果报 `Bias step cut back more than 4 times` / `max trap more than 4`：不是立刻加大 maxtrap，先看排错表。

---

### Step 5：Id–Vds 输出特性曲线族（核心技巧：一个 Vgs 一份 log）

**先想清楚逻辑**：`log` 文件记录的是"扫描过程中每个点的端电流"。一次 `solve … vfinal=…` 扫描 → 一条曲线。
所以要画"不同 Vgs 的多条 Id–Vds"→ **对每个 Vgs 各扫一次、各写一个 log**，最后 `tonyplot -overlay` 叠起来。

```deck
solve init

solve vgate=1.0 outf=t2_vg10.str
solve vgate=1.5 outf=t2_vg15.str
solve vgate=2.0 outf=t2_vg20.str

load infile=t2_vg10.str
log outf=t2_idvds_vg10.log
solve vdrain=0.0 vstep=0.1 vfinal=3.0 name=drain

load infile=t2_vg15.str
log outf=t2_idvds_vg15.log
solve vdrain=0.0 vstep=0.1 vfinal=3.0 name=drain

load infile=t2_vg20.str
log outf=t2_idvds_vg20.log
solve vdrain=0.0 vstep=0.1 vfinal=3.0 name=drain

log off
tonyplot -overlay t2_idvds_vg10.log t2_idvds_vg15.log t2_idvds_vg20.log
```

**逐步解释**：

| 行 | 作用 | 为什么 |
|---|---|---|
| `solve init` | 求 0 V 平衡解 | 起始状态要收敛 |
| `solve vgate=1.0 outf=t2_vg10.str` | 把栅压加到 1.0 V，并**把该状态的解存成结构文件** | 以后 `load` 回来就是"Vgs=1.0 V 的起点" |
| `load infile=t2_vg10.str` | 读回 Vgs=1.0 V 的状态 | 每个栅压从同一个 Vgs 起点扫 Vds |
| `log outf=t2_idvds_vg10.log` | 开始记录 | **必须放在 `solve` 扫描之前**（否则 log 是空的） |
| `solve vdrain=0 vstep=0.1 vfinal=3 name=drain` | 漏压 0→3 V，步长 0.1 | 得到该 Vgs 的一条 Id–Vds 曲线 |
| `tonyplot -overlay a b c` | 三份 log 叠一张图 | 输出特性曲线族 |

**为什么不能一个 log 里装多条曲线**：log 按"扫描顺序"记录（每行是一个偏压点），多条 Vgs 的扫描是三次独立的过程；必须各存一份再叠加。**这是本题最重要的操作手法。**

**Run 后你应该看到**：三个 log 文件生成；TonyPlot 出现 3 条曲线，Vgs 越大曲线越高，且随 Vd 增大先上升后趋平（线性→饱和）。
- 不对：曲线重合/只有一条 → 检查 `outf=` 与 `load infile=` 顺序；检查 `log` 是否在 `solve` 前。
- 曲线乱/不收敛 → 见 §9 排错。

**出图**：在 TonyPlot 里设 X 轴 `Vdrain`、Y 轴 `-Id`（或 `abs(Id)`）；三条曲线加标注 `Vgs=1.0/1.5/2.0 V`；导 PNG `t2_idvds_family.png`。

---

### Step 6：Id–Vgs 转移特性（固定 Vds，扫 Vgs）

```deck
load infile=t2_vg10.str
solve vdrain=0.1
log outf=t2_idvgs.log
solve vgate=0.0 vstep=0.05 vfinal=2.5 name=gate
log off
tonyplot t2_idvgs.log
```

- 先固定 `vdrain=0.1`（选一个小 Vds，让器件工作在**线性区/饱和区初段**；报告里要写清你选的值与理由）；
- 然后栅压 0→2.5 V，步长 0.05 V；
- 得到 Id–Vgs 曲线；**把纵轴改成对数**更便于看亚阈区、也便于提取 Vth。

> 如果从 0 开始扫不动（0 附近电流极小、数值敏感），可以先 `solve vgate` 给个 0.05~0.1 的初值再扫；或把扫描起点设为 0 但步长小些。

**曲线上要看什么**：
- Vgs<Vth：电流很小（亚阈，对数坐标是直线段）；
- Vgs≈Vth：电流开始快速上升；
- Vgs>Vth：电流随 Vgs 近似线性/平方增长。
- 从曲线上"拐点"或"固定电流点"就能读 Vth。

---

### Step 7：提取 Vth（两种口径，别混用）

```deck
# 口径 A：恒定电流法 —— |Id| = 1e-7 A/μm 时对应的 Vg
#   ⚠ 保留有符号的 Vg（不要对 Vg 取 abs —— 负栅压时会折叠曲线）；电流取 abs(Id) 前先核实原始电流方向
extract name="Vth_cc" x.val from curve(v."gate", abs(i."drain")) where y.val=1e-7

# 口径 B：最大斜率法 —— d|Id|/dVg 最大处切线在 Vg 轴的横截距（手册例 1-36 写法）
#   得到的是 Vintercept，不是 Vth；线性区外推还要减 Vds/2（见下）
extract name="Vintercept" xintercept(maxslope(curve(v."gate", abs(i."drain"))))
```

| 口径 | 怎么算 | 特点 |
|---|---|---|
| 恒定电流法 | 取 Id=某个小电流（如 1e-7 A/μm）时的 Vg | 简单、工程常用；结果依赖电流阈值取多少 |
| 最大斜率（最大跨导）法 | 取 dId/dVg 最大处作切线，与 Vg 轴交点 | 物理上对应"强反型开始"；对噪声/步长敏感 |

- **报告里必须写清用的是哪一种**，并给数值；两种都算一遍更好（可以说明"不同定义差多少"）。
- **别只用 0 V / 1 V 两点估阈值**（那只是初筛，Vth 可能落在区间外）→ 先画覆盖亚阈+导通区的完整转移曲线（如 Vg 0→2.5 V，纵轴 log）。
- **保留有符号的 Vg**：负栅压时对 Vg 取 `abs()` 会把曲线折叠。电流符号按 ATLAS 约定（`i."drain"` 常为负）→ 取 `abs(i."drain")` 前先核实原始方向，报告里写明。
- **线性外推要扣 Vds/2**：小 Vds、长沟道线性区 `Id ∝ (Vgs − Vth − Vds/2)·Vds` → 切线在 Vg 轴的截距 = `Vth + Vds/2` → `Vth = Vintercept − Vds/2`。只给截距就写成 `Vintercept`，别叫 Vth。
- **也可以手动读图**：TonyPlot 里对 Id–Vgs 用 `Marker` 选点、或用 HP4145 线性外推工具（`Tools` 菜单附近）取交点。
- `extract` 只在 DeckBuild 里生效（别用 `exe\atlas.exe` 批处理跑）。

**与理论对照**：

| 量 | 怎么算 | 你该期望什么 |
|---|---|---|
| 2φF | 2·(kT/q)·ln(N_A/n_i)，N_A=1e15 → ≈0.6 V | — |
| Cox | εox/tox；题一 tox≈0.1 μm → Cox≈3.45e-8 F/cm² | 栅氧偏厚 → Cox 小 → 体电荷项贡献大 |
| 体电荷项 | sqrt(2εsqN_A(2φF))/Cox | ≈0.4 V 量级 |
| VFB | 由栅材料功函数 + 界面电荷决定 | 铝/多晶硅栅 + P 衬底常偏负 → Vth 可能偏低甚至 <0 |
| **Vth 期望量级** | VFB + 2φF + 体电荷项 | **0~1 V 之间**；若为负 → 耗尽型（"没做阈值调整注入"的直接后果） |

> 若提取出 Vth<0 或很大：先确认结构（题一电学冒烟过了吗？）、`tox`、`qf`、注入/沟道掺杂，再谈模型。把差异如实写出来即可，别硬凑数值。

---

### Step 8：数据分析与报告

1. **曲线族分析**：从 Id–Vds 上指出三条曲线各自的截止/线性/饱和区，写出饱和电流与 (Vgs−Vth) 的定性关系。
2. **转移特性**：读出 Vth；算亚阈摆幅（可选）：`SS = (d log10 Id / dVg)^-1`（mV/dec，理想 ≈60 mV/dec）。
3. **理论对照表**：把上面"期望值"与仿真值/提取值放一张表，写偏差与原因（栅氧偏厚、模型、界面电荷、阈值调整缺失…）。
4. **模型对照实验**（强烈建议做 1 个）：关掉 `bgn` 或把 `qf` 改 10 倍，看 Vth/电流变化，写一句"界面态/bgn 对 Vth 的影响约 X mV"。

---

## 7 排错表（题二专用）

| 现象 | 原因 | 处理 |
|---|---|---|
| Id 不随 Vg 变 | 结构没有栅控（题一电学问题） | 回题一 §9 排查；先做 §2 冒烟 |
| 曲线族只有一条 / 三条重合 | `outf=` 保存或 `load infile=` 顺序错；`log` 没在 `solve` 前 | 按 Step 5 模板逐行核对 |
| log 文件为空/只有一行 | `log outf` 写在 `solve` 之后 | `log` 必须在扫描之前；`log off` 在扫描之后 |
| 不收敛（`max trap` / `Bias step cut back`） | 步长太大 / 网格 / 初值 | ①`vstep` 减半 ②检查网格 ③`maxtrap=10` ④先 `method gumbo`（Gummel）跑几步再 Newton |
| 饱和区电流一直涨 | Vds 范围不够大 / 沟道调制 / 模型 | 检查是否进入饱和（Vds>Vgs−Vth）；`fldmob` 已开？ |
| Vth 提取不出（extract 报错/无输出） | `extract` 在独立 exe 下被忽略；或曲线范围不包含目标电流 | 在 DeckBuild 里跑；`y.val` 选在曲线覆盖范围内；或手动读图 |
| 电流是负的 | ATLAS 符号约定 | 画 `-Id` / `abs(Id)`；报告里说明 |
| 数值跨度太大（A/μm 到 1e-12） | 未用对数坐标 | Id–Vgs 用 log 纵轴 |

---

## 8 视频讲解要点

1. 一句话：载入题一结构，扫出曲线族+转移特性，提取 Vth（30 s）；
2. 模型：逐项说 conmob/fldmob/srh/auger/bgn 与 qf 的物理含义（1 min）；
3. 演示：为什么一个 Vgs 一个 log、overlay 怎么叠（1.5 min，**这是操作亮点**）；
4. 曲线：指着曲线族讲截止/线性/饱和（1 min）；
5. Vth：讲口径 + 数值 + 与理论公式对比的偏差原因（1.5 min）；
6. 踩坑：不收敛/曲线重合/符号约定（30 s）。

---

## 9 自测题

1. 为什么每个 Vgs 要单独一个 log？一个 log 里放多条曲线行不行？
2. `solve vgate=1.0 outf=t2_vg10.str` 的 `outf=` 存的是什么？后面为什么要 `load` 它？
3. `log outf=` 放在 `solve` 之后会怎样？
4. conmob 与 fldmob 分别模拟什么？关掉会怎样？
5. 界面电荷 qf 增大，Vth 往哪边漂？为什么？
6. Vth 的两种提取口径为什么会有差异？报告里要注意什么？
7. 为什么报告里 Id 一定要写 A/μm？
8. 若 Id–Vg 不随 Vg 变化，你会怎么定位？（说 3 步）

**答案要点**：
1. log 按扫描顺序记录，一次扫描一条曲线；多条 Vgs 是多次独立扫描 → 各自 log，再 `tonyplot -overlay`。
2. 存"该栅压下的结构解（含电势/载流子/电流）"；后面 `load` 回这个状态再从它出发扫 Vds，省去重复加栅压。
3. 扫描过程中不会有记录 → log 为空或只有末点。
4. conmob=迁移率随掺杂降低；fldmob=迁移率随电场降低（速度饱和）。关掉 → 电流偏大、饱和特性变差。
5. qf 为正且增大 → VFB 变负 → Vth 向负方向漂（ΔVth≈−qf/Cox）。
6. 定义不同（电流判据 vs 最大跨导切线）；报告必须固定口径、写清数值来源。
7. 二维仿真的电流是线密度（深度方向按 1 μm 算），不是真实器件总电流。
8. ①看 Net Doping（是否注入铺满/结深穿通）②看栅/氧化层几何 ③怀疑 poly 栅未被当导体（换铝栅对照）；并回题一 §9 对照排查表。

---

下一步 → [`03_题三_PN二极管正偏.md`](03_题三_PN二极管正偏.md)
