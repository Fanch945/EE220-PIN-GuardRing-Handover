# Silvaco TCAD 安装与四题仿真操作手册（EE220 课程 Project 配套教程）

> **这份是合并速查版**。想按步骤一步步学，请看 `tutorial/` 下的**分册详细版**（00 入门 + 01–04 四题，含逐行讲解、预期输出、自查与自测）。
>
> 配套文件：`TCAD_安装运行_报告.md`（要求解读 / 环境核查 / 风险清单）、`decks/`（四份参考 deck）、`TCAD_验收检查清单.xlsx`
> 依据：`Proj/学生发布版Project要求.pdf`、`Proj/Silvaco_TCAD_实验指导书_学生版-2.docx`、`Proj/Silvaco资料/` 下的 quick start / 用户手册 / 教材
> 版本：v1.0（2026-12-12）

---

## 0 使用说明（务必先读）

**这份教程解决什么问题**：从"手上只有一堆 PDF、电脑上没装软件"走到"四道题的图和数据都能交上去、视频能讲清"。

**三条诚信约定**，请你也保持：

1. 标注为 **【文档】** 的语句与参数，出自 Silvaco 手册或教材示例，可以照抄；标注 **【推断】** 的是我的工程判断，装好软件后要自己验证一遍。
2. **本机目前没有安装 Silvaco，也没有安装介质**（详见报告 §4）。所以本教程的"安装"部分给的是标准流程 + 验收判据，不是"我在这台机器上双击成功的截图"。装的时候如果和你拿到的安装器界面不一致，以课程给的安装说明为准。
3. `decks/` 里的四个 `.in` 是**参考模板**：结构、模型、语法层次是对的，但数值参数（剂量、温度、时间、尺寸）是我按教材典型值 + 任务书约束取的，**必须按你的理论计算调整**，并在报告里写清最终取值和理由。

**本教程的路线图**

| 章 | 内容 | 完成后你能做什么 | 预计耗时 |
|---|---|---|---|
| §1 | 安装、许可、首次启动、必改设置 | DeckBuild 能跑官方例子 | 2–4 h（含排障） |
| §2 | DeckBuild 操作与调试技巧 | 会用断点/History/overlay/导数据 | 1–2 h |
| §3 | 题一 ATHENA 工艺 | 出光强图、结构图、Cutline | 8–12 h |
| §4 | 题二 ATLAS 特性 | 出曲线族、转移特性、提取 Vth | 4–6 h |
| §5 | 题三 PN 二极管 | 出结构图、I-V、读开启电压 | 2–3 h |
| §6 | 题四 MixedMode 自举电路 | 出 V-t 波形、讲清自举机理 | 6–10 h |
| §7 | 结果整理与提交 | 图/数据/视频齐套 | 3–5 h |
| §8 | 排错手册 | 遇到报错能自查 | 随时查 |

---

## 1 安装与首次运行

### 1.1 Step 0：先把四样东西备齐

| 要备的 | 怎么确认 | 没有会怎样 |
|---|---|---|
| 安装包 / 整机镜像 | 助教或课程系统给的下载链接；文件名通常含 setup 或 .exe/.iso/.ova | 无法开始 |
| **版本号** | 课程文件**没有规定版本**，但《Project 要求》提到"从零开始的安装配置指南"——那份文件才写着版本；直接问助教 | 装了别的版本，教材示例可能跑不出来，答疑也对不上号 |
| 许可证 | 节点锁文件（.lic/.dat 之类）或浮动服务器地址 `port@host` | 能装不能跑 |
| 管理员权限 | 当前账户是否在管理员组（本机是 `LYNCHF\Fanch`，**非管理员**） | 装不上 |
| 许可包含哪些模块 | 问助教，或装完看输出窗口 | 小组选题可能选到没买的模块 |

> **关于版本**：课程资料是 2012–2014 年那一代（quickstart 2014-01、ATLAS 手册 2012、唐龙谷教材对着 ATHENA 5.16.3.R 写），**没有任何证据指向新版**。如果只能自己找安装包，优先找同代 5.x；不要一上来装 2020 年后的新版（产品线已改名 Victory 系列，界面/语法/示例库都变过）。详细依据见报告 §4.1.1–§4.1.2。
>
> **关于"网上搜就有安装包"**：安装包确实能搜到（官方支持门户注册免费、但能否下到具体版本看权限；官方明确无自助试用），可 **Silvaco 必须配 SFLM/FlexLM 许可才能启动**——没有 license，装完打开就报许可错误。所以先问课程要"安装包 + 许可 + 版本号"三件套，别在安装包上绕圈。
>
> **关于官网的 "Victory TCAD"**：那是**产品线名**，不是软件名。现在官网主推 Victory Process / Victory Device，而 **ATLAS 与 ATHENA 官方标为"已退役"**（ATLAS 后继是 Victory Device、ATHENA 后继是 Victory Process），只是 Atlas 仍以 `5.0.0.R` 列在 2025 基线的下载表里。**下载时请按产品名找 Atlas / Athena**，别只装 Victory 系列——否则 `go athena` / `go atlas` 起不来，四道题全都做不了。依据与验收三步见报告 §4.1.4。

> 本机实测：工作区的 `Proj/Silvaco资料.zip` 里 30 个文件**全是 PDF**，没有安装介质。别在压缩包里翻安装程序，直接找助教要。

### 1.2 安装

1. 把安装包**解压到本地磁盘**（不要在网络盘上装，也不要在压缩包里直接运行）。
2. 临时关掉 Defender 实时防护（**装完立刻打开**，见 §1.5 第 4 条）。
3. 右键安装程序 → **以管理员身份运行**。
4. 安装根目录建议保持默认 `C:\sedatools`（教材 1.2.2 节记录的目录结构就是它：`Shortcuts / lib / example / Athena / Atlas / Deckbuild / Tonyplot …`）。
5. 组件至少勾选：**ATHENA、ATLAS、DeckBuild、TonyPlot、Maskviews**。MixedMode 属于 ATLAS 内部模块，不用单独装。
6. 装完先别急着配置，直接进入下一步。

### 1.3 配许可（最容易卡住的一步）

| 许可类型 | 配置方式 | 验证 |
|---|---|---|
| 节点锁 | 用课程提供的许可管理工具导入许可文件（教材 1.2.2 提到 `C:\sedatools\Doc` 下有"程序安装以及 sflm 说明文档"） | 启动 DeckBuild 不报 license 错误 |
| 浮动 | 设置服务器地址（`port@host`），需要连校园网或 VPN | 断网测试一次，确认必须连 VPN |

- sflm = **Standard Floating License Manager**（教材脚注）。许可出问题，先看 `C:\sedatools\Doc` 里的说明文档。
- 配完**重启一次**（老式许可服务要开机自启才稳）。

### 1.4 首次启动与三步验收（做完这步才能算"装好"）

**启动**：开始菜单 → S.EDA Tools → DeckBuild，或打开 `C:\sedatools\Shortcuts` 双击 DeckBuild。

**验收 1：官方例子能跑**

1. `Help → Examples`，选一个 MOS 类例子（如 MOS1 分类下的例子）；
2. 点工具栏绿色三角 **Run**（Ctrl+R）；
3. 期望：弹出 2 张图（掺杂分布云图 + Vg–Id 曲线）。

> quick start（`tcad_quickstart_windows.pdf`）第 2 章讲的就是这条路径：DeckBuild 上半屏是输入文件、下半屏是输出；双击分类 → 选例子 → OK → Run。**装完先按它走一遍**，这是最省时间的"确认软件真的能用"方式。

**验收 2：模块清单**

DeckBuild 下方输出窗口会打印当前许可启用的组件，形如（教材 3.1 节）：

```
====================================
ATLAS      : enabled
S-PISCES   : enabled
BLAZE      : enabled       <-- 这行有没有，直接决定小组能不能做 GaN/异质结
MIXEDMODE  : enabled       <-- 题四要靠它
...
====================================
```

**把这段文字截图存档**，写进小组开题材料里——它同时是"环境已就绪"的证据和"选题边界"的证据。

**验收 3：工作目录能改**

`Edit → Preferences → Working Directory` 改到 `E:\silvaco\work`，保存后重启 DeckBuild 确认生效。

### 1.5 装完必改的六项设置（10 分钟，省几小时）

| # | 位置 | 改成什么 | 为什么 |
|---|---|---|---|
| 1 | `Edit → Preferences → Working Directory` | `E:\silvaco\work`（**纯英文**、无空格） | 出厂默认 `C:\sedtools\Work` 不存在，第一次运行必弹"工作路径不可用"；且中文路径会让结构文件读不出来 |
| 2 | `Edit → Preferences → Make History` | 调试期**开**，交付前**关** | 每个工艺步存一个 `hist_<行号>.str`，方便从中间重跑，但很占空间 |
| 3 | `Edit → Preferences → File Output` | **开** | 输出窗口内容存 `deckbuild.out`，出问题有据可查 |
| 4 | Windows 安全中心 → 病毒防护 → 排除项 | 加安装目录 + 工作目录 | 仿真会产生成百上千个小文件，实时扫描明显拖慢 |
| 5 | DeckBuild/TonyPlot 快捷方式 → 属性 → 兼容性 → 更改高 DPI 设置 | 勾"替代高 DPI 缩放行为"→"应用程序" | 本机 150% 缩放，不改会模糊且点击偏移 |
| 6 | 电源与睡眠设置 | 插电时"从不休眠" | 220 μs 瞬态要跑很久，休眠会中断且没法续算 |

### 1.6 建议的目录与命名

```
E:\silvaco\work\
├─ t1_nmos_proc\      t1_athena_nmos.in / t1_nmos.str / 图 / 数据
├─ t2_nmos_iv\        t2_atlas_nmos_iv.in / *.log / 图
├─ t3_pn_diode\       t3_atlas_pn_diode.in / t3_pn_diode.str / *.log
├─ t4_mixedmode\      t4a_*.in / t4b_*.in / t4_init.* / t4_tran.log
└─ grp_pin\           小组复现
```

命名规则：`t<题号>_<内容>.<ext>`，全小写，不出现中文与空格。图名与 log 名一一对应，方便报告里引用。

---

## 2 DeckBuild 操作与调试技巧

### 2.1 工具栏按钮（教材 1.3 节）

| 按钮 | 快捷键 | 作用 | 什么时候用 |
|---|---|---|---|
| Run | Ctrl+R | 从当前行往下执行到断点 | 正常跑全流程 |
| Stop | Shift+F5 | 执行完当前行停 | 想看中间结果 |
| Next | F10 | 只跑下一行 | 逐句验证（调试工艺步骤） |
| Continue | F5 | 从停的地方继续 | 配合 History 从中间重跑 |
| Init | — | 从仿真历史初始化 | History 流程第 3 步 |
| Kill | Ctrl+K | 强制结束 | 死循环/跑太久 |
| Line | Ctrl+L | 把当前选中行设为执行位置 | History 流程第 1 步 |
| Stop at line | Ctrl+B | 设断点 | 定位报错行 |

### 2.2 History：从中间某行重跑（省时间的关键）

教材 1.3.1 节的原话流程：

1. 光标停到想重跑的工艺行 → 点 **Line**（选中该行）；
2. 点 **Next**（导入该步工艺模型）；
3. 点 **Init**（导入这一行之前保存的 `hist_*.str`）；
4. 点 **Continue** 往下跑。

> 注意：**只有工艺仿真（ATHENA）才存历史文件，器件仿真（ATLAS）不存**。所以题一调试靠 History，题二题三只能从头跑（但它们本来就快）。

### 2.3 出图与导数据

| 想做的事 | 操作 |
|---|---|
| 自动出图 | deck 里写 `tonyplot xxx.str` 或 `tonyplot xxx.log` |
| 结构叠加物理量 | TonyPlot 里 `Plot → Display → Define → Contours`，Quantity 选 Donor/Acceptor/Net Doping/电场 |
| 取剖面 | `Tools → Cutline`，选水平/垂直，然后在图上拖拽；松手自动出剖面图 |
| 叠加多条曲线 | deck 里 `tonyplot -overlay a.log b.log c.log` |
| 固定出图风格 | 调好坐标/单位/图例后 `File → Save Set Files` 存 `.set`，以后 `tonyplot xxx -set my.set` |
| **导出数据给报告** | 在曲线图上 `File → Export → Data → Displayed Only` → CSV |
| 导出图片 | `File → Export → Image`，建议 300 dpi PNG |

### 2.4 手册怎么查（quick start 第 3 章的方法）

遇到不认识的参数（例如 `srh`），按这个顺序查：

1. 该行第一个词是**语句名**（如 `models`）；
2. 打开对应手册（ATLAS 器件仿真查 `atlas_users1.pdf`），进 **Statements** 章节；
3. 按字母顺序找到语句 → 里面有参数清单（含默认值、单位）→ 再找描述；
4. 描述里通常会指向 Physics 章节的公式，看不懂物理就翻教材对应章节。

工作区 `Proj/Silvaco资料/用户手册/` 已经有全部手册 PDF（athena_users1、atlas_users1、deckbuild_users1、tonyplot_users1、devedit_users1 等），不必再去找。

---

## 3 题一：基于 ATHENA 的 NMOS 工艺仿真

对应文件：`decks/t1_athena_nmos.in`（另有只跑光刻段的 `decks/t1a_litho.in`）。任务书拆成三小问，本教程按"光刻段 → 工艺段 → 表征段"三段做。

> **实机修正（2026-12-15，Athena 5.22.3.R 实测）**：本教程这一节已按实跑结果更新，与最初版本相比改了 6 处——
> ① 光刻段必须带 `go athena` 才执行；② `tonyplot` 不再带 `-set`（.set 要自己在 TonyPlot 里存）；
> ③ `develop kim` 时间 60s→**20s**（60s 会把胶全溶掉，`strip` 报 "Nothing was etched"，注入变无掩模）；
> ④ 右镜像的位置以实跑版为准：在**铝刻蚀之后、电极之前**（早先"提前到接触孔/淀积之前"的说法已作废；若提前镜像需补右侧开孔/图形步骤）；
> ⑤ 电极只能落在**金属/多晶硅**上（ATHENA 的 ELECTRODE 不认硅），所以改成"多晶硅栅 + 铝源漏垫"；
> ⑥ `deposit alumin` 的 `divi=2` 报 `Chosen divisions are not good`，改 `divisions=10`。
> 详细踩坑记录见 `decks/README.md`「跑题一必看的 6 条实跑经验」。

### 3.1 小问 (1) 光刻成像与掩模

**目标**：配置 i-line 投影光刻系统（光源、NA、光瞳滤波器、版图透光区），得到一维成像窗口光强分布 + 掩模结构文件。

关键语句（`decks/t1_athena_nmos.in` 第一部分，改编自教材 例 2-80）：

```
illumination i.line
illum.filter clear.fil circle sigma=0.38
projection na=0.54
pupil.filter clear.fil circle
layout lay.clear x.lo=-2.0 z.lo=-3 x.hi=0.35 z.hi=3
image clear win.x.lo=-1.0 win.z.lo=-0.5 win.x.hi=1.0 win.z.hi=0.5 dx=0.05 one.d
structure outfile=t1_mask.str intensity mask
tonyplot t1_mask.str
```

> **别写 `-set t1_mask.set`**：`.set` 是 TonyPlot 的**显示设置文件**，deck 不会自动生成它。
> 第一次跑只写 `tonyplot t1_mask.str`；等你在 TonyPlot 里调好图（选物理量/色标/坐标），
> `File → Save Set Files` 存成 `t1_mask.set`，以后才用 `tonyplot t1_mask.str -set t1_mask.set`。

| 语句 | 作用 | 可调参数与影响 |
|---|---|---|
| `illumination i.line` | 选 i-line（365 nm）照明 | 改成 `g.line`/`h.line` 可对比分辨率 |
| `illum.filter ... sigma=0.38` | 部分相干因子 σ | σ 越大越"相干不足"，边缘过渡越缓 |
| `projection na=0.54` | 投影镜头数值孔径 | NA 越大分辨率越高、焦深越浅 |
| `pupil.filter ...` | 光瞳滤波（此处为圆形全通） | 换成环形/遮挡可演示光瞳调制 |
| `layout lay.clear …` | 版图：★**实测标定：`lay.clear` 画出来的区域是暗的（遮光）**，未画处才透光 | 要"x<0.35 透光"，就画 `x.lo=0.35` 到 `x.hi=2.0`；正性胶显影后开口在左，右半边靠 mirror 生成 |
| `image … one.d dx=0.05` | 一维成像，空间步长 0.05 μm | `dx` 决定过渡区能否被分辨 |
| `structure … intensity mask` | 把光强分布存进结构文件 | 出来的图就是"掩模光强分布图" |

**报告里要写的一句话（物理成因）**：掩模边缘处光强不是阶跃而是有限宽度的斜坡（并带有轻微振铃），原因是投影光刻系统只有有限数值孔径，掩模图形的高空间频率分量被光瞳截断，像面光强是掩模复振幅与点扩散函数的卷积；加上部分相干照明，边缘过渡区宽度与 λ/NA 同量级。

**检查点**：`t1_mask.str` 用 TonyPlot 打开后，`Plot → Display` 里能看到 Intensity 类物理量，曲线在边缘有过渡区（不是直上直下的台阶）。

### 3.2 小问 (2) 工艺流程建模

**目标**：二维非均匀网格 + <100> P 型衬底 → 初期热氧化 → AZ1350J 光刻 → 源漏双步磷注入 → 退火推结 → 接触孔刻蚀 → 铝沉积刻蚀 → 右镜像 → 四个电极 → 存 `.str`。

**① 网格（决定后面一切）**

```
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

- 原则：**哪里浓度梯度大、哪里加密**（表面、结区、沟道），深处稀释。
- 硬约束：二维节点上限 **20,000**（教材第 1 章/第 4 章）。跑之前先估计：`线数_x × 线数_y` 就是节点数量级（ATHENA 会按 spacing 自动插值，实际更多，先粗估再微调）。
- 判断好坏：三角形**高宽比**太大是收敛慢的头号原因（教材 3.5 节）。

**② 衬底与初期氧化**

```
init silicon orient=100 c.boron=1e15 two.d
diffuse time=30 temp=1000 dryo2 press=1.0 hcl=3
```

- `two.d` 表示二维；`c.boron=1e15` 是背景 P 型掺杂。
- 初期热氧化做"牺牲/缓冲层"，同时给后面的注入留一层保护。

**③ AZ1350J 光刻（涂胶 → 曝光 → 后烘 → 显影）**

```
deposit name.resist=AZ1350J thick=0.8 divisions=30
rate.develop name.resist=AZ1350J i.line c.dill=0.018
expose dose=240.0 num.refl=10
bake time=30 temp=100
develop kim time=20 steps=4 substeps=10
```

| 语句 | 说明（教材 2.3.7 节） |
|---|---|
| `deposit name.resist=AZ1350J thick=0.8` | 旋涂光刻胶，厚度 0.8 μm；AZ1350J 支持 g/h/i-line |
| `rate.develop name.resist=AZ1350J i.line c.dill=0.018` | 指定显影速率模型参数（Dill 模型的 C 常数） |
| `expose dose=240.0 num.refl=10` | 曝光剂量与界面反射次数 |
| `bake time=30 temp=100` | 后烘（PEB） |
| `develop kim time=20 steps=4 substeps=10` | Kim 模型显影，20 s 分 4 步（**实测**：60s 会过度显影把胶整层溶掉） |

> 这一步跑完存 `t1_resist.str` 并 `tonyplot`，肉眼确认"开口在左边、右边还有胶"。这一步不通过，后面注入全白做。
>
> **实测**：教材例 2-80 的 `develop kim time=60` 在本版本会把光刻胶整层溶掉（显影后结构里已经没有
> AZ1350J 材料 → 接着 `strip` 连报 3 次 `Nothing was etched` → 注入时没有掩模，器件没有沟道）。
> 改成 `time=20 steps=4 substeps=10` 后：开口在 x<约 0.22 μm，x>0.25 的胶保留，`strip` 0 warning。
> 这个判据很直接：**`strip` 如果报 "Nothing was etched"，先回去看显影是不是把胶溶光了。**

**④ 源漏双步磷注入**

```
implant phosphor dose=3.0e13 energy=40 pearson tilt=7
implant phosphor dose=5.0e15 energy=80 pearson tilt=7
```

- "双步"：第一步低剂量、低能量（浅）→ 轻掺杂区；第二步高剂量、高能量（深）→ 重掺杂源漏接触区（先浅后深）。
- `pearson` 是 Pearson-IV 解析注入分布模型；`tilt=7` 是常规防沟道效应角度。
- 注入只进入"胶开口"区域——因为胶还在，这就是"光刻胶作注入掩模"。

**⑤ 剥胶 + 退火推结（兼长栅氧）**

```
strip
method fermi compress
diffuse time=60 temp=1050 dryo2 press=1.0 hcl=3
```

- `strip` 把光刻胶剥掉（ATHENA 的 STRIP 语句，见手册 6.62 节；也可 `strip resist`）。
- 这一步同时完成：激活杂质 + 把结往里推（推结）+ 生长氧化层（后续作为栅氧）。
- **工程权衡**：本 deck 用"同一次氧化"兼顾推结与栅氧，氧化层会偏厚（几十 nm 到 0.1 μm 量级），Vth 会偏高/偏负。若想让器件更接近真实 NMOS，应把栅氧单独控制在 10–20 nm（缩短干氧时间/降温），并在报告里说明这一权衡。**这个权衡必须写进报告**，它是"分析差异"的现成素材。

**⑥ 接触孔 + 铝 + 刻铝 + 镜像**

```
etch oxide left p1.x=0.30              # 源区开接触孔（x<0.30 去掉氧化层）
deposit polysilicon thick=0.2 divisions=6
etch polysilicon left p1.x=0.30        # 只留沟道上方 -> 多晶硅栅
deposit alumin thick=0.5 divisions=10
etch alumin right p1.x=0.30            # 只留源垫（x<0.30，落在开孔的硅上）
structure mirror right                 # 镜像 -> 完整对称 NMOS（总宽 2 μm）
```

- `etch oxide left p1.x=0.30`：把 x<0.30 的氧化层整层去掉（源区开孔）；右边靠镜像生成，不必再开。
- **为什么要多一层多晶硅**：ATHENA 的 `ELECTRODE` **只认金属/多晶硅区域**（手册 6.17 节），
  不能直接把电极点在下层硅上——实测 `electrode name=source x=0.15` 会报 `Cannot find the electrode`。
  所以本 deck 用"**多晶硅栅 + 铝源漏垫**"：栅 `x=1.0 y=-0.1`（poly），源/漏 `x=0.15/1.85 y=-0.2`（aluminum）。
- `structure mirror right`：把左半边镜像成右边。**顺序以实跑版为准：在铝刻蚀之后、电极之前**（0 error 跑通的那版；早先"必须提前"已作废；提前镜像需补右侧开孔/图形）；
  若像最初版本那样放在最后一步，会报 `Triangle ... have common points ... Try altering the mesh` 而中断。
- `deposit alumin ... divisions=10`：**实测 `divi=2` 会报 `Chosen divisions are not good for the structure`**；
  改 `divisions=10` 后 ATHENA 自动调整成 12 层，正常。
- 镜像后**务必用 TonyPlot 检查**：源垫 0~0.28、栅 0.35~1.65、漏垫 1.72~2.0。

**⑦ 四个电极**

```
electrode name=gate     x=1.00 y=-0.10      # 多晶硅栅
electrode name=source   x=0.15 y=-0.20      # 铝源垫
electrode name=drain    x=1.85 y=-0.20      # 铝漏垫
electrode name=substrate backside           # 衬底（背面）
```

- 电极必须落在**金属/多晶硅**上：`gate` 在 polysilicon、`source/drain` 在 aluminum、`substrate` 取背面。
- **实测坑**：点在下层硅（或绝缘层）上 → `Cannot find the electrode for this structure. Electrode statement ignored.`
  成功时输出会打印 `Note: Material at chosen location is polysilicon/aluminum. Electrode is set ...`，以这句为准。

### 3.3 小问 (3) 结构表征与 Cutline

| 要出的图 | 怎么做 |
|---|---|
| 器件结构网格图 | `tonyplot t1_nmos.str`，在 TonyPlot 里打开 `Plot → Display → Mesh`（显示网格线），再导出 PNG |
| 掺杂分布云图 | 同一结构文件，Contours 选 Net Doping（对数色标） |
| 源/漏纵向 Cutline | `Tools → Cutline → Vertical`，在 x≈0.15 处从上往下拖，出浓度-深度曲线 |
| 沟道中心纵向 Cutline | 同上，在 x=1.00 处拖 |

**报告里必须给的两个数**：源漏结深 `Xj`（deck 里已用 `extract name="Xj_source" xj ...` 提取）、栅氧厚度 `Tox_gate`。结深的物理意义是"净掺杂由 n 型变回 p 型的深度"，从 Cutline 上就是 Net Doping 过零点的深度。

> ⚠️ **实跑提醒（2026-12-15）**：本 deck 已实测"0 error 跑到头 + 生成四电极 t1_nmos.str + Atlas 能读入"，
> 但**电学冒烟检查没过**：Id–Vg（−10 V…+5 V）几乎不变（≈6.7e-4 A/μm），Id–Vd 对称线性 → 源漏像"电阻直通"。
> 所以跑完工艺后**先做一件事**：在 TonyPlot 里打开 `t1_nmos.str`，显示 **Net Doping** 云图
> （`Plot → Display → Define → Contours` 选 Net Doping；或工具栏的物理量下拉框），确认
> n+ 只在两侧、栅下是 p 型、结深没有把沟道穿通。若整面 n+，回头查 `layout` 极性/显影时间/注入掩模。
> 这一步不过，题二（Id–Vgs）就会像"电阻"而不像 MOSFET。详见 `decks/README.md`「尚未解决」。
> 同时注意：题一要交的是**工艺结构、掺杂分布、结深 Cutline**，这部分已可用；电学通断是题二的事。

---

## 4 题二：基于 ATLAS 的 NMOS 直流特性

对应文件：`decks/t2_atlas_nmos_iv.in`。前置：题一已生成 `t1_nmos.str`。

### 4.1 载入结构与模型

```
go atlas
init infile=t1_nmos.str
models conmob fldmob srh auger bgn
interface qf=3e10 s.n=1e4 s.p=1e4
```

> `init infile=` 会同时读入网格、掺杂与电极名；不需要再多写一行 `mesh infile=`。

| 项 | 选什么 | 为什么（报告要写） |
|---|---|---|
| `conmob` | 迁移率随掺杂浓度下降 | 重掺杂源漏区必需 |
| `fldmob` | 迁移率随电场下降（速度饱和） | 短沟道/高场必需 |
| `srh` / `consrh` | SRH 复合（后者含浓度依赖寿命） | 影响亚阈值斜率与漏电 |
| `auger` | 俄歇复合 | 重掺杂区复合 |
| `bgn` | 禁带变窄 | 重掺杂区必需，否则 Vth 偏 |
| `interface qf=3e10` | **固定电荷面密度**（cm⁻²），不是"界面态密度"；界面陷阱另建模 | 任务书说的"配置界面态密度"→若指固定电荷就用 qf（ΔVth≈−q·ΔQF/Cox）；若指陷阱需另用 inttrap |

> **这是题二最容易丢分的点**：任务书要求"选用合适的迁移率与复合模型并配置界面态密度"——不能只写一句 `models`。报告逐项说明"为什么选这个模型、对应什么物理机制"，并做对照（关 bgn / 改 qf 看 Vth 变化）。**`qf` 是固定电荷面密度、不是陷阱密度**（ΔVth≈−qΔQF/Cox；单位换算见 02 册 Step 3）；界面陷阱需另建模。

### 4.2 输出特性曲线族（任务书 (1)）

**核心手法**：一个栅压一份 log，最后 overlay。

```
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

tonyplot -overlay t2_idvds_vg10.log t2_idvds_vg15.log t2_idvds_vg20.log
```

**为什么不能用一个 log**：log 文件按扫描顺序记录数据列，一条扫描曲线一组值；多条 Vgs 的曲线必须分文件保存再叠加（张林教程 Chap 3/6 就是这么做的）。

**检查点**：overlay 后三条曲线应当"单调分离"——Vgs 越大，饱和电流越大。如果纠缠或重合，多半是 `outf=` 保存/`load infile=` 顺序错了，栅压没真正加上去。

**报告里要分析**：截止区（Vgs<Vth 时几乎无电流）、线性区（Vds 小，Id 随 Vds 近似线性）、饱和区（Vds 超过 Vgs−Vth 后电流趋平）的判据与曲线形态的对应关系。

### 4.3 转移特性与 Vth（任务书 (2)）

```
load infile=t2_vg10.str
solve vdrain=0.1
log outf=t2_idvgs.log
solve vgate=0.0 vstep=0.05 vfinal=2.5 name=gate
log off
tonyplot t2_idvgs.log
```

Vth 的口径**必须固定并写清**（两种都行，但不能混）：

```
# 口径 A：恒定电流法（Id = 1e-7 A/um 对应的 Vg）
extract name="Vth_cc" x.val from curve(v."gate", i."drain") where y.val=1e-7
# 口径 B：最大斜率（最大跨导）法 —— 斜率最大点切线在 Vg 轴的截距
extract name="Vth_gm" xintercept(maxslope(curve(abs(v."gate"), abs(i."drain"))))
```

**理论对照**（报告要用）：

```
Vth = VFB + 2φF + sqrt(2 ε_s q N_A (2φF)) / C_ox
φF = (kT/q) ln(N_A / n_i)
```

- N_A=1e15、n_i≈1e10 时 φF≈0.30 V，2φF≈0.6 V；
- C_ox = ε_ox / t_ox，栅氧越厚 C_ox 越小、体电荷项贡献越大；
- **VFB 由栅材料功函数决定**：铝栅 + p 型衬底时 VFB 往往偏负，所以**如果没有做阈值调整注入，仿真很可能得到"耗尽型"（Vth<0）**。

> 如果你真的跑出 Vth<0，这不是错，而是模型告诉你"这个工艺没有 Vt 调整"。两个选择：① 在报告里如实分析（推荐，属于"与理论对比的差异分析"）；② 在题一里补一步浅硼注入做阈值调整（教材 例 2-81 用的 `implant boron dose=9.5e11 energy=10` 是 10 nm 级栅氧的量级，你的栅氧更厚就要按 C_ox 反比减剂量），并在报告里说明补这一步的理由。

---

## 5 题三：基于 ATLAS 的 PN 结二极管

对应文件：`decks/t3_atlas_pn_diode.in`。**这是四题里最简单的一个，建议第一个做**——用它把"建结构 → 上电 → 出图 → 导数据 → 提取"整条链路走通。

### 5.1 结构

```
mesh
x.mesh loc=0.00 spac=0.10
x.mesh loc=0.50 spac=0.05
x.mesh loc=1.00 spac=0.10
y.mesh loc=0.00 spac=0.02
y.mesh loc=1.20 spac=0.02
y.mesh loc=1.50 spac=0.10
y.mesh loc=3.00 spac=0.50
region num=1 silicon x.min=0 x.max=1 y.min=0 y.max=1.2
region num=2 silicon x.min=0 x.max=1 y.min=1.2 y.max=3.0
electrode name=cathode top
electrode name=anode  bottom
doping region=1 uniform n.type conc=2e15
doping region=2 uniform p.type conc=1e15
```

**为什么用两个 region 而不是两条 doping 语句**：ATLAS 的 doped 分布是**按符号叠加**的。若在同一个区域先写 `p 1e15` 再写 `n 2e15`，净掺杂变成 1e15（n 型），根本不是任务书要的"上 N 2e15 / 下 P 1e15"。分两个区分别赋值才不会互相抵消。

### 5.2 模型与接触

```
models conmob fldmob srh auger bgn
contact name=anode workf=4.97
method newton trap maxtrap=6
```

- `bgn` 是任务书明确要求的"禁带变窄模型"。
- `workf=4.97` 是任务书明确要求的"阳极接触功函数"。教材例题也常用 4.97 eV。
- **坑**：一旦设了 `workf`，该接触就不是理想欧姆边界，功函数失配会留下肖特基势垒，正向压降会明显变大。报告里要给一句"设置功函数后开启电压从 X 变到 Y"，这是很好的差异分析。

### 5.3 正向 I-V 与开启电压

```
solve init
save outfile=t3_pn_diode.str
log outf=t3_forward.log
solve vanode=0.0 vstep=0.02 vfinal=2.0 name=anode
log off
tonyplot t3_forward.log
```

**读开启电压的两种口径**（选一种写清）：① 正向电流达到某小电流（如 1e-10 A/μm）时的阳极电压；② 对数坐标下指数段切线外推到 V 轴的截距。

**理论对照**：

```
Vbi = (kT/q) ln(N_A N_D / n_i^2)
```

- N_A=1e15、N_D=2e15、n_i≈1e10 → Vbi ≈ 0.61 V；
- 正向"开启电压"应比 Vbi 略高（还要克服串联电阻与复合电流）；
- **合理区间约 0.55–0.75 V**。如果你跑出来是 0.2 V 或 1.2 V，按下面顺序查：`workf` 设置 → 两个 region 的掺杂是否真的赋上了（看 Net Doping 云图）→ 结处网格是否太粗。

---

## 6 题四（选做）：MixedMode 自举电路瞬态

对应文件：`decks/t4a_mixedmode_dc.in`（静态工作点）、`decks/t4b_mixedmode_tran.in`（瞬态）。前置：`t1_nmos.str` + `t3_pn_diode.str`。

### 6.1 先把电路读懂（指导书 图 1）

```
        VDD(节点①)
          │
          ├───────────────┐
          │               │
       [二极管]         nmos1(漏① 栅② 源③)
          │               │
       节点② ──C0(100fF)──┤
          │               │
          └──nmos1栅      节点③ = VOUT
                          │
                    nmos2(漏③ 栅④ 源GND)
                          │
                        GND(节点⑤)

        VIN(节点④) ── nmos2 栅
```

- 上管 nmos1 是"传输管/源跟随器"：把节点①的电位送往输出③；
- 下管 nmos2 是下拉开关：VIN 高时把③拉到 0；
- 二极管（阳极①、阴极②）+ C0（跨在②与③之间）构成**自举支路**。

**必须写进报告的假设**：指导书图 1 没有画衬底端。本 deck 取"两个 NMOS 衬底都接 GND"。衬底接法通过体效应直接改变 Vth，是结果差异的重要来源——**这是最容易漏写、又最容易被助教追问的一点**。

### 6.2 网表与 `A` 语句（任务书 (1)）

MixedMode 用 `.BEGIN … .END` 包住 SPICE 风格网表，数值器件用 `A` 语句引入（手册 `atlas_users1.pdf` 第 12 章 p.627）：

```
.BEGIN
VDD 1 0 1.0                       # 下面用 .DC 扫到 2.0 V（"上电"过程）
VIN 4 0 0.0
C0  2 3 100f
AD1 1=ANODE 2=CATHODE INFILE=t3_pn_diode.str WIDTH=5
AM1 1=DRAIN 2=GATE 3=SOURCE 0=SUBSTRATE INFILE=t1_nmos.str WIDTH=5
AM2 3=DRAIN 4=GATE 0=SOURCE 0=SUBSTRATE INFILE=t1_nmos.str WIDTH=5
.NODESET V(1)=2.0 V(2)=1.4 V(3)=0.7 V(4)=0.0
.DC LIN VDD 1.0 2.0 0.1
.SAVE OUTFILE=t4_init MASTER=t4_init.str
.END
```

语法要点（p.627 原文）：`Axxx n1=name1 n2=name2 … infile=<结构文件> [width=val]`，
其中 `nX` 是电路节点号，`nameX` 是**结构文件里的电极名**。所以：

- 电极名必须与 `.str` 里完全一致（题一给的是 gate/source/drain/substrate，题三给的是 anode/cathode）；
- 节点 0 是地；两个器件的衬底都接到 0；
- 同一个 `.str` 可以被两个 `A` 语句引用（上管、下管都用 `t1_nmos.str`），这是允许的。

**关于 `.DC` 扫 VDD**：这叫"上电扫描"，比直接给 2 V 更容易收敛，终点解就是 VDD=2 V / VIN=0 的静态工作点，` .SAVE` 把它存成 `t4_init`。如果你们的课程示例是用两次运行（先 `.OP`/`.SAVE`，再新 deck `.LOAD`），两者等价，**报告里说明用了哪种即可**。

> 补充：`WIDTH` 的单位问题见 `decks/README.md` 末节——二维电流是 A/μm，`WIDTH=5` 对应 5 μm 宽；手册示例里的 `WIDTH=5.E7` 是功率器件的整片宽度，**不要照抄**。跑完做一次量级自检。

### 6.3 瞬态（任务书 (2)）

```
VIN 4 0 PULSE 0 1 20u 0.5u 0.5u 50u 100u
.NUMERIC LTE=0.3 TOLTR=1.E-5 VCHANGE=10.
.OPTIONS PRINT RELPOT WRITE=10
.LOAD INFILE=t4_init
.LOG  OUTFILE=t4_tran
.SAVE MASTER=t4_tran
.TRAN 0.05u 220u
```

| 参数 | 取值 | 依据 |
|---|---|---|
| PULSE 幅值 | 0 → 1 V | 指导书图 2：幅值 0~1 V |
| 延迟 TD | 20 μs | 图 2：先出现 20 μs 低电平 |
| 上升/下降沿 TR/TF | 0.5 μs | 指导书正文明确 |
| 脉宽 PW | 50 μs | 图 2：高电平 50 μs |
| 周期 PER | 100 μs | 图 2：高 50 + 低 50 |
| 瞬态终点 | 220 μs | 指导书正文明确 |

> **调试建议**：220 μs 的完整瞬态在笔记本上可能跑十几分钟甚至更久。**先用 `.TRAN 0.05u 40u` 跑一小段**，确认波形趋势对了，再改成 220 μs 跑正式结果。这样能把"调参"和"出最终结果"分开，省下大量时间。

### 6.4 波形分析与自举机理（任务书 (3)）

出图：`tonyplot t4_tran.log`，X 轴选 time，Y 轴叠 v(3) 与 v(4)。

**物理链条（报告里按这四步写）**：

1. **初始状态**（VIN=0、下管关断）：二极管把节点②钳在 `VDD − Vf ≈ 2 − 0.58 ≈ 1.4 V` 附近（Vf 是低电流下的硅二极管正向压降）。此时上管栅电位只有约 1.4 V，源极(③)最多跟到 `1.4 − Vth` 量级——**这就是被阈值损失限制的高电平**。
2. **第一个正脉冲**（VIN 高）：下管导通把③拉到 0；②仍被二极管钳在约 1.4 V，于是 **C0 两端充上约 1.4 V 的电压差**（②比③高 1.4 V）。
3. **脉冲结束**：下管关断，上管开始把③往 2 V 拉。③上升时通过 C0 把②一起抬高（② ≈ ③ + 1.4 V）。
4. **自举完成**：②升高使二极管反偏，电荷无处泄放，栅源电压 Vgs ≈ 1.4 V 基本保持，上管持续导通 → ③被推到满摆幅 `VDD = 2.0 V`。**关键：C0 把栅压抬到源极之上，这就是 bootstrap 的本质。**

**一个必须核对的细节**：指导书写"③的初始高电平约 1.42 V"。按电路 1.42≈VDD−Vf 又更像节点②的电位、③≈②−Vth——两句对不上。**别靠猜**：读 `.DC` 的 v(1)–v(4)，叠画 v(2)、v(3)、v(4)、v(2)−v(3) 判定；`.NODESET`（V(2)=1.4 V(3)=0.7）只是初值猜测，不是结果。报告里如实写你的观察与依据。

> 这不是"挑刺"，而是评分点：任务书本身就要求"分析差异原因"。**能指出指导书表述与仿真结果的对应关系，比交一张波形图更能得分。**

---

## 7 结果整理与提交

### 7.1 图（任务书逐项对照）

| 题 | 必交图 | 出图要点 |
|---|---|---|
| 一 | 掩模光强分布图 | 横轴位置/μm，纵轴相对光强；**标注过渡区宽度** |
| 一 | 器件结构网格图 | 开 Mesh 显示；标出四个电极 |
| 一 | 掺杂分布图 | Net Doping 对数色标，标色标单位 cm^-3 |
| 一 | 源/漏纵向 Cutline | 标出 `Xj` 数值（结深） |
| 一 | 沟道中心 Cutline | 标出表面浓度与 `Tox` |
| 二 | Id-Vds 曲线族 | 三条曲线分别标 Vgs；纵轴单位 A/μm |
| 二 | Id-Vgs 转移特性 | 标出 Vth 与提取口径 |
| 三 | 结构网格图 | 标 N/P 区与掺杂值 |
| 三 | 正向 I-V | 建议同时给线性 + 对数两张（对数看拐点） |
| 四 | V-t 时序 | v(3) 与 v(4) 同一坐标系，标出 2.0 V 满摆幅与第一次抬升时刻 |

统一要求：300 dpi PNG、坐标轴带物理量与单位、图例清晰、文件名与 deck 输出名一致。

### 7.2 数据

- 所有关键数值都要有 CSV 支撑（TonyPlot `File → Export → Data → Displayed Only`）；
- 报告里的每个数字都能在某个 `.log`/`.csv` 里找到；
- 建议做一个 `results.xlsx` 汇总：题号/物理量/仿真值/理论值/相对偏差/备注。

### 7.3 视频（每题 5–8 分钟）

任务书要求"录视频展示建模过程与仿真结果，并与理论计算对比分析"。建议结构：

1. **30 秒**：这题要做什么、用什么工具、最后出什么图；
2. **2–3 分钟**：现场操作——打开 deck、指着关键语句讲"这行在建什么"（**不要只放录像快进**，要讲）；
3. **1–2 分钟**：结果图逐张解读（结构 → 物理量 → 曲线形态）；
4. **1–2 分钟**：与理论对比，差多少、为什么差；
5. **30 秒**：踩过什么坑、怎么解决的（这一条最能体现"是你自己做的"）。

录制建议：OBS 窗口录制 1080p、提前写好口播要点、先跑通再录（避免现场等仿真）。

---

## 8 排错手册

### 8.1 安装与启动

| 现象 | 原因 | 处理 |
|---|---|---|
| 安装程序双击无反应/一闪而过 | 需管理员 / SmartScreen 拦截 | 右键以管理员运行；兼容性设 Win7 |
| 启动报 license 错误 | 许可未导入/服务未启动/浮动服务器不通 | 看 `C:\sedatools\Doc` 的 sflm 说明；检查服务；浮动要连 VPN |
| 第一次运行弹"工作路径不可用" | 默认 `C:\sedtools\Work` 不存在（教材称其为程序小 bug） | `Edit → Preferences → Working Directory` 改成自己的目录 |
| 界面模糊、按钮点不到 | 150% 缩放 | 快捷方式 → 兼容性 → 替代高 DPI 缩放行为=应用程序 |
| 打不开结构文件/`.set` | 路径含中文或空格 | 全部搬到 ASCII 目录 |
| **TonyPlot 弹 `Error opening file: t1_mask.str`** | 该文件根本没生成：① deck 里缺 `go athena`（DeckBuild 不知道调哪个仿真器，什么都不执行）；② 产物写在了 Working Directory，不在 deck 目录 | deck 第一行写 `go athena`；在 `Preferences → Working Directory` 里找产物；或把 deck 拷到工作目录再跑 |
| **跑完在 deck 目录找不到 `.str`** | DeckBuild 把产物写到 Working Directory | 同上；或在跑之前把 Working Directory 设成 deck 所在目录 |
| **`tonyplot x.str -set x.set` 报错/打不开** | `.set` 是 TonyPlot 显示设置文件，deck 不会自动生成 | 第一次只写 `tonyplot x.str`；在 TonyPlot 里调好图后 `File → Save Set Files` 存 `.set`，以后再加 `-set` |
| 输出窗口看不到模块列表 | 没跑到 `go atlas/go athena` | 先跑一个例子，模块列表在仿真启动时打印 |

### 8.2 运行与收敛

| 现象 | 原因 | 处理顺序 |
|---|---|---|
| `max trap more than 4` | 初始值太差/网格或模型不合适，折半 4 次仍不收敛 | ①减小 vstep ②查网格高宽比 ③查电极是否落在绝缘层 ④换 gummel 过渡 ⑤最后 `maxtrap=10` |
| `Bias step cut back more than 4 times. Cannot trap.` | 同上，已折半到极限 | 教材明确要求：先确认网格密度、物理模型、迭代方法是否适当，再考虑加剧 |
| **`Cannot find the electrode for this structure`** | ATHENA 的 `ELECTRODE` **只认金属/多晶硅区域**，不能点在下层硅或绝缘层上 | 把 S/D 做成铝垫、栅做成多晶硅栅；或先确认该坐标处材料是 metal/poly（成功时会打印 `Electrode is set`） |
| `strip` 连报 `Nothing was etched` | 显影过度把胶整层溶光（或本来就没胶） | 减少 `develop` 时间（实测 `kim time=20` 可用，`time=60` 会把胶溶光）；`strip` 应 0 warning |
| `Chosen divisions are not good for the structure` | `deposit` 的 `divi/divisions` 与现有网格冲突（如 `alumin thick=0.5 divi=2`） | 改 `divisions=10`（ATHENA 会自动调整到适配值） |
| `Triangle ... have common points ... Try altering the mesh` | 顺序/mesh 不对时可能出现 | 以实跑版为准：`mirror` 在铝刻蚀之后、电极之前；若提前镜像需补右侧开孔/图形；并查边界/网格 |
| 注入时提示 `Couldn't find implant data for ... AZ1350J ... BARRIER ... used` | 正常提示：光刻胶按"离子不可穿透材料"处理，正是掩模作用 | 无需处理 |
| 注入/氧化结果明显不对 | 网格太粗、或掩模没生效 | 出中间结构图（每步 `structure outfile=` + `tonyplot`）逐段确认 |
| 曲线族纠缠或重合 | `outf=`/`load infile=` 顺序错，栅压没加上 | 按 §4.2 模板重排 |
| 击穿附近算不完且没结果 | 电压扫描跨过雪崩点（张林教程明确：算不完不保存） | 改用电流扫描：`contact name=... current` + `solve imult istep=... ifinal=...` |
| 节点数超限 | 二维上限 20000 | 放稀 `spac`，减少 `line`，或减小仿真区域 |

### 8.3 出图与数据

| 现象 | 处理 |
|---|---|
| overlay 后曲线缺一条 | 检查对应 log 是否真的生成（工作目录里看文件）；`log outf=` 必须出现在 `solve` 之前 |
| 剖面图数值对不上 | Cutline 起点坐标取错；用鼠标悬停读坐标后重拖 |
| 导出的 CSV 只有一行 | 导出时没选"Displayed Only"，或当前激活的图不是目标曲线 |
| 图上一片蓝看不出结构 | 色标范围不对；Contours 里手动设 min/max 或改用对数色标 |

### 8.4 编码与文件格式（容易被忽略）

| 现象 | 原因 | 处理 |
|---|---|---|
| deck 报语法错误，行号指向的语句明明是对的 | 该行前后有**中文注释**，老解析器按 GBK 代码页处理非 ASCII 字符出错 | 把该文件所有中文注释删掉或改成英文，重跑；`decks/` 里的中文注释只是为了你好读，删掉不影响语句 |
| 中文路径下生成的文件名乱码/打不开 | 文件系统编码转换（见 §1.5 第 1 条） | 工作目录、文件名全英文 |
| Word 里插图变形/模糊 | 直接用截图而非 TonyPlot 导出 | 用 TonyPlot `File → Export → Image` 导 300 dpi PNG |

---

## 9 速查表

### 9.1 常用语句

| 目的 | 语句 |
|---|---|
| 启动工艺仿真 | `go athena` |
| 启动器件仿真 | `go atlas` |
| 定义网格线 | `line x loc=0.5 spac=0.01` / `x.mesh loc=… spac=…` |
| 初始化衬底 | `init silicon orient=100 c.boron=1e15 two.d` |
| 热氧化/退火/推结 | `diffuse time=60 temp=1050 dryo2 hcl=3` |
| 离子注入 | `implant phosphor dose=5e15 energy=80 pearson tilt=7` |
| 沉积 | `deposit alumin thick=0.5 divisions=10` / `deposit name.resist=AZ1350J thick=0.8` |
| 刻蚀 / 剥胶 | `etch oxide left p1.x=0.3` / `strip` |
| 镜像 | `structure mirror right` |
| 存结构 | `structure outfile=x.str` |
| 定义电极 | `electrode name=gate x=1.0 y=-0.1`（只能落在金属/多晶硅上；衬底用 `backside`） |
| 选模型 | `models conmob fldmob srh auger bgn` |
| 界面电荷（固定电荷） | `interface qf=3e10 s.n=1e4 s.p=1e4`（qf 不是陷阱密度） |
| 接触功函数 | `contact name=anode workf=4.97` |
| 解初值 | `solve init` |
| 扫描 | `solve vdrain=0 vstep=0.1 vfinal=3 name=drain` |
| 存 log | `log outf=x.log` … `log off` |
| 提取 | `extract name="Xj" xj silicon mat.occno=1 x.val=0.15 junc.occno=1` |
| 出图 | `tonyplot x.str` / `tonyplot -overlay a.log b.log` |
| MixedMode 块 | `.BEGIN … .END` |
| MixedMode 数值器件 | `A1 1=DRAIN 2=GATE 3=SOURCE 0=SUBSTRATE INFILE=x.str WIDTH=5` |
| 瞬态 | `.TRAN 0.05u 220u` |
| 脉冲源 | `VIN 4 0 PULSE 0 1 20u 0.5u 0.5u 50u 100u` |

### 9.2 单位

| 量 | 单位 | 备注 |
|---|---|---|
| 长度/坐标 | μm | ATHENA/ATLAS 默认 |
| 掺杂浓度 | cm⁻³ | |
| 注入剂量 | cm⁻² | |
| 温度 | ℃ | |
| 时间（扩散） | 分钟（默认） | 可用 `seconds`/`hours` 改 |
| **二维电流** | **A/μm** | 报告中必须标 |
| 电容（二维） | F/μm | |
| MixedMode `WIDTH` | 与 A/μm 配套的第三维宽度（μm） | 见 decks/README.md |

### 9.3 一个 deck 的标准骨架

```
go athena|atlas
# --- 结构 ---
mesh / line / region / doping / electrode
# --- 模型 ---
models / interface / contact / material
# --- 数值 ---
method
# --- 求解 ---
solve init
log outf=... ; solve ... ; log off
# --- 输出 ---
save / structure outfile=...
tonyplot ...
# --- 提取 ---
extract ...
quit
```

---

## 附录 A decks 与题目对应表

| 文件 | 题 | 关键输出 | 首次运行检查点 |
|---|---|---|---|
| `decks/t1_athena_nmos.in` | 一 | `t1_mask.str`、`t1_nmos.str`、Xj/Tox 提取 | 节点数<20000；四个电极齐全 |
| `decks/t2_atlas_nmos_iv.in` | 二 | `t2_idvds_vg*.log`、`t2_idvgs.log`、Vth | 三条曲线单调分离 |
| `decks/t3_atlas_pn_diode.in` | 三 | `t3_pn_diode.str`、`t3_forward.log`、Von | Von 在 0.55–0.75 V |
| `decks/t4a_mixedmode_dc.in` | 四(1) | `t4_init.*` | 网表不报电极名不匹配 |
| `decks/t4b_mixedmode_tran.in` | 四(2)(3) | `t4_tran.log`、V-t 图 | 先用 40 μs 试跑 |

详细的运行顺序、检查点与"哪些需要你改"见 `decks/README.md`。

## 附录 B 学习资料的最短路径

| 想学什么 | 看哪一份 | 看多少 |
|---|---|---|
| 装完怎么上手 | `Silvaco资料/quick start/tcad_quickstart_windows.pdf` | 全 14 页 |
| 光刻怎么写 | 唐龙谷教材 2.3.7 节（例 2-80） | 约 10 页 |
| 完整 MOS 工艺流程 | 唐龙谷教材 2.4 节（例 2-81）+ 张林教程 Chap 6 | 约 15 页 |
| 器件特性怎么扫 | 唐龙谷教材 3.6 节 + 张林教程 Chap 3/5 | 约 15 页 |
| 收敛问题 | 唐龙谷教材 3.5 节 | 约 8 页 |
| MixedMode | `atlas_users1.pdf` 第 12 章（p.611 起）+ 张林教程 Chap 9 | 约 20 页 |
| 击穿仿真 | 张林教程 Chap 8（电流扫描） | 2 页 |
| 语法查不到 | 对应 `*_users1.pdf` 的 Statements 章节 | 按需 |

> 不要从头读手册（atlas_users1 有 1508 页）。**先抄一个最像的例子，改到能用，再查手册补细节**——这是 quick start 第 3 章和教材都在强调的学习方法。
