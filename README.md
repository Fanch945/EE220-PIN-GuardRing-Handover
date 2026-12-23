# EE220 · 硅 PIN 双保护环复现 · 交接仓库（Handover）

> **状态（2026-12-24）：Part A 阶段讨论版。**
> 本仓库只放**整理好的交接资料**；运行中的草稿/原始 `.str` 留在个人工作仓库。
> **先看 [四页交接简报](04_Results/GuardRingProj_v0.6_小组交接简报.pdf) 与 [教程勘误](04_Results/勘误.md)。** 已有同网格低压对照、无环 600 V 粗网格扫描和电离开关复核。双环尚无非零解，BV 与暗电流待验证。

## 目录

| 目录 | 内容 |
|---|---|
| [`01_Lab_Tutorial/`](01_Lab_Tutorial/) | **Lab 教程**：八册 TCAD 教程 v1.1（`00`–`07`，md + docx）、`README.md`、`勘误与修订记录_2026-12-23`、`assets/`。直接复制自已整理优化的 `Proj/tutorial/`，没有改动。 |
| [`02_Baseline/`](02_Baseline/) | **Baseline 模型文件（0/1/2 环）**：`baseline_0ring.in`、`baseline_1ring.in`、`baseline_2ring.in` + [`README.md`](02_Baseline/README.md)（结构/材料/仿真/网格/计算说明）+ [`模型局限与踩坑`](02_Baseline/模型局限与踩坑_2026-12-24.md)（数据、warning、与论文距离、8 张问题对照图及高压电流、场图）。 |
| [`03_Docs/`](03_Docs/) | **公用文档**：论文、Project 要求、5 人分工方案、TCAD 指导书/综合教程/安装报告/验收清单/参考 deck。 |

## Baseline 一眼看（同网格 20,072 节点、单块硅 + 掺杂窗口 + 环侧壁 x 加密）

| 文件 | 环 | 扫描到 | v0.5 已有状态 |
|---|---|---|---:|
| `baseline_0ring.in` | 无 | 12.5 mV | 到 12.5 mV（6 点） |
| `baseline_1ring.in` | 仅内环（0.5 μm） | **0.1 V** | 到 0.1 V（66 点） |
| `baseline_2ring.in` | 内环 + 外环（0.7 μm） | 12.5 mV | **仅 0 V**（尚无首非零解） |

**目前没有可用的 BV / 暗电流**；粗网格 H2 的阈值（约 267 V）不是网格收敛的击穿电压。详见 `02_Baseline/README.md`。

## 使用约定

- **公开（public）**：组员/老师直接访问，无需邀请。
- **低频更新**：只在交接材料整理后更新。
- clone：`git clone https://github.com/Fanch945/EE220-PIN-GuardRing-Handover.git`
- [04_Results](04_Results/) 包含 11 份历史输入、可复查 CSV、绘图与核对脚本。[电离对照](04_Results/next/) 的 6 份新输入全部待测。

## 相关

- 论文：Rezaei, Dehghan Nayeri & Rezaeian, *IET Circuits Devices Syst.* **16**(6):491–499 (2022), DOI 10.1049/cds2.12120
- 课程：EE220 半导体器件物理 · Project 小组论文复现
