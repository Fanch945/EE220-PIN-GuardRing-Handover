# Baseline 模型（0 / 1 / 2 环）· 2026-12-24

来源：v0.5 的 **X 系列**（`01_cases/X0_none.in`、`X1_to100mV.in`、`X2_mesh.in`）。
只把文件内的案例名/输出名改成 `baseline_*`，**网格、掺杂、电极、模型、求解设置、偏压序列原样未动**。
三份共用同一张侧壁加密网格，可在共同接受偏压下核对结构和低压起步。不同终点不能用于耐压排名。参见[阶段结果](../04_Results/)。
>
> **当前模型局限、与论文的距离、踩过的坑（含 8 张前后对照图）：** [`模型局限与踩坑_2026-12-24.md`](模型局限与踩坑_2026-12-24.md)
>
> **3D 演示**：[`GGB_3D展示/`](GGB_3D展示/)（GeoGebra `.ggb` 模型 + 截图 + `先读说明.md`；**只是几何示意**：平面方形为假设、掺杂层高度放大 200×、颜色不代表电场/浓度，电学量以 ATLAS 为准）。
>
> **TonyPlot3D 3D 闭合环**：[`TonyPlot3D_3D闭合环/`](TonyPlot3D_3D闭合环/)（ATLAS 3D `closed` 结构 .in/.str + 顶视核对图 + README；**192,200 节点、62 z 平面，只建结构、未 solve**；是真实闭合方环网格，但网格为示意级，不能用于 3D 电学结论）。

| 文件 | 环 | 环的位置（左；右镜像） | 扫描终点 | v0.5 已有结果 |
|---|---|---|---|---:|
| `baseline_0ring.in` | 无 | — | 12.5 mV | 到 12.5 mV（6 个 log 点，0 warning） |
| `baseline_1ring.in` | 仅内环（第一环） | x 900–940，深 0.5 μm | **0.1 V** | 到 0.1 V（66 点；8 warning，0 Cannot trap） |
| `baseline_2ring.in` | 内环 + 外环 | 另：x 810–850，深 0.7 μm | 12.5 mV | **仅 0 V**（6 次非零尝试均失败，12 warning） |

> 1 环的扫描终点是 0.1 V（v0.5 的 `X1_to100mV`，目前最远的单环工作点）；0 环和 2 环的终点保持各自短测的 0.0125 V（2 环尚未有非零解）。
> 3 个文件都只跑到低压；**没有 BV，也没有可用的暗电流**（两端电流不闭合）。详见 v0.5 的问题与测试清单。

> **另外**：`baselineBV_0ring/` 是 0 环（单块硅粗网格 8632、同 H2_box）的**提流重测**：compliance 1e−2、0→600 V；结果见模型局限 §1.2。它不是 baseline_0ring（X0 细网格 12.5 mV 短测）的替代，也不属于 0/1/2 环 baseline 家族。`baselineBV_0ring/` 只放 .in/.log/stdout；完整 .str 在工作仓库。

## 结构（2D，单位 μm）

- 二维 **单块硅**（`region num=1 material=silicon`）：x 0–5000，y 0–550；**不再使用多 region 分区**（v0.2 的五区写法已验证会带来左右不对称，弃用）。
- 背景掺杂 `n.type 1e14`（N⁻ 漂移区）。
- 阳极 p⁺：x **1000–4000**，y **0–0.2**，`p.type conc=2.00001e19`（叠加背景后净约 −2×10¹⁹ cm⁻³）。
- 阴极 n⁺：x 0–5000，y **549.8–550**，`n.type conc=9.99999e19`（叠加后净约 +1×10²⁰ cm⁻³）。**0.2 μm 这个背面厚度是论文没有给出、我们自己的假设**。
- 内环（第一环）：x **900–940** 与 **4060–4100**（宽 40，距阳极边缘 60），y **0–0.5**，p⁺ 2.00001e19。
- 外环（第二环）：x **810–850** 与 **4150–4190**（宽 40，距内环 50），y **0–0.7**，p⁺ 2.00001e19。
- 环是**浮空**的 p⁺ 掺杂窗口，**没有金属电极**；只有两个电极：
  - `electrode name=anode top x.min=1010 x.max=3990`（金属比 p⁺ 两侧各内收 10 μm，用于避开跨结接触）
  - `electrode name=cathode bottom`

## 材料 / 物理模型 / 求解

```text
material material=silicon taun0=2e-7 taup0=1e-5 mun=1500
models srh auger bgn fldmob print temp=300
impact selb
method newton trap maxtrap=2 climit=1e-4
output e.field impact
```

- 材料 Silicon；电子寿命 2e−7 s，空穴寿命 1e−5 s，电子迁移率 1500；温度 300 K。
- SRH + Auger + BGN + 场相关迁移率（fldmob）；碰撞电离 Selberherr（`impact selb`）。
- Newton + trap，maxtrap=2，climit=1e-4；输出 `e.field`、`impact`。

## 网格

- 单块硅**侧壁加密网格**：**20,072 节点 / 39,552 三角形**（v0.5 实测，0 error 生成）。
- x 向：在四条环侧壁（810/850/900/940 及镜像 4060/4100/4150/4190）加密，典型间距 0.65–0.75 μm；主结 x=1000/4000 一带约 4 μm；**中央 x=1750、2500、3250 μm 三处指定 spac=150 μm**（较粗）。
- y 向：近表面至 0.2 μm 很密（0.01–0.02 μm 级），向体内逐步放粗（到 y=550 μm）。
- 旧经验“2D ≤ 20,000 节点”在 v0.5 中未在课程通知里查到硬限制；本组 20,072 节点实跑可生成，X1 已跑到 0.1 V。**换机器/版本请以实际报错为准。**
- 详细逐行见 `.in` 里的 `x.mesh` / `y.mesh`。

## 计算部分（三份相同的主干）

```text
solve init
log outf=baseline_<n>ring.log
solve vcathode=0
save outfile=baseline_<n>ring_zero_check.str
solve vcathode=0.00625
save outfile=baseline_<n>ring_probe.str
solve vcathode=0.0078125 vstep=0.0015625 vfinal=<0.0125 或 0.1> name=cathode
save outfile=baseline_<n>ring_last.str
log off
quit
```

- 阳极接地，扫阴极 `vcathode`；反偏 VR = Vc − Va。
- 每例产生：`baseline_<n>ring.log`（.log 的 d 行是接受点）、`_zero_check.str`、`_probe.str`（6.25 mV）、`_last.str`（终点或最后接受的解）。
- **以 `.log` 的接受序列为准**；文件名里的 `probe/last` 不代表一定收敛（2 环的 probe/last 实际仍是 0 V 附近；不要当非零解）。

## 参考与结果出处

- v0.5 **完整复盘与待测工程**：`GuardRingProj_v0.5_完整复盘与待测工程.zip` 的 `GR_v05/`（49 例；本 baseline 的源文件在 `GR_v05/01_cases/`）。
- v0.5 的关键结论：同网格下无环/仅内环/仅外环都能到 12.5 mV；仅内环延长到 0.1 V；**双环仍只有零偏**。
- 更早的 `S3_box`（12,168 节点，到 50 V，主结镜像/场图对照）**没有**放进本 baseline；它和 X 网格不是同一张网格，不能直接与 X1 相减来算保护环收益。
