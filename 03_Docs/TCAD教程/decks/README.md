# decks/ 参考 deck 说明

本目录是**参考脚本**。其中题一（`t1a_litho.in`、`t1_athena_nmos.in`）已于
2026-12-15 在**本机实机验证**（Silvaco TCAD 2020 Windows：Athena 5.22.3.R /
Atlas 5.30.0.R / DeckBuild 5.0.10.R / TonyPlot 5.0.22.R）；题二、题三、题四
（`t2`、`t3`、`t4a`、`t4b`）仍为**未实跑模板**，首次运行请按下面的检查点核对。

## 文件清单

| 文件 | 对应任务 | 输入依赖 | 主要输出 | 实机状态 |
|---|---|---|---|---|
| `t1a_litho.in` | 题一 (1) 光刻成像 | 无 | `t1_mask.str`（掩模+光强，contrast 0.9988） | ✅ 已实跑 |
| `t1_athena_nmos.in` | 题一 (2)(3) 完整工艺 | 无 | `t1_mask.str` / `t1_resist.str` / `t1_nmos.str`（四电极） | ✅ 已实跑（0 error，4 电极齐全） |
| `t2_atlas_nmos_iv.in` | 题二 NMOS 直流特性 | `t1_nmos.str` | `t2_idvds_vg*.log`、`t2_idvgs.log` | ⬜ 待实跑 |
| `t3_atlas_pn_diode.in` | 题三 PN 二极管正偏 | 无 | `t3_pn_diode.str`、`t3_forward.log` | ⬜ 待实跑 |
| `t4a_mixedmode_dc.in` | 题四 (1) 网表+静态工作点 | `t1_nmos.str`、`t3_pn_diode.str` | `t4_init.*` | ⬜ 待实跑 |
| `t4b_mixedmode_tran.in` | 题四 (2)(3) 脉冲+瞬态 | `t4_init`、两个 `.str` | `t4_tran.log` | ⬜ 待实跑 |

**使用方式**：把整个目录复制到**纯英文、无空格**的工作目录（例如
`E:\SoftwareColl\SilvacoTCAD\sedatools\work\t1_nmos_proc`），在 DeckBuild 里打开运行。
**输出文件写在 DeckBuild 的 Working Directory（Preferences → Working Directory），
不是 deck 文件所在目录** —— 找不到产物时先看这里。

## 实机验证记录（2026-12-15）

环境：`E:\SoftwareColl\SilvacoTCAD\sedatools`（SilvacoTCAD_2020 Windows）。
Athena 5.22.3.R 输出窗口模块状态：ATHENA / SSUPREM4 / Monte Carlo Implant /
ELITE / Monte Carlo Etch & Deposit / **OPTOLITH** 全部 Enabled。

`t1a_litho.in` 单独跑（`athena.exe` 批处理）：

- 0 error；`Image contrast = 0.998781`；生成 `t1_mask.str`（15.2 KB）。

`t1_athena_nmos.in` 整段跑：

- 0 error；四个电极全部成功设置（gate 落在 polysilicon：x 0.35~1.65；
  source/drain 落在 aluminum：0~0.28 与 1.72~2.0；substrate backside）。
- 生成 `t1_mask.str`(14 KB)、`t1_resist.str`(1.2 MB)、`t1_nmos.str`(2.2 MB，镜像前 1.0 MB)。
- Atlas 5.30.0.R 能读入 `t1_nmos.str`：5932 节点 / 11526 三角形 / 4 电极 / 6 区域，
  `solve init` 正常。
- 结构保存时有约 400 条 `Mesh failed self test convert to SDB: triangle ... lacks gas node`
  警告——**不影响 Atlas 使用**（已实测读入+求解正常）。
- ⚠️ **尚未解决：电学冒烟检查未通过。** 实测 Id–Vg（Vg 从 −10 V 到 +5 V）Id 几乎不变
  （≈6.7e-4 A/μm，变化 <1%）；Id–Vd 在 ±V 下对称线性（≈150 Ω）→ 源漏之间等于一条
  不受栅控制的"电阻直通"。可能原因（按排查顺序）：
  1. **注入掩模没生效**：`t1_resist.str` 里右侧确有 AZ1350J（已看图确认），
     但还要在 `t1_nmos.str` 的 **Net Doping 云图**上确认 n+ 只在两侧、栅下是 p 型；
     若整面 n+ → 查 `layout` 极性/显影时间/`implant` 掩模；
  2. **结深过深把沟道穿通**（60 min 1050℃ 推结 + 5e15 注入）：看 Cutline 的结深与沟道长度；
  3. 栅介质/栅接触问题：可把栅改成铝栅做对照。
  **结论：t1 的"光刻成像"与"工艺结构生成"已可用；"器件电学"这一步还要按上面排查。**
  题一交的是工艺结构 + 结深/掺杂图，**不依赖**这一步的通断；但题二要靠它，所以先修这个。

## 跑题一必看的 6 条实跑经验（都是本机实测踩过的）

| # | 坑 | 现象 | 正确做法 |
|---|---|---|---|
| 1 | **deck 缺 `go athena`** | 只跑 `illumination … image … structure` 那一小段时，t1_mask.str 不生成，TonyPlot 弹 "Error opening file: t1_mask.str" | deck 第一行必须是 `go athena`；否则 DeckBuild 不知道调哪个仿真器 |
| 2 | **`.set` 不存在** | deck 里写 `tonyplot x.str -set x.set`，但从来没生成过 x.set | `.set` 是 TonyPlot 的**显示设置文件**，要在 TonyPlot 里调好图后 `File → Save Set Files` 手动保存；首次出图只写 `tonyplot x.str`（本目录已改成这样） |
| 3 | **产物不在 deck 目录** | 在 `Proj\decks` 里找 `.str` 找不到 | 产物写在 **Working Directory**；或把 deck 拷到工作目录再跑 |
| 4 | **`develop kim time=60` 过度显影** | 光刻胶被整层溶掉 → `strip` 连续 3 次 "Nothing was etched" → 注入变成无掩模，器件没有沟道 | 改 `develop kim time=20 steps=4 substeps=10`：实测开口 x<≈0.22 μm、x>0.25 的胶保留，`strip` 正常（0 warning） |
| 5 | **`mirror right` 放最后会报错** | `Triangle 5171 and triangle 11427 have common points … Try altering the mesh` | 把 `structure mirror right` 挪到接触孔/淀积之前；镜像后再做全器件（0~0.3 与 1.7~2.0）的接触孔/金属 |
| 6 | **电极不能点硅** | `electrode name=source x=0.15` → `Cannot find the electrode for this structure` | ATHENA 的 `ELECTRODE` **只认 metal / polysilicon 区域**（手册 6.17 节）。本 deck 用"多晶硅栅 + 铝源漏垫"：栅 `x=1.0 y=-0.1`（poly），源/漏 `x=0.15/1.85 y=-0.2`（aluminum），衬底 `backside` |
| 7 | **layout 极性** | 最初按"lay.clear = 透光"写，结果光强图是**右边亮**、显影后胶留在左边 → 注入窗口方向反了 | ★实测标定：**`lay.clear` 画出来的区域是暗的（遮光）**，没画的才透光。要透光在 x<0.35，就 `layout lay.clear x.lo=0.35 z.lo=-3 x.hi=2.0 z.hi=3` |
| 8 | **栅与源漏的铝要留缝** | 若 `etch poly left p1.x=0.30` 与 `etch alumin right p1.x=0.30` 都切在 0.30，铝垫会贴到多晶硅栅边缘（可能短接） | 现在把栅左边界放 0.35、铝右边界放 0.28，留 0.07 μm 缝 |

另外两条实测记录：

- `deposit alumin thick=0.5 divi=2` → `Chosen divisions are not good for the structure`；
  改 `divisions=10`（ATHENA 会自动调成适配网格的 12 层）。
- 注入时出现 `Couldn't find implant data for ... AZ1350J ... BARRIER ... will be used`
  属**正常提示**：光刻胶被当作"离子不可穿透材料"，正好起掩模作用。

## 关于 WIDTH 单位（题四，未实跑）

MixedMode 手册（`atlas_users1.pdf` p.627）对 `A` 语句的定义：`WIDTH` 把二维 ATLAS 算出的
端电流乘上该参数以计入第三维。二维 ATLAS 电流是 **A/μm**，所以 `WIDTH=5` 对应 5 μm 宽。
手册功率二极管示例的 `WIDTH=5.E7` 是整片芯片量级，**不要照抄**。跑完 t4 做量级自检：
`I(A) ≈ I(A/μm) × WIDTH`，与手算导通电流（μA~mA）比。

## 首次运行检查点（题二~题四，未实跑，逐条核对）

| 检查点 | 通过标准 | 不通过怎么办 |
|---|---|---|
| 网格节点数 | 输出窗口 node 数 < 20000 | 放大 `spac` 或减少 `line` |
| 题二曲线族 | overlay 后三条曲线**单调分离**（Vgs 越大饱和电流越大） | 检查 `outf=` 保存与 `load infile=` 顺序 |
| 题三开启电压 | `Von` 在 0.55~0.75 V | 检查 `workf`、两个 region 的掺杂是否生效、结处网格 |
| MixedMode 网表 | 不报 node/electrode 不匹配 | 电极名必须与 `.str` 里的完全一致 |
| 瞬态波形 | ④高时③≈0，④低时③抬高 | 先把 `.TRAN` 终点改成 40u 缩短调试周期 |

## 遇到不收敛的处理顺序

1. 减小电压步长（`vstep=0.1` → `0.05`）
2. 检查网格质量（高宽比过大的三角形要稀释）
3. 检查是否有电极落在绝缘层/耗尽区撞到欧姆接触
4. 换迭代方法：`method gummel` 先跑几步再 `method newton`
5. 最后才加大 `maxtrap`

## 关于本目录 deck 里的中文注释

Silvaco 老版解析器按本地代码页（936/GBK）读输入文件，**部分版本会在中文注释附近报
语法错误且行号指不到注释上**。本机实测：Athena 5.22.3.R 对中文注释（UTF-8 保存）**没有**
报错；但换机器/换版本仍可能出问题。若报"语句看着没问题却语法错"，把中文注释删掉或改英文，
语句本身不用动。

## 参数来源与改编声明（写进报告用）

- 光刻段语句：改编自唐龙谷教材 例 2-80「完整的光刻流程」。
- 工艺流程骨架：改编自唐龙谷教材 例 2-81「MOS 集成工艺」，并按任务书替换为
  "初期热氧化 + AZ1350J 光刻 + 双步磷注入 + 退火推结 + 接触孔 + 铝"流程。
- 曲线族多 log 叠加：改编自《Silvaco 傻瓜教程—张林》Chap 3/6/7。
- MixedMode 网表与 `A` 语句：改编自 `atlas_users1.pdf` 12.3 示例与 12.4.1 语法。
- 所有**具体数值**（剂量、能量、温度、时间、尺寸、掺杂）是按教材典型值与任务书约束
  （N=2e15 / P=1e15 / VDD=2V / C0=100fF / 宽度 5μm / 时序 20-50-50μs）自取的，
  **必须按你自己的理论计算调整**，并在报告中记录最终取值与理由。
