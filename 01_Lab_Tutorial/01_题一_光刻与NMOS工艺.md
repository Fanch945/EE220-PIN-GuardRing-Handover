# 第 1 册 · 题一：基于 ATHENA 的 NMOS 器件工艺仿真

> 对应任务书：**题一 NMOS 晶体管（工艺建模）**｜工具：ATHENA + TonyPlot
> 参考 deck：`t1a_litho.in`（只跑光刻）、`t1_athena_nmos.in`（完整流程，自带光刻段）
> 实机状态：两 deck 均已实跑（0 error）；**光刻成像与工艺结构生成已通过**；**电学冒烟未通过**（§9 专门讲怎么查）

---

## 1 一句话目标 + 学完你会什么

**一句话**：用 ATHENA 从一块 P 型硅片"做"出一颗完整 NMOS——先做光刻成像，再走完"氧化→光刻→注入→推结→接触孔→栅→金属→镜像"，最后把它变成一个带 4 个电极、能被 ATLAS 读取的结构文件 `t1_nmos.str`。

学完你会：

1. 看懂 ATHENA deck 的结构：**网格 → 初始衬底 → 工艺步骤 → 结构输出 → 提取**；
2. 会用 `illumination / projection / layout / image` 算一维光强分布，并解释"边缘为什么有过渡区"；
3. 会用 `deposit / expose / bake / develop` 做光刻胶图形，并判断"开口方向对不对"；
4. 会用 `implant` 做双步注入、`diffuse` 做退火推结、`etch/deposit` 做接触孔与栅/金属；
5. 会用 `structure mirror right` 做镜像、用 `electrode` 定义 4 个电极；
6. 会在 TonyPlot 里出**结构网格图、掺杂云图、两条 Cutline**，读懂结深；
7. 能把每个参数、每步操作"翻译成物理/工艺语言"讲给别人听。

---

## 2 任务书原文要求 → 拆成 4 个交付物

> 任务书（题一）：(1) i-line 投影光刻成像与掩模：光源、数值孔径、光瞳滤波器、版图透光区 → 一维光强分布 + 掩模结构文件；
> (2) 工艺流程：二维非均匀网格、<100> P 型衬底、初期热氧化、AZ1350J 旋涂/曝光/后烘/显影、源漏双步磷注入、高温退火与氧化推结、接触孔刻蚀、铝层沉积刻蚀、右镜像、四电极、保存结构；
> (3) 表征：结构网格图、掺杂分布、源/漏纵向与沟道中心 Cutline，标注源漏结深。

对应交付清单（做完就打勾）：

| # | 交付物 | 产物文件 | 验收标准（可核验） |
|---|---|---|---|
| 1 | 掩模光强分布图 | `t1_mask.png`（从 `t1_mask.str` 出） | 能看到"暗→亮"的**过渡区**（不是阶跃）；过渡在 x≈0.35 |
| 2 | 掩模结构文件 | `t1_mask.str` | 能生成；TonyPlot 打开显示 AERIAL IMAGE INTENSITY |
| 3 | 光刻胶图形（中间证据） | `t1_resist.str` | 胶在 x>约 0.35 保留、x<0.35 开口（正性胶） |
| 4 | 器件结构网格图 | `t1_struct_mesh.png`（`t1_nmos.str`） | 显示 Mesh；认出 4 种材料：Si / SiO₂ / PolySi / Al |
| 5 | 掺杂分布图 | `t1_doping.png`（`t1_nmos.str`） | Net Doping 对数色标；n+ 只在两侧、中间沟道是 p 型 |
| 6 | 源/漏纵向 Cutline | `t1_cutline_sd.png` | 沿 x≈0.15 纵向切；标出 Xj 数值 |
| 7 | 沟道中心 Cutline | `t1_cutline_ch.png` | 沿 x=1.0 纵向切；标出表面浓度/Tox |
| 8 | 结构文件 | `t1_nmos.str` | 4 个电极：gate/source/drain/substrate；能被 ATLAS 读入 |
| 9 | 结深、栅氧厚度数值 | 报告表格 | `extract` 的 Xj_source / Xj_drain / Tox_gate |

---

## 3 物理背景（萌新版）

### 3.1 光刻成像：光通过掩模后不是"一刀切"

- 掩模上画了"透光区"和"遮光区"；光经过投影镜头照到硅片上。
- 镜头有**有限数值孔径 NA**，只能收一部分衍射光 → 掩模边缘的光强不是阶跃，而是一条**斜坡**（过渡区）。
- 分辨率 ∝ λ/NA：波长越短（i-line 365 nm 比 g-line 436 nm 短）、NA 越大 → 边缘越陡、线条越细。
- `sigma`（部分相干因子）：σ 越小越"相干"，边缘会有振铃；σ 越大越"非相干"，边缘更平滑。
- 这段的产物是**光强分布**（Aerial Image），它决定后面光刻胶的曝光图样。

### 3.2 光刻胶怎么把光变成"图形"

- **AZ1350J 是正性胶**：**被光照到的地方**曝光后易溶，显影时被洗掉 → 形成"开口"；没照到的地方保留。
- 步骤：涂胶（`deposit name.resist=AZ1350J`）→ 曝光（`expose`）→ 后烘（`bake`）→ 显影（`develop`）。
- 我们让 **x<0.35 透光**：显影后 x<0.35 的胶没了（开口）、x>0.35 有胶 → 之后注入时，胶就是**掩模**：只让 x<0.35 的区域进磷。
- **显影时间是敏感旋钮**：太短开口小；太长连没曝光的胶也溶掉（整层没了 → 注入就"无掩模"了）。**本机实测：time=20 合适，time=60 会溶光**。
- **版图极性**：`layout lay.clear` 画出来的区域在光强图上是**暗**的、没画的才亮（本机实测标定）。所以"要让 x<0.35 透光"→ 把 x>0.35 画成遮光区。

### 3.3 双步注入 + 推结

- 注入：`dose`（剂量，cm⁻²）决定"浓不浓"；`energy`（能量，keV）决定"深不深"。
- **双步**：① 低剂量、低能量（浅）→ 轻掺杂区；② 高剂量、高能量（深）→ 重掺杂源漏接触区。
- 注入后是"挤"在表面的；**高温退火（`diffuse`）**一边激活杂质、一边把它往里"推"（推结），同时生长氧化层（后面当栅氧）。
- 结深 Xj 由"注入能量 + 剂量 + 退火温度/时间"共同决定；**要能讲清"改哪个参数会让结变深"**。

### 3.4 接触孔、栅、金属、镜像、电极

- **接触孔**：把源/漏上方的氧化层刻掉，露出硅 → 以后金属才能碰到硅。
- **多晶硅栅**：在沟道上方淀积一层多晶硅 → 它就是 MOS 的栅极（隔着一层薄氧化层控制沟道）。
- **铝**：镀铝做源/漏的"导电垫"（接触孔上面那块）。
- **右镜像**：工艺仿真只做"左半边"（省一半计算）；`structure mirror right` 把它翻成完整对称的器件。
- **电极**：`electrode` 给某块金属/多晶硅区域起名字（gate/source/drain/substrate），ATLAS 靠这些名字加电压。
  **注意：ATHENA 的 `electrode` 只认金属/多晶硅区域，不能直接点在硅上**（实测会报 `Cannot find the electrode`）。

---

## 4 软件地图：这一题你用到的 ATHENA 模块与菜单

| 工艺动作 | ATHENA 语句/模块 | 在干什么 |
|---|---|---|
| 成像 | `illumination / illum.filter / projection / pupil.filter / layout / image` → **OPTOLITH** | 算一维光强分布 + 掩模 |
| 涂胶/曝光/烘/显影 | `deposit name.resist=…`、`expose`、`bake`、`develop` → **OPTOLITH** | 光刻胶图形 |
| 氧化/退火/推结 | `diffuse time=… temp=… dryo2` → SSUPREM4 | 长氧化层 + 推结 |
| 注入 | `implant phosphor dose=… energy=… pearson tilt=7` → SSUPREM4/MC Implant | 掺杂 |
| 淀积/刻蚀 | `deposit …`、`etch … left/right p1.x=…` → ELITE / 几何刻蚀 | 加/去材料层 |
| 镜像 | `structure mirror right` | 半边 → 完整器件 |
| 电极 | `electrode name=… x=… y=…` / `backside` | 定义 4 个端 |
| 提取 | `extract name=… xj …` / `thickness oxide …` | 结深、栅氧厚度 |
| 看图 | `tonyplot x.str` | TonyPlot 显示结构 |

**看结果的菜单**：TonyPlot 里
- `Plot → Display → Mesh`：显示网格线（结构网格图必须开）；
- `Plot → Display → Define → Contours`：选要画的物理量（**Net Doping**、电场…）并设色标/对数；
- `Tools → Cutline`：在图上拖一条线，出沿线的 1D 分布（取结深/浓度用）；
- `File → Export → Image`：导出 PNG（建议 300 dpi）；
- `File → Export → Data → Displayed Only`：导出 CSV；
- `File → Save Set Files`：存 `.set` 显示设置。

---

## 5 准备（2 分钟）

1. 打开 `E:\SoftwareColl\SilvacoTCAD\sedatools\work\t1_nmos_proc\`（四题 deck 都在里面）。
2. 打开 DeckBuild → `Edit → Preferences → Working Directory` 指到上面这个目录。
3. 打开 `t1a_litho.in` 或 `t1_athena_nmos.in`。
4. 看输出窗首屏：确认 `ATHENA : Enabled`、`OPTOLITH : Enabled`（题一依赖光刻模块）。

> 目录里还有 `.env0`、`env0.in`（之前跑残留的），不影响，可忽略/删除。

---

## 6 分步操作

### Step 0：先看懂 deck 的"骨架"（2 分钟，别急着 Run）

`t1_athena_nmos.in` 分 4 段，**以后你自己写任何工艺 deck 都是这个骨架**：

```
go athena                      ← ① 启动 ATHENA（必须有！）
# —— 第1段：光刻成像 ——
illumination / layout / image / structure outfile=t1_mask.str / tonyplot
# —— 第2段：工艺主线 ——
line … (网格)  init … (衬底)  diffuse … (氧化)  deposit/expose/bake/develop (光刻)
implant ×2  strip  diffuse (退火推结)
# —— 第3段：接触孔/栅/铝/镜像/电极 ——
etch / deposit / structure mirror right / electrode ×4 / structure outfile=t1_nmos.str
# —— 第4段：提取与收尾 ——
extract …   quit
```

先在脑子里过一遍"这条线要走哪些站"，再往下看每一站。

---

### Step 1：跑光刻成像，拿到 `t1_mask.str` 和光强图

**目的**：得到"掩模 + 一维光强分布"，并看懂它。

**先单独跑 `t1a_litho.in`**（只 20 行，快；即使后面工艺卡住，这一步也能先交差）：

```deck
go athena
illumination i.line
illum.filter clear.fil circle sigma=0.38
projection na=0.54
pupil.filter clear.fil circle
layout lay.clear x.lo=0.35 z.lo=-3 x.hi=2.0 z.hi=3
image clear win.x.lo=-1.0 win.z.lo=-0.5 win.x.hi=1.0 win.z.hi=0.5 dx=0.05 one.d
structure outfile=t1_mask.str intensity mask
tonyplot t1_mask.str
quit
```

逐行讲：

| 语句 | 含义 | 你可以改什么看效果 |
|---|---|---|
| `illumination i.line` | 用 i-line（365 nm）照明 | 改 `g.line`（436 nm）→ 分辨率变差、过渡区变宽 |
| `illum.filter … sigma=0.38` | 部分相干因子 σ=0.38 | 改 0.2 / 0.7 对比边缘形态 |
| `projection na=0.54` | 投影镜头 NA=0.54 | 改 0.3 / 0.8 对比斜率 |
| `pupil.filter …` | 光瞳滤波：圆形全通 | 高级：换成环形可演示光瞳调制 |
| `layout lay.clear x.lo=0.35 z.lo=-3 x.hi=2.0 z.hi=3` | 在版图上画**遮光区**（x>0.35）；x<0.35 不画 → 透光 | ★**实测标定**：`lay.clear` 画出来的是暗区！要 x<0.35 透光就得画 x>0.35 |
| `image … win.x.lo=-1 … win.x.hi=1 dx=0.05 one.d` | 在 x∈[−1,1] μm 的窗口算一维（`one.d`）像；空间步长 0.05 μm | `dx` 越小过渡区越细（也更慢） |
| `structure outfile=t1_mask.str intensity mask` | 把"光强 + 掩模"存成结构文件 | 这就是提交的"掩模结构文件" |
| `tonyplot t1_mask.str` | 打开 TonyPlot 看图 | 别写 `-set`（还没有 .set 文件） |

**Run 之后你应该看到**：

1. 输出窗出现：`Image contrast = 0.998781`、`Total intensity = 269.63`、`Finished 100 percent of the image calculation.`（数值可能略有差异）；
2. 弹出一个 TonyPlot 窗口，标题 **AERIAL IMAGE INTENSITY**，颜色从左侧暗紫→右侧橙红，颜色过渡带在 x≈0.30~0.55；
3. 工具栏上物理量下拉框显示 `Norm Intensity`（归一化光强），图例标 0.0007 ~ 1.15。

**这一张图报告里要写的物理**：掩模边缘处光强不是阶跃，而是有宽度约 0.2 μm 的过渡带（+轻微振铃）——因为投影镜头只有有限 NA，掩模图形的空间高频分量被光瞳截断，像面光强是掩模复振幅与点扩散函数的卷积，再加上部分相干照明。**波长越短/NA 越大，过渡越陡**（可以另外跑一次 g.line 或 NA=0.3 做对比图，非常有说服力）。

**出图**：TonyPlot 里调好标题/坐标（可选），`File → Export → Image` → PNG，命名 `t1_mask.png`；想固定风格就 `File → Save Set Files` 存 `t1_mask.set`。

**不对怎么办**：
- 文件没生成、TonyPlot 弹 `Error opening file: t1_mask.str` → 检查：deck 第一行有没有 `go athena`？Working Directory 指对了吗？输出窗有没有红色 Error？
- 图是整片亮/整片暗 → 检查 `layout` 的 x 范围与 `image` 窗口是否重叠。

---

### Step 2：网格——决定"算得准不准、算得动算不动"

**目的**：在 x∈[0,1] μm、y∈[0,2] μm 的矩形里铺网格；**表面和结区密、深处稀**。

```deck
line x loc=0.00 spac=0.02
line x loc=0.20 spac=0.01
line x loc=0.35 spac=0.01
line x loc=0.50 spac=0.02
line x loc=1.00 spac=0.05
line y loc=0.00 spac=0.005
line y loc=0.05 spac=0.005
line y loc=0.30 spac=0.02
line y loc=1.00 spac=0.10
line y loc=2.00 spac=0.50
```

- `line x loc=… spac=…`：在 x=loc 处放一条网格线，**它和相邻 loc 之间按 spac 的间距**加密。
- 读法：x 方向在 0.20~0.35 最密（0.01 μm，因为那里有结/沟道边缘）；y 方向在 0~0.05 最密（0.005 μm，因为注入/氧化都在表面几纳米到几十纳米内）。
- **节点数**：ATHENA 会按 spac 自动插值；跑的时候输出窗的 `[np 5932]` 就是当前节点数。**二维上限 20000**，超了直接失败。
  - 本 deck 实测：**5932 个节点，11526 个三角形**（ATLAS 读入时打印），余量充足。
- **网格质量判断**：三角形**高宽比**太大是收敛慢/报错的头号原因（手册 3.5 节）。加密时别在 x、y 方向同时"巨密"。

**动手**：把 `y loc=0.00` 的 spac 从 0.005 改成 0.02，跑一遍看 `np` 变多少、结果图有没有明显变化——体会"网格收敛性"。

---

### Step 3：衬底与初期氧化

```deck
init silicon orient=100 c.boron=1e15 two.d
diffuse time=30 temp=1000 dryo2 press=1.0 hcl=3
```

| 语句 | 逐项解释 |
|---|---|
| `init silicon orient=100 c.boron=1e15 two.d` | 初始化一块 **<100> 晶向**的硅；背景掺杂 **硼（P 型）1×10¹⁵ cm⁻³**；`two.d`=二维 |
| `diffuse time=30 temp=1000 dryo2 press=1.0 hcl=3` | **干氧氧化**：1000℃、30 min、1 atm O₂、加少量 HCl（改善氧化质量）→ 长出一层 ~0.05 μm 的"垫氧化层"（pad oxide） |

**为什么先长这层氧化？** 它是注入的"缓冲/牺牲层"，也保护硅表面；真实工艺里也很常见。
**怎么检查**：跑完这步 `structure outfile=t1_padoxide.str` + `tonyplot`，或在最后看 `Tox_gate` 提取值。

---

### Step 4：AZ1350J 光刻（涂胶 → 曝光 → 后烘 → 显影）

```deck
deposit name.resist=AZ1350J thick=0.8 divisions=30
rate.develop name.resist=AZ1350J i.line c.dill=0.018
expose dose=240.0 num.refl=10
bake time=30 temp=100
develop kim time=20 steps=4 substeps=10
structure outfile=t1_resist.str
tonyplot t1_resist.str
```

| 语句 | 干什么 | 关键参数 |
|---|---|---|
| `deposit name.resist=AZ1350J thick=0.8 divisions=30` | 旋涂 0.8 μm 厚的光刻胶（AZ1350J 支持 g/h/i-line） | `thick` 厚度；`divisions` 纵向分层数（越多越细越慢） |
| `rate.develop name.resist=AZ1350J i.line c.dill=0.018` | 指定曝光/显影模型参数：Dill 模型的 C 常数（i-line 下） | 与 `expose` 的剂量配合 |
| `expose dose=240.0 num.refl=10` | 曝光：剂量 240 mJ/cm²，考虑 10 次界面反射（驻波） | 剂量越大，曝光越彻底 |
| `bake time=30 temp=100` | 后烘（PEB）：100℃、30 min | 让光化学反应更充分 |
| `develop kim time=20 steps=4 substeps=10` | **Kim 模型显影** 20 s，分 4 步 | ★**实测：20 合适；60 会把整层胶溶掉** |
| `structure outfile=t1_resist.str` + `tonyplot` | 存中间结果并出图，**肉眼确认胶的图形** | 判据：x<0.35 开口、x>0.35 有胶 |

**为什么 `time=20` 而不是教材例 2-80 的 60？** 这个版本（5.22.3）的 Kim 模型默认参数下，60 s 会把**没曝光的胶也溶光**；我实测 20 s 时胶的开口在 x<约 0.35、右侧保留。**所以必须看 `t1_resist.str` 确认，而不是照抄教材数字**——这是"参数要按版本/按图验证"的最好例子。

**怎么判断对不对**：`tonyplot t1_resist.str` → 应看到深蓝色（AZ1350J）在 **右侧** 从 x≈0.37 到 1.0，**左侧 0~0.35 是空的**（开口）。
- 如果胶在**左侧**、开口在右 → `layout` 极性写反了（见 Step 1 的标定）。
- 如果整层胶都还在 → 显影不足（time 太短或未曝光）。
- 如果整层胶都没了 → 过度显影（`time` 太大）→ 后面注入就不会有掩模。

---

### Step 5：源漏双步磷注入

```deck
implant phosphor dose=3.0e13 energy=40 pearson tilt=7
implant phosphor dose=5.0e15 energy=80 pearson tilt=7
```

| 参数 | 含义 | 本 deck 取值与理由 |
|---|---|---|
| `phosphor` | 注入磷（N 型施主） | 做源/漏 n+ 区 |
| `dose` | 剂量 cm⁻² | 第一步 `3e13`（轻掺杂）→ 第二步 `5e15`（重掺杂接触区） |
| `energy` | 能量 keV | 第一步 `40`（浅）、第二步 `80`（深）——**先浅后深** |
| `pearson` | Pearson-IV 解析注入分布模型 | 常用解析模型；也可用 `bca` 蒙特卡洛（慢） |
| `tilt=7` | 注入角度 7° | 常规做法，防沟道效应 |

**掩模机制**：注入时，胶还在（x>0.35 有 0.8 μm 的 AZ1350J），它把右半边挡住；只有 x<0.35 的开口能进磷。
所以输出里会出现两条**正常警告**：

```
**** Warning ****
Couldn't find implant data for the following combination:
Energy: <40> Material: AZ1350J (Material identifier is <10>) Ion: <Phosphorus>.
The range parameters of BARRIER (Ion impenetrable material) will be used instead.
```

—— 意思是"AZ1350J 没有注入表，按 BARRIER（离子不可穿透）处理"，**这正是胶在起掩模作用的证据，不用处理**。

**怎么确认注入效果**：跑完退火后在 TonyPlot 看 **Net Doping** 云图（见 Step 8），或做纵向 Cutline 看 n 型区深度（结深 Xj）。

---

### Step 6：剥胶 + 退火推结（兼长栅氧）

```deck
strip
method fermi compress
diffuse time=60 temp=1050 dryo2 press=1.0 hcl=3
```

| 语句 | 解释 |
|---|---|
| `strip` | 去掉全部光刻胶（ATHENA 的 STRIP 语句，手册 6.62 节）。**判据：这一步应 0 warning**；若报 `Nothing was etched` → 说明胶已经不在了（多半是显影过度） |
| `method fermi compress` | 数值方法：费米统计 + 压缩存储（省内存/加快） |
| `diffuse time=60 temp=1050 dryo2 press=1.0 hcl=3` | **退火 + 推结 + 生长氧化层**：1050℃、60 min、干氧。杂质往里扩（结变深）、晶格损伤修复、同时长出一层 ~0.1 μm 的氧化层 → 这层氧化层后来就成了**栅氧** |

**工程权衡（要写进报告）**：我们图省事，用**同一次氧化**同时完成"推结"和"栅氧生长"，所以栅氧会偏厚（约 0.1 μm 量级，真实 MOS 栅氧只有 10–20 nm）。
- 后果：`C_ox` 小 → 阈值电压 Vth 偏高/偏负、栅控能力变弱；
- 想更真实：把栅氧单独控制在 10–20 nm（缩短干氧时间或降温），并说明你如何权衡。
- 这就是"与真实工艺的差异分析"素材。

**注意**：这一步之后，`t1_padoxide` 已经和推结氧化层合并了。

---

### Step 7：接触孔 + 多晶硅栅 + 铝 + 右镜像

这是题一最"几何"的一段，**先看顺序再抄**：

```deck
# 3.1 源区接触孔：x<0.30 的氧化层刻掉（只开左边，右边靠镜像）
etch oxide left p1.x=0.30

# 3.2 多晶硅栅：整面淀积后只保留沟道上方（x>0.35）
deposit polysilicon thick=0.2 divisions=6
etch polysilicon left p1.x=0.35

# 3.3 铝：整面淀积后只保留源垫（x<0.28，落在开孔的硅上）
deposit alumin thick=0.5 divisions=10
etch alumin right p1.x=0.28

# 3.4 右镜像 → 完整对称 NMOS（源垫 0~0.28，栅 0.35~1.65，漏垫 1.72~2.0）
structure mirror right
```

**逐条读懂"刻蚀方向"**：

| 语句 | 含义 | 图上的效果 |
|---|---|---|
| `etch oxide left p1.x=0.30` | 在 x=0.30 划一条竖线，**把左边（x<0.30）的氧化层整层刻掉** | 源区开孔，露出硅 |
| `deposit polysilicon thick=0.2 divisions=6` | 整面淀积 0.2 μm 多晶硅（盖在一切上面） | — |
| `etch polysilicon left p1.x=0.35` | 把 x<0.35 的多晶硅刻掉 | 只剩 x>0.35 的**多晶硅栅**（跨在氧化层上） |
| `deposit alumin thick=0.5 divisions=10` | 整面淀积 0.5 μm 铝 | — |
| `etch alumin right p1.x=0.28` | 把 x>0.28 的铝刻掉 | 只剩 x<0.28 的**铝源垫**（正好落在开孔露出的硅上） |
| `structure mirror right` | 以 x=1.0 为轴把结构翻到右边 | 得到完整器件：**源垫 0~0.28、栅 0.35~1.65、漏垫 1.72~2.0** |

**三个"实测才知道"的坑（务必记住）**：

1. **镜像（`mirror right`）的位置以实跑版为准**：本 deck（0 error 跑通的版本）的顺序是
   `etch oxide` → `deposit polysilicon` → `etch polysilicon` → `deposit alumin` → `etch alumin` → **`structure mirror right`** → 电极（见 deck 第 117–140 行）。
   ⚠️ 早先笔记里说过"mirror 要提前到接触孔/淀积之前"——**那句话已作废**，与本实跑版不符，以实跑版为准。
   若你确实想提前镜像：必须**同时补右侧开孔和右侧图形步骤**（只开左边的 etch 在镜像后，右半边不会自动有孔），否则右半边没有源区开孔。本教程不采用这条路线。
   （`mirror` 顺序/mesh 不对时，曾见过 `Triangle ... have common points ... Try altering the mesh` 这类报错——先查顺序和 mesh。）
2. **`deposit alumin thick=0.5 divi=2` 会报错** `Chosen divisions are not good for the structure` → 用 `divisions=10`（ATHENA 会自动调成适配网格的层数，实测 12 层）。
3. **栅与源垫要留缝**：如果 `etch polysilicon left p1.x=0.30` 和 `etch alumin right p1.x=0.30` 都切在 0.30，铝垫会贴着多晶硅栅边缘（可能短接）。本 deck 用 **栅左边界 0.35 / 铝右边界 0.28，留 0.07 μm 缝**。

---

### Step 8：定义四个电极（只认金属/多晶硅）

```deck
electrode name=gate     x=1.00 y=-0.10
electrode name=source   x=0.15 y=-0.20
electrode name=drain    x=1.85 y=-0.20
electrode name=substrate backside
```

| 电极 | 落在哪 | 怎么确认 |
|---|---|---|
| gate | 多晶硅栅（x=1.0，y=-0.10 落在 poly 层里） | 输出窗打印 `Material at chosen location is polysilicon. Electrode is set…` |
| source | 铝源垫（x=0.15，y=-0.20） | 打印 `… is aluminum. Electrode is set…` |
| drain | 铝漏垫（x=1.85，y=-0.20） | 同上 |
| substrate | 背面（`backside`） | 不需要材料 |

> **实测坑**：`electrode name=source x=0.15` 点在下层硅上会报 `Cannot find the electrode for this structure. Electrode statement ignored.`
> 原因：ATHENA 的 `ELECTRODE` **只认 metal / polysilicon 区域**（手册 6.17 节）。所以本 deck 一定要有"多晶硅栅 + 铝源垫/漏垫"。
> **判据**：以最终 4 个电极的**名字与坐标**为准（`gate/source/drain/substrate`）。输出窗 `Electrode is set` 会对各电极逐个给出，背面电极（backside）的打印写法可能不同——**别把"打印几次"当硬指标**（旧文一句"4 次"、一句"substrate 不打印"，自相矛盾，已改）。

然后保存：

```deck
structure outfile=t1_nmos.str
tonyplot t1_nmos.str
```

**检查**：TonyPlot 打开后应能认出 4 种材料：**硅（橙）、SiO₂（蓝）、多晶硅（黄）、铝（粉）**；
`Plot → Display → Mesh` 能开网格；点工具栏的 "Electrodes" 相关选项或看输出可确认 4 个电极。

---

### Step 9：提取结深与栅氧厚度

```deck
extract name="Xj_source" xj silicon mat.occno=1 x.val=0.15 junc.occno=1
extract name="Xj_drain"  xj silicon mat.occno=1 x.val=1.85 junc.occno=1
extract name="Tox_gate"  thickness oxide mat.occno=1 x.val=1.00
```

- `xj silicon … x.val=0.15 junc.occno=1`：在 x=0.15 处找第 1 个结的**结深**（净掺杂过零点深度）；
- `thickness oxide … x.val=1.00`：在沟道中心量氧化层厚度（栅氧）。
- **只在 DeckBuild 里生效**（用 `exe\athena.exe` 批处理跑会被忽略并提示 `EXTRACT line is ignored in stand-alone mode`）。
- 跑完在输出窗搜 `Xj_source` / `Xj_drain` / `Tox_gate` 看数值；写进报告表格。

---

## 7 出图与数据（题一验收要的 5 张图）

| 图 | 怎么做（TonyPlot） | 报告要点 |
|---|---|---|
| **掩模光强分布图** | 打开 `t1_mask.str`（默认就是 AERIAL IMAGE INTENSITY）→ `File → Export → Image` | 横轴位置/μm，纵轴（或色标）；标出**过渡区宽度**、边缘位置 x≈0.35；一句话解释成因 |
| **器件结构网格图** | 打开 `t1_nmos.str` → `Plot → Display → Mesh` 打开网格 → 导出 | 标出 4 种材料与 4 个电极；说明网格在表面/结区加密 |
| **掺杂分布图** | 打开 `t1_nmos.str` → `Plot → Display → Define → Contours` → 选 **Net Doping** → 色标设**对数** → 导出 | 明确 n+ 在两侧、沟道 p 型；与注入掩模/镜像对应 |
| **源/漏纵向 Cutline** | `Tools → Cutline`（Vertical）→ 在 x≈0.15 从上往下拖 → 出 1D 图 → 导出 | 找 Net Doping 过零点 = 结深 **Xj**；标数值 |
| **沟道中心 Cutline** | 同上，在 x=1.0 处拖 | 标表面浓度、**Tox** 位置 |

> 如果 `Plot → Display → Define → Contours` 找不到：也可以点工具栏物理量下拉框（图右上那个框，掩模图里显示 Norm Intensity 的位置）选 Net Doping；不同版本界面略有差异，以你机器上的菜单为准。

**导数据**：在目标曲线图上 `File → Export → Data → Displayed Only` → CSV，命名如 `t1_cutline_sd.csv`，报告里的数值要能在 CSV 里找到。

---

## 8 与理论对照（报告里写这几段）

1. **光强过渡区**：宽度与 λ/NA 同量级（i-line 365 nm / NA 0.54）。可再跑一次 `g.line` 或 `NA=0.3` 做对照 → 过渡区变宽，证明"分辨率 ∝ λ/NA"。
2. **氧化层厚度**：Deal-Grove 模型：`x² + A·x = B(t+τ)`；1000℃/30 min 干氧 ≈ 0.05 μm；1050℃/60 min ≈ 0.1 μm（以 `Tox_gate` 提取为准）。
3. **结深**：由注入能量/剂量 + 退火温度/时间决定；`Xj` 由 extract 给出；可改 `diffuse time`（如 30 ↔ 60 min）对比结深变化，验证"时间越长结越深"。
4. **栅氧偏厚**：说明"一次氧化兼顾推结与栅氧"的工程权衡及对 Vth 的影响（见 Step 6）。

**参数记录表（抄到报告里）**：

| 参数 | 取值 | 依据 |
|---|---|---|
| 衬底 | P 型 <100>，1e15 cm⁻³ | 任务书"<100> 晶向 P 型硅衬底" |
| 初期氧化 | 1000℃ / 30 min / dry O₂ | 垫氧化层 |
| 光刻胶 | AZ1350J 0.8 μm；曝光 240；PEB 100℃/30min；显影 Kim 20 s | 任务书 + 本机实测标定 |
| 注入 | P 3e13@40keV + 5e15@80keV，pearson，tilt 7° | 任务书"双步磷注入" + 常规值 |
| 退火推结 | 1050℃ / 60 min / dry O₂ | 推结 + 生长栅氧 |
| 栅 | 多晶硅 0.2 μm，x 0.35~1.65 | 需金属/poly 才能定义电极 |
| 金属 | Al 0.5 μm，源垫 0~0.28 / 漏垫 1.72~2.0 | 接触孔上方 |
| 电极 | gate/source/drain/substrate | 任务书"四个电极" |

---

## 9 电学冒烟：为什么题一还要"过一下 ATLAS"

题一要交的是**工艺结构**（结构图、掺杂图、结深），严格说不需要电学特性。但**题二要靠这个结构做 I–V**，所以做完题一后花 3 分钟检查"这个结构是不是一颗能开关的 MOSFET"——不然题二会白做。

**做法**（新建一个 8 行的小 deck，或直接在 ATLAS 里）：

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

**看输出窗的 `Electrode` 表**：`Vg=0` 与 `Vg=1` 两行的 `drain` 电流 `Jt(A/um)`：
- 正常 NMOS：Vg=0 时电流很小（截止/亚阈），Vg=1 时电流明显上升（导通）；
- 若两个电流几乎一样 → **栅没控制住** → 就是当前实测的状态。

**本机实测结果（2026-12-15，待你复跑确认）**：
- `t1_athena_nmos.in`：0 error；4 个电极全部设置成功；`t1_nmos.str` 生成（ATLAS 读入：5932 节点 / 4 电极 / 6 区域）。
- Id–Vg 从 **−10 V 扫到 +5 V**：Id 几乎不变（≈6.7e-4 A/μm，变化 <1%）；Id–Vd 在 ±V 下**对称线性**（≈150 Ω）→ 源漏之间像"电阻直通"，栅压没有作用。

**排查顺序（照做，一步步缩小范围）**：

| 步 | 做什么 | 若异常说明什么 |
|---|---|---|
| 1 | TonyPlot 打开 `t1_nmos.str` → 显示 **Net Doping** 云图（见 §7） | 若 **n+ 铺满整个表面**（而不是只在两侧）：注入掩模没生效 → 回看 `t1_resist.str` 是否真的只在右侧留胶；检查 `layout` 极性（x>0.35 画遮光）、`develop kim` 时间；再核对 `implant` 是否写在 `strip` 之前 |
| 2 | 同图看 **结深**：n+ 区是不是太深、两侧是否快挨上 | 若结深过大把沟道"穿通" → 减少退火时间/温度或注入能量，让沟道保留 |
| 3 | 看 **栅/氧化层**：栅下氧化层是否连续、poly 是否确实在沟道上方 | 若 poly 不在沟道上方或氧化层被刻掉 → 检查 `etch oxide` / `etch polysilicon` 的 `p1.x` 位置 |
| 4 | 若掺杂与几何都对，仍不开关 → 怀疑**栅的电学有效性**：把栅从多晶硅换成铝做对照（或查手册中 poly 栅的 `contact`/`material` 设置），看是否因多晶硅未被当作导体/未掺杂导致栅电位加不到栅氧上 | 这在器件仿真里是常见"栅不生效"原因 |

> 这一步怎么定位、改哪里，直接决定题二能不能出正常的 Id–Vg。**做不出来就把图（Net Doping 云图 + Id–Vg 表）保存好**，这本身就是很好的"差异分析"素材。

---

## 10 排错表（题一专用）

| 现象 | 原因 | 处理 |
|---|---|---|
| 跑完找不到 `t1_mask.str`；TonyPlot 弹 `Error opening file: t1_mask.str` | deck 缺 `go athena`；或产物写在 Working Directory 别处；或前面有 Error 中断 | 第一行 `go athena`；查 Working Directory；搜输出窗 `Error` |
| `tonyplot x.str -set x.set` 打不开 | `.set` 不存在（要手动存） | 首次只写 `tonyplot x.str`；存过之后再用 `-set` |
| 输出窗 `Nothing was etched` | 上一步刻蚀没东西可刻 —— 对 `strip` 而言 = 胶早就没了（显影过度） | 减小 `develop kim` 时间（20 而不是 60）；用 `t1_resist.str` 确认胶还在 |
| `Cannot find the electrode for this structure` | 电极点在下层硅/绝缘层上 | 电极要落在 metal/poly 上（gate→poly；source/drain→Al）；看 `Electrode is set` 是否打印 |
| `Chosen divisions are not good for the structure` | `deposit` 的 `divi/divisions` 与网格冲突 | 用 `divisions=10`（或更大） |
| `Triangle ... have common points` | `mirror right` 放在刻蚀/淀积之后 | 镜像提前到接触孔/淀积之前 |
| `max trap more than 4` / `Bias step cut back` | （工艺里少见）网格太糙或步长太大 | 加密关键区网格；`diffuse` 可用 `t.rate` 分步升温 |
| 显影后胶方向反了（开口在右/胶在左） | `layout lay.clear` 极性理解反了 | `lay.clear` 画的是**遮光**；要"x<0.35 透光"就画 x>0.35 |
| TonyPlot 里看不出网格 | 没开 Mesh | `Plot → Display → Mesh` |
| 掺杂云图看不清 n+/p 区分 | 色标是线性 | 改**对数**色标；或看 Cutline |
| `extract` 没打印数值 | 用 `exe\athena.exe` 批处理跑（extract 被忽略） | 在 DeckBuild 里跑 |

---

## 11 视频讲解要点（5–8 分钟）

1. **这题做什么**（30 s）：光刻成像 → 工艺 → 4 电极结构文件；
2. **光刻段**（1.5 min）：打开 `t1_mask.str` 指着过渡区讲"为什么不是阶跃"、NA/λ 的影响；可选对比 g.line；
3. **光刻胶段**（1 min）：打开 `t1_resist.str` 指出"左开口、右留胶"，讲"正性胶 + 掩模 → 注入窗口"；讲为什么 20 s；
4. **工艺主线**（2 min）：边放 deck 边讲网格/氧化/注入/退火/接触孔/栅/铝/镜像/电极；指着结构图说"这是多晶硅栅、这是铝垫、这是氧化层"；
5. **表征**（1 min）：Net Doping 云图 + 两条 Cutline，报出 Xj / Tox；
6. **差异分析**（1 min）：栅氧偏厚、结深、以及（若尚未修好）电学冒烟现象与排查思路——**能讲"还没解决的问题"比假装完美更得分**。

---

## 12 自测题（答案要点附后）

1. `layout lay.clear x.lo=0.35 z.lo=-3 x.hi=2.0 z.hi=3` 之后，光强图哪个区域是亮的？为什么这样画？
2. 为什么 `develop kim time=60` 不对？你怎么用一张图判断显影是否过度？
3. `strip` 报 `Nothing was etched` 说明了什么？会导致什么后果？
4. 为什么 `electrode name=source x=0.15` 会失败？本 deck 怎么解决？
5. `structure mirror right` 为什么不能放最后一步？
6. 把 `diffuse time=60 temp=1050` 改成 `time=30`，结深会变深还是变浅？为什么？
7. 题一里"栅氧"是哪一步长出来的？它为什么偏厚、有什么后果？
8. 判断"源漏结是否正确"最直接的两张图/数据是什么？

**答案要点**：
1. x<0.35 亮（透光）；`lay.clear` 画的是遮光区，要透光就画 x>0.35。
2. 会把未曝光区也溶掉（胶整层消失，注入变无掩模）；看 `t1_resist.str` 是否右侧仍有 AZ1350J（没有=过度显影），或 `strip` 是否报 `Nothing was etched`。
3. 胶已经不在（显影过度/被去掉）；后果是注入无掩模 → 掺杂铺满 → 器件无沟道/不开关。
4. ELECTRODE 只认 metal/polysilicon；本 deck 用多晶硅栅 + 铝源漏垫。
5. 刻蚀/淀积之后镜像会在边界产生退化三角形 → `Triangle ... have common points` 报错；要提前做。
6. 变浅（扩散时间短 → 推结少）；结深由退火时间/温度与注入共同决定。
7. 在"退火推结"那次 `diffuse`（1050℃/60min 干氧）里长出来的，因为同一次氧化兼顾了推结与栅氧 → 偏厚（~0.1 μm）；后果是栅控弱、Vth 偏高/偏负。
8. Net Doping 云图（n+ 是否只在两侧、沟道是否 p 型）+ 纵向 Cutline 的结深/过零点。

---

下一步 → [`02_题二_NMOS电学特性.md`](02_题二_NMOS电学特性.md)


---

## 复核补充（2026-12-23）

- **三级判定不能互相替代**：① 工艺跑完（0 error）→ ② ATLAS 能读入（打印节点数、区域、电极）→ ③ **电学有栅控**（Id 随 Vg 明显变化）。过了 ①② 不代表 ③。
- **冒烟未过时的排查建议**（历史记录；复核说"尚不足以锁定短路原因"）：存**显影后 / 注入后 / 退火后**三幅图；沿"表面下方同一深度"作横向**带符号**净掺杂 cutline，看源漏之间是否仍保留 P 型沟道；再看栅下氧化层连续性、栅电势响应、漏电流。
- 电极：以 4 个电极的名字与坐标为准，别数 `Electrode is set` 的打印次数（背面电极写法可能不同）。
