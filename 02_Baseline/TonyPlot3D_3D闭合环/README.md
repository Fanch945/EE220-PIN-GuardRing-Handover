# TonyPlot3D · 3D 闭合方环结构（结构 only，未 solve）

与 [`../GGB_3D展示/`](../GGB_3D展示/) 并列：GGB 是**几何示意**（手工绘制、层高放大 200×），这里是**可被 Silvaco TonyPlot3D 打开的 3D 网格结构**（ATLAS `mesh three.d` 实际生成）。**两者都只是几何/网格；没有 3D 电学结果。**

## 文件

| 文件 | 说明 |
|---|---|
| `grp_pin_2ring_closed_3d.in` | ATLAS 3D 结构 deck（只建网/掺杂/电极，**无 solve**） |
| `grp_pin_2ring_closed_3d.str` | **TonyPlot3D 可直接打开**的 3D 结构（28.7 MB） |
| `grp_pin_2ring_closed_3d_out.txt` | 生成时的 ATLAS 输出（Mesh statistics） |
| `TonyPlot3D_closed3D_topview_netdoping.png` | **从 .str 的 y=0 表面节点重画的顶视图**（p⁺ 橙 / n⁻ 浅蓝），用来核 "环是否闭合"；**数据重画，不是 TonyPlot3D 截图** |
| `README_原工作记录.md` | 从 `Proj/group/3d/README.md` 原样复制的记录（含两处早期条带误区和修正） |

## 结构尺寸（与 2D baseline 的横截面一致，只是补上 z 方向）

- 硅体：x 0–5000、y 0–550、z 0–5000 μm（单块 silicon）。
- 背景 N⁻ 1e14；背面 N⁺（y 549.8–550）整面 1e20。
- 阳极 p⁺：**x 1000–4000 × z 1000–4000 × y 0–0.2**（3000×3000 的方块）。
- **GR1 闭环**（深 0.5）：外 900–4100、内 940–4060（宽 40、距阳极 60）——由 4 条 p⁺ box 拼成闭环（上/下/左/右）。
- **GR2 闭环**（深 0.7）：外 810–4190、内 850–4150（宽 40、距 GR1 50）——4 条 p⁺ box 拼成闭环。
- 阳极金属：x、z 各 1010–3990（比 p⁺ 内缩 10 μm）；阴极：整个底面。**两环没有金属电极（浮空）**。

## 网格规模（实测）

- **192,200 节点** = 3,100 点/平面 × **62 个 z 平面**；
- **364,658 个棱柱**；每平面 5,978 个三角形；钝角三角形 0；
- 输出里 `Warning: No Solution Present. Writing mesh only.` → 表示**只建了结构、没有电学解**（正常）。
- 网格是**示意级（较粗）**；可用于讲 3D 闭合几何/做以后 3D 计算的起点，**不能**用于定量 3D 电场、电流、BV 或“环间耦合”的结论。

## 顶视图说明了什么

`TonyPlot3D_closed3D_topview_netdoping.png` 从 .str 的表面节点（y=0）按 net doping 的正负重画：可以看到**两个完整闭合的方框**（GR1、GR2）围住阳极 p⁺ 方块，四个角也连接上（不是条带）。这同时验证了 .str 里的 8 条 p⁺ box 确实拼成了闭环。

> 没有 TonyPlot3D 窗口截图：早前 CUA 桌面授权超时，未拿到界面。若需要真正截图，可在有桌面时打开下面命令的窗口。

## 在 TonyPlot3D 里打开

```text
E:\SoftwareColl\SilvacoTCAD\sedatools\exe\tonyplot3d.exe  <此目录>\grp_pin_2ring_closed_3d.str
```

或先开 TonyPlot3D → File → Open。左键拖=绕中心旋转（转到俯视）；中键拖=平移；右键拖=缩放。默认按材料着色（全是 Silicon 单色）→ 打开 **Contours → Net Doping** 才能看到 p⁺/n⁻ 的方块/方框。（操作细节见 `README_原工作记录.md`。）

## 不要让早期“条带版”混进来

工作仓库 `Proj/group/3d/` 里还有两份更早的 3D 文件 `grp_pin_0ring_3d` / `grp_pin_2ring_3d`：它们是把 **2D 截面沿 z 平移拉伸**出来的，p⁺ 是**沿 z 贯穿的条带（stripe），不是绕一圈的闭合环**（原记录已更正）。**本 handover 目录只放真正的 `closed_3d`**；那两份条带版没有放进来，避免被误称为"环的三维模型"。
