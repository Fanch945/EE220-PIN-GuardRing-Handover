# 第 0 册 · 萌新入门：认识 TCAD 与这套软件

> 读这一册不需要任何 TCAD 基础。读完你应该能回答：TCAD 在算什么？DeckBuild / ATHENA / ATLAS / TonyPlot / MixedMode 各自干什么？一个仿真从写到出图要经过哪些动作？四道题在整条链上分别站在哪？

> 阅读提示 · **证据标签**：`【课程】` = 课程原文要求；`【指导书】` = 课程发的实验指导书；`【教材/手册】` = 教材或软件手册；`【本机实测】` = 我们在本机某次运行看到的结果（换机器/版本可能不同）；`【建议】` = 本册经验建议（不是要求）。**"本机实测" ≠ "课程要求" ≠ "教程举例"**。

---

## 1 先看全景：四道题其实是一条流水线

```
                    ┌────────────────────────────────────────────┐
                    │  题一  ATHENA  (工艺仿真 = 虚拟晶圆厂)      │
                    │  光刻成像 → 光刻胶 → 双步注入 → 退火推结    │
                    │  → 接触孔 → 多晶硅栅 → 铝 → 镜像 → 四电极   │
                    └──────────────────────┬─────────────────────┘
                                           │  产出：t1_nmos.str（结构文件）
                                           ▼
   ┌──────────────────────────┐   ┌────────────────────────────────┐
   │ 题三  ATLAS (直接建模)    │   │ 题二  ATLAS (器件特性测试)      │
   │ 网格+两区掺杂+两电极      │   │ 载入 t1_nmos.str                │
   │ → PN 二极管              │   │ 扫 Vds 得 Id-Vds 曲线族         │
   │ → 正偏 I-V、开启电压      │   │ 扫 Vgs 得 Id-Vgs、提取 Vth      │
   └────────────┬─────────────┘   └────────────────────────────────┘
                │ 产出：t3_pn_diode.str
                ▼
   ┌─────────────────────────────────────────────────────────────┐
   │ 题四  ATLAS MixedMode (器件+电路混合瞬态)                    │
   │ 用 t1_nmos.str + t3_pn_diode.str 当"两个数值器件"            │
   │ 再配 二极管/电容/电源 的电路网表 → 求静态工作点 → 瞬态波形    │
   └─────────────────────────────────────────────────────────────┘
```

**记住这条链**：`写 deck(.in) → DeckBuild 调仿真器 → 仿真器算 → 产物(.str/.log) → TonyPlot 看图 → 导数据 → 写报告/录视频`。
四道题练的其实是四种"输入姿势"：

| 题 | 输入是什么 | 算什么 | 你练的能力 |
|---|---|---|---|
| 一 | **工艺流程**（先氧化、再光刻、再注入…） | 器件长什么样（结构、掺杂、结深） | 把工艺步骤翻译成语句；理解"工艺→结构" |
| 二 | **结构 + 偏置扫描** | 电学特性（I–V 曲线族、Vth） | 选物理模型；组织多次扫描；提取参数 |
| 三 | **几何 + 掺杂**（不经工艺） | 二极管正偏 I–V、开启电压 | 最简建模闭环；用理论解释曲线 |
| 四 | **结构 + 电路网表 + 时间** | 电路节点的电压随时间变化 | 把器件当元件用；读波形、讲清机理 |

---

## 2 TCAD 是什么（一句话 + 一个类比）

**TCAD = Technology Computer-Aided Design**：用计算机**数值求解**半导体工艺与器件里的物理方程，来"预演"真实芯片会怎样，而不用真的去流片。

类比：

- **ATHENA（工艺）** 像"虚拟晶圆厂"：你说"氧化 30 分钟、注入磷、退火 1 小时"，它在计算机里把硅片"做"出来——告诉你氧化层多厚、结有多深、浓度怎么分布。
- **ATLAS（器件）** 像"虚拟测试台"：把你做好的器件接上电源，模拟"给栅极加 1 V、漏极扫 0→3 V，电流是多少"——这就是实验室里用半导体参数分析仪测 I–V 的过程。
- **TonyPlot** 像"显微镜 + 示波器"：把结果画成云图（哪里浓度高、电场大）或曲线（I–V）。
- **DeckBuild** 像"驾驶舱 + 编辑器"：你在这里写脚本、按运行键，它负责调起 ATHENA/ATLAS，并把过程日志打在下方窗口。

**它算的是什么方程？** 一句话：泊松方程（电势与电荷）+ 载流子连续性方程（电子/空穴怎么流动、复合）+ 输运方程（漂移-扩散）。
你不需要会解，但要知道：**你给的每个参数（掺杂、厚度、温度、时间、偏压、模型）都进这些方程**，所以"结果好不好"取决于"输入是否合理"。

---

## 3 五个软件/模块的职责与在哪用

| 名称 | 是什么 | 在四题里 | 怎么"用"它 | 类比 |
|---|---|---|---|---|
| **DeckBuild** | 集成环境（写 deck + 运行 + 看输出） | 全部四题 | 打开 `.in` → 按 Run → 看下方输出窗 | 驾驶舱 |
| **ATHENA** | 二维工艺仿真器 | 题一 | 在 deck 里写 `go athena` + 工艺语句 | 虚拟晶圆厂 |
| **ATLAS** | 二维器件仿真器 | 题二、题三、题四 | 在 deck 里写 `go atlas` + 网格/模型/偏置 | 虚拟测试台 |
| **TonyPlot** | 可视化（曲线 + 结构云图 + Cutline + 导出） | 全部四题 | 在 deck 里写 `tonyplot xxx`，或手动 File→Open | 显微镜/示波器 |
| **MixedMode** | ATLAS 的"电路模式"（器件+电路一起解） | 题四 | 在 ATLAS deck 里用 `.BEGIN…END` 写网表 | 虚拟测试板 |

**它们怎么被"叫起来"？** 全部在 DeckBuild 的 deck 里：

```
go athena          ← 启动工艺仿真器
...
tonyplot x.str     ← 让 TonyPlot 打开结构文件
```

或

```
go atlas           ← 启动器件仿真器
...
tonyplot x.log     ← 让 TonyPlot 打开曲线数据
```

> 关键规则：**deck 第一行必须写 `go athena` 或 `go atlas`**。没有这一行，DeckBuild 不知道该调谁，下面的语句一句也不会执行（你在题一踩的"t1_mask.str 不生成"就是这个原因）。

---

## 4 第一次打开软件：界面长什么样、按钮怎么用

**启动**：开始菜单 → S.EDA Tools → DeckBuild；或 `E:\SoftwareColl\SilvacoTCAD\sedatools\Shortcuts\DeckBuild.lnk`。

**界面**（记 4 块就够）：

```
┌────────────────────────────────────────────────┐
│ 菜单：File  Command  Execution  Examples ...   │
│ 工具栏：新建/打开/保存 …  Run▶ Stop Next …      │
├────────────────────────────────────────────────┤
│ 上半屏：命令编辑区（你写/打开 .in 的地方）        │
├────────────────────────────────────────────────┤
│ 下半屏：实时输出窗（仿真过程、警告、错误、结果）   │
├────────────────────────────────────────────────┤
│ 状态栏：Ready | ATHENA | Stop: None | Line 21   │
└────────────────────────────────────────────────┘
```

| 按钮 | 快捷键 | 干什么 | 新手什么时候用 |
|---|---|---|---|
| **Run** ▶ | Ctrl+R | 从当前行往下跑（到断点停） | 正常跑整个 deck |
| **Next** | F10 | 只跑下一行 | **逐句调试**：一行一行看结果最可靠 |
| **Stop** | Shift+F5 | 跑完当前行停 | 想看中间结构 |
| **Continue** | F5 | 从停的地方接着跑 | 配合历史从中间重跑 |
| **Kill** | Ctrl+K | 强制结束 | 卡住/跑太久 |
| **Line** | Ctrl+L | 把光标所在行设为执行位置 | 从某行重跑 |
| **Stop at line** | Ctrl+B | 设断点 | 定位哪一行出错 |

**三个必须改的偏好设置**（`Edit → Preferences`）：

| 选项卡 | 改成 | 为什么 |
|---|---|---|
| Working Directory | 你的工作目录（如 `E:\SoftwareColl\SilvacoTCAD\sedatools\work\t1_nmos_proc`） | **所有产物写在这里**，不是你打开 deck 的目录；出厂默认路径不存在会弹错 |
| File Output | 勾上 | 把输出窗存成 `deckbuild.out`，出问题能回看 |
| Make History | 调试工艺时勾上、交付前取消 | 每个工艺步存一个 `hist_*.str`，方便从中间重跑；但占空间 |

**"官方例子"是最好的老师**：`Help → Examples`，选一个 MOS 例子 → Run，几秒就能看到两张图。
看它是怎么写 `mesh / init / diffuse / implant / solve / log / tonyplot` 的——**抄结构、改参数**是学 TCAD 最快的路。

---

## 5 文件类型：你会在目录里看到哪些后缀

| 后缀 | 是什么 | 来自谁 | 怎么打开 |
|---|---|---|---|
| `.in` | 输入脚本（deck） | 你写/我给的模板 | DeckBuild 编辑器 |
| `.str` | 结构文件（网格+材料+掺杂+电学解） | ATHENA 的 `structure outfile=`；ATLAS 的 `save outfile=` | TonyPlot |
| `.log` | 电学曲线/日志（每个偏压点的电流等） | ATLAS 的 `log outf=` | TonyPlot |
| `.set` | TonyPlot **显示设置**（画什么量、色标、坐标） | **你**在 TonyPlot 里 `File → Save Set Files` 手动存 | TonyPlot `-set` |
| `.lay` | 掩膜结构文件 | ATHENA 光刻 | MaskViews / TonyPlot |
| `.dat` | `extract` 提取的数据 | ATHENA/ATLAS 的 `extract` | 文本/Excel |

**三条新人最容易搞错的规则**：

1. **产物在 Working Directory，不在 deck 所在目录**。找不到 `.str` 先去看 `Preferences → Working Directory` 指到哪。
2. **`.set` 不会自动生成**。deck 里写 `tonyplot x.str -set x.set` 而 `x.set` 不存在 → TonyPlot 打不开或报错。第一次只写 `tonyplot x.str`，图调好后自己存 `.set`。
3. **`extract` 只在 DeckBuild 里生效**。直接用 `exe\athena.exe` 跑批处理时 `extract`/`go`/`tonyplot` 行会被忽略（这是正常现象）。

**命名约定**（用我给的模板即可）：`t<题号>_<内容>.<后缀>`，例如
`t1_mask.str`、`t1_resist.str`、`t1_nmos.str`、`t2_idvds_vg10.log`、`t3_forward.log`。
全英文、无空格。

---

## 6 怎么读下方的输出窗口（最重要的技能之一）

输出窗口是你和仿真器"对话"的地方。举几个你会反复看到的：

| 输出长这样 | 意思 | 你该做什么 |
|---|---|---|
| `Loading model file '...\athenamod'... done.` | 材料/模型参数库加载完成 | 正常 |
| `Solving time ... [np 5932]` | 当前解算进度；`np` 是**网格节点数** | 检查 `np` 是否 < 20000（二维上限） |
| `Note: Material at chosen location is polysilicon. Electrode is set...` | 电极定义成功、落在什么材料上 | 好现象，确认电极位置对 |
| `***** Warning *****` + `Nothing was etched during the preceding etch step` | 上一步"刻蚀"什么都没刻到 | 检查别的东西：例如 `strip` 前胶是不是已经被显影溶光了 |
| `***** Warning ***** Couldn't find implant data for ... AZ1350J ... BARRIER ... will be used` | 光刻胶被当作"离子不可穿透材料" | **正常**，说明胶在起掩模作用 |
| `***** Error ***** Chosen divisions are not good for the structure` | `deposit` 的分层数与网格冲突 | 换 `divisions=` 的数值 |
| `***** Error ***** Triangle ... have common points ... Try altering the mesh` | 几何操作产生了退化三角形（常见于镜像/刻蚀之后） | 调整操作顺序或几何边界 |
| `max trap more than 4` / `Bias step cut back ...` | 不收敛 | 见每册的排错表：先减步长、查网格、换方法 |
| `***** Error *****` 后面跟着 `Writing out the last valid structure to panic.str` | 出错后退回到上一步结构 | 打开 `panic.str` 看"出错前长什么样"，定位是哪一步搞坏的 |

**好习惯**：跑完一段，先在输出窗里 `Ctrl+F` 搜 `Error` 和 `Warning`；再搜 `np ` 看节点数。

---

## 7 四个必备物理概念（萌新版）

> 不需要会推导，但必须能用自己的话说出来——这是视频讲解和随机抽查的必考项。

### 7.1 掺杂（doping）：硅里掺了多少杂质

- 硅本征载流子很少（n_i≈10¹⁰ cm⁻³）。掺入**施主**（磷 P、砷 As）→ N 型（多电子）；掺入**受主**（硼 B）→ P 型（多空穴）。
- 浓度单位：**cm⁻³**，写法 `1e15` = 1×10¹⁵。
- **离子注入**：把杂质"打"进硅里。两个关键参数：
  - **剂量（dose，cm⁻²）**：打了多少。剂量大 → 掺杂浓。`dose=5e15` 是很重的剂量（源漏接触区）。
  - **能量（energy，keV）**：打多深。能量高 → 停得深。`40 keV` 浅、`80 keV` 深。
  - `pearson`：用 Pearson-IV 解析分布描述注入后的纵向分布；`tilt=7`：注入角度（防沟道效应）。
- **扩散/退火**：高温让杂质往里走、并"激活"。温度越高、时间越长，结越深。
- **结深 Xj**：N 型区与 P 型区分界面的深度。从掺杂浓度曲线上看就是 **Net Doping 过零点的深度**。

> **读 Net Doping 的提醒**：净掺杂 = N_D − N_A，**带符号**（绝对值图看不出 n/p）。连续扩散结的零线由网格插值决定，位置会随网格变；突变矩形结则是在边界两侧变号。

### 7.2 PN 结与内建电势

- P 区和 N 区接在一起，界面附近形成**耗尽区**，出现**内建电势 Vbi**：

```
Vbi = (kT/q) · ln(N_A · N_D / n_i²)        kT/q ≈ 0.02585 V（室温），n_i ≈ 1.45×10¹⁰ cm⁻³
```

- 题三的参数：`N_D=2×10¹⁵`、`N_A=1×10¹⁵` → **Vbi ≈ 0.6 V**。这正是题三"开启电压"理论对照的锚点。
- **正向偏置**：P 接正、N 接负；电压到 Vbi 附近，电流指数上升：
  `I ≈ I0·(exp(qV/nkT) − 1)`（n 是理想因子，1~2）。
- **开启电压**：工程上常用"电流达到某小值时的电压"或"对数 I–V 切线外推"来定义——**报告里要写清你用的判据**。
- 题三里 `contact name=anode workf=4.97` 是在设定阳极金属的**功函数**：功函数与硅不匹配会在界面留下肖特基势垒，直接影响开启电压——这是"与理想欧姆接触对比"的好素材。

### 7.3 MOS 晶体管与阈值电压

- 结构：P 型衬底上做两个重掺杂 N 区（**源极 S、漏极 D**），中间是**沟道**；沟道上方隔着一层薄**栅氧**（SiO₂）再放**栅极 G**。
- **Vgs 的作用**：栅压通过电场"吸引"电子到沟道表面；Vgs 超过**阈值电压 Vth** 后，沟道反型（N 型导电沟道形成），源漏之间才导通。
- **Vth 的近似公式**（报告对照用）：

```
Vth = VFB + 2φF + sqrt(2·ε_s·q·N_A·(2φF)) / C_ox
φF = (kT/q)·ln(N_A/n_i)        C_ox = ε_ox / t_ox
```

  - N_A=1e15 时 2φF≈0.6 V；
  - 栅氧越厚（t_ox 大）→ C_ox 越小 → 体电荷项贡献越大；
  - VFB 由栅材料功函数与固定电荷决定；**没做阈值调整注入时，VFB 可能偏负 → 出现耗尽型（Vth<0）**。
- **Id–Vds 输出特性**三区：
  - **截止区**：Vgs < Vth，几乎没电流；
  - **线性区**：Vds 小，Id ∝ Vds（沟道像电阻）；
  - **饱和区**：Vds 大到超过 Vgs−Vth，沟道夹断，Id 基本不随 Vds 变（理想平方律）。
- **Id–Vgs 转移特性**：固定 Vds 扫 Vgs；对数纵轴能同时看到亚阈区和开态。**Vth** 就是从这条曲线上提取的。

### 7.4 单位与"二维结果"的坑（必背）

| 量 | 单位 | 示例 |
|---|---|---|
| 长度、坐标、厚度、结深 | **μm** | `x.mesh loc=0.5` 就是 0.5 μm |
| 掺杂浓度 | cm⁻³ | `conc=1e15` |
| 注入剂量 | cm⁻² | `dose=5e15` |
| 温度 | ℃ | `temp=1050` |
| 扩散时间 | **分钟**（默认） | `time=60` = 1 小时 |
| **二维器件电流** | **A/μm**（线密度！） | 例：仿真输出 `Id = 1e-3 A/μm` 表示每微米宽度 1 mA |
| 二维电容 | F/μm | |

> **为什么是 A/μm？** ATHENA/ATLAS 仿真的是一个"切面"（二维），深度方向 1 μm 的电导被合并了。
> 实际器件宽度 W（μm）= 仿真电流 × W。报告里写电流**必须带单位**；做理论对比时记得说明乘没乘宽度。
> 题四 MixedMode 里 `WIDTH=5` 就是把这个"每微米电流"乘成 5 μm 宽的真实电流。

---

## 8 题一特有：光刻到底在模拟什么

题一有一小段"光刻"（lithography），它不涉及电学，是在模拟**光通过掩模在硅片上成像**：

```
光源(i-line, 365nm) → 掩模(透光/遮光图案) → 投影镜头(NA=0.54) → 光强在硅片上的分布 → 光刻胶曝光 → 烘烤 → 显影 → 胶的图形
```

- **掩模**：版图上"透光"的地方光能过去，"遮光"的地方不能。用 `layout` 画、`image` 算一维光强。
- **为什么边缘不是"一刀切"？** 光会**衍射**；镜头有有限数值孔径 NA，只能收一部分衍射光。
  所以光强在掩模边缘处有一个**有限宽度的过渡区**（斜坡/振铃）。分辨率 ∝ λ/NA：λ 越小、NA 越大，边缘越陡、能做的线条越细。
- **光刻胶（AZ1350J）**：**正性胶**——被光照射的部分在显影时被溶掉；没照到的留下。
  所以"透光的地方"最终会"开窗"，可以用来做注入掩模（源漏区）；没开窗的地方（沟道）被胶保护。
- **曝光（expose）**：把光强分布转换成胶里的化学状态变化（Dill 模型：A/B/C 参数）；`dose` 是曝光剂量。
- **后烘（bake）**：让光化学反应更充分、减小驻波效应（参数：温度、时间）。
- **显影（develop）**：按溶解速率把曝光区"洗掉"（`kim` 是五种显影模型之一）。**显影时间是最敏感的旋钮**：
  太短 → 开口太小；太长 → 连没曝光的胶也溶掉（整层没了，注入就没掩模了）。
- **实测标定**（本机 5.22.3 上的经验，写在题一教程里）：`develop kim time=20` 才合适；60 会把胶溶光。
- **版图极性**：`layout lay.clear` **画出来的区域在光强图上是暗的（遮光）**，没画的才透光——这是本机实测标定结果，初学者最容易在此判反方向。

---

## 9 一个"最小闭环"练习（5 分钟）

> 练习用**本包自带的输入**，不依赖任何"作者本机私有文件"，也不需要先跑过光刻。

| 输入（都在 `Proj/` 里） | 干什么 | 跑完看什么 |
|---|---|---|
| `decks/t1a_litho.in` | 只做光刻成像（一个 `go athena` 小段） | 输出 `Image contrast = 0.998781`；TonyPlot 出 AERIAL IMAGE INTENSITY |
| `group/grp_pin_baseline.in` | 只建 PIN 结构、`save`（**不求解**） | 输出 `Total grid points: 11120`、`Obtuse triangles: 0 (0 %)`，还有 `Warning: No Solution Present. Writing mesh only.` |

1. 把这两个文件**复制**到你的纯英文工作目录（别在原目录直接跑；产物写进 Working Directory，不是 deck 所在目录）；
2. DeckBuild → `Edit → Preferences → Working Directory` 指到该目录；
3. 打开 `t1a_litho.in` → **Run**（Ctrl+R）→ 看输出：`Image contrast = 0.998781`；TonyPlot 弹 **AERIAL IMAGE INTENSITY**，过渡区约在 x≈0.35；
4. 打开 `grp_pin_baseline.in` → Run → 应看到 `Total grid points: 11120`、`Obtuse triangles: 0 (0 %)`，以及
   `Warning: No Solution Present. Writing mesh only.` —— **这是"只存结构、没求解"的正常提示（不是错）**。
   → 学会用这一行**辨别"有没有解"**：看到它 = 只存了 mesh；要"有解"还得跑 `solve`（例如 `group/grp_pin_baseline_solve.in` 的 `solve init` 才会给出 `V(cathode)=…` 的偏压解）。
5. TonyPlot 打开生成的 `.str` → 改一下色标/坐标 → `File → Save Set Files` 存 `xxx.set`；关掉重开：`tonyplot xxx.str -set xxx.set` 看 `.set` 的作用。

做完这 5 步，你就已经会"写→跑→看→存→再看"，也会**辨别一份输出是"有解"还是"只存了结构"**。四道题都是这个循环的多次重复。

> 想看"有解"的完整例子：跑 `group/grp_pin_baseline_solve.in` 的低压段（`solve init` + `vcathode=0→5 V`，约 30 s）；或按第 1 册从工艺开始走。
>
> 若已拿到本组交接包 v0.2：`02_trial/A0_geom.in`（只建结构 → `A0_geom.str`）与 `A0_low.in`（求解到 5/50 V → `A0_low_5V.str` / `A0_low_50V.str`）就是"结构 vs 有解"的现成两份：同样网格/掺杂，前者只能看网格·材料·掺杂，后者才有电势/电场/电流。


---

## 10 新手十条纪律（血泪版）

1. **第一行写 `go athena` / `go atlas`**——缺了它什么都不跑。
2. **找产物去 Working Directory**，不在 deck 目录。
3. **别写 `-set xxx.set` 直到你亲手存过那个 .set**。
4. **每次只改一个参数**，改完重新跑、看图、记数值。
5. **不看图不算跑完**：每步都 `structure outfile=...` + `tonyplot` 看中间结果。
6. **先小后大**：先用粗网格/短时间跑通，再加密/加长。
7. **看警告**：`Nothing was etched`、`Bias step cut back`、`chosen divisions` 都在提示你"前面某步没按预期工作"。
8. **参数要留记录**：在 deck 顶部注释写日期/版本/关键参数/改动原因；报告里注明的参数必须能对上 deck。
9. **命名规范**：`t<题号>_<内容>.<ext>`，英文小写无空格；别用"最终版_final_2"。
10. **能讲清才算会**：每跑一步问自己"这一行在干什么、为什么这个数"，讲不出来就回看物理/手册。

---

## 11 中英术语对照

| 中文 | 英文/关键字 | 一句话 |
|---|---|---|
| 工艺仿真 | process simulation | ATHENA 的事 |
| 器件仿真 | device simulation | ATLAS 的事 |
| 网格 | mesh / grid | 把连续空间切成三角形/节点来算 |
| 节点数 | nodes (`np`) | 二维上限 20000 |
| 掺杂 | doping | 掺杂质，决定 N/P |
| 离子注入 | implant | dose（cm⁻²）与 energy（keV） |
| 氧化 | oxidation / diffuse | 高温通氧气长 SiO₂ |
| 退火/推结 | anneal / drive-in | 高温让杂质往里扩散 |
| 光刻 | photolithography | 光通过掩模成像到胶上 |
| 曝光/显影 | expose / develop | 感光 / 洗出图形 |
| 刻蚀 | etch | 把不要的材料去掉 |
| 淀积 | deposit | 长一层材料（多晶硅/铝/氧化层） |
| 镜像 | mirror | 把半边结构翻成完整对称器件 |
| 电极 | electrode / contact | 给材料区域起名，供 ATLAS 加电压 |
| 曲线族 | family of curves | 不同 Vgs 的多条 Id–Vds |
| 转移特性 | transfer characteristic | Id–Vgs |
| 阈值电压 | threshold voltage, Vth | 沟道形成所需的栅压 |
| 开启电压 | turn-on / Von | 二极管开始明显导通的电压 |
| 复合 | recombination (SRH/Auger) | 电子空穴成对消失 |
| 禁带变窄 | bandgap narrowing (bgn) | 重掺杂时有效带隙变小 |
| 界面电荷 | `interface` 的 `qf` | **固定电荷面密度**（cm⁻²），不是“界面态/陷阱”；正电荷使 Vth 往负漂；界面陷阱需另建模 |
| 功函数 | work function (`workf`) | 金属的电子逸出能 |
| 自举 | bootstrap | 用电容把栅压抬到电源之上 |

---

## 12 第一天清单（照着做）

- [ ] 打开 DeckBuild，把 Working Directory 设到 `work\t1_nmos_proc`
- [ ] 跑 `t1a_litho.in`，看到 AERIAL IMAGE INTENSITY 图
- [ ] 存一个 `.set`，再用 `-set` 打开一次
- [ ] 跑 `t1_athena_nmos.in`，在输出窗里找 `np`、`0 error`、`Electrode is set`
- [ ] 在 TonyPlot 里打开 `t1_resist.str`，认出 AZ1350J 的开口方向（左开口）
- [ ] 打开 `t1_nmos.str`，认出：硅 / 氧化层 / 多晶硅栅 / 铝源漏垫
- [ ] 读《01_题一》§9 的"电学冒烟"说明，知道下一步要查 Net Doping

下一步 → [`01_题一_光刻与NMOS工艺.md`](01_题一_光刻与NMOS工艺.md)