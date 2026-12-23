# EE220 硅 PIN 保护环　Part A 阶段交接

**2026-12-24　·　讨论版 v0.6**　[四页简报](GuardRingProj_v0.6_小组交接简报.pdf) ｜ [仓库快照](https://github.com/Fanch945/EE220-PIN-GuardRing-Handover/tree/7d2e85593b3ed53ee4d0ac550448720640d7344e) ｜ [论文](https://doi.org/10.1049/cds2.12120) ｜ [教程勘误](勘误.md) ｜ [碰撞电离待测](next/README.md)

### 先看三件事

1. **环结构**　相同的 20,072 节点网格下，无环到预设 12.5 mV，内环到预设 100 mV，双环仅 0 V。用来核结构和求解起步。双环没有有效非零点，暂不比较高压增益。零偏掺杂见 [X2_top.csv](data/X2_top.csv)。
2. **电场**　无环 50 V 的中心线峰值 44.82 kV/cm，边缘峰值 254.66 kV/cm。5→50 V 时中心线顶部 30 μm 的电势差增加了约 44.9998 V。硅厚 550 μm，主结 p⁺ 深 0.2 μm，显示薄有几何原因。600 V 结果只来自粗网格，见仓库中《模型局限与踩坑》§2.1。
3. **电离与求解**　J3/Joff 已比较开启与关闭。50 V 节点场几乎一样，74 V 求解结果明显分化。尚未实跑两种不同的电离模型。600 V 是粗网格扫描终点。暂不报告 BV、暗电流或环间收益。先交接，再做可选对照。

![同一个无环结构的电场图](figs/field.png)

A、B、C 同取 M1x_low 的 50 V，B 单独截顶。D 比较 5 V 与 50 V。横纵轴独立缩放。请勿从伪彩图反推耗尽边界。

![无环电流曲线](figs/iv.png)

阴极电流取幅值，反偏为 Vc − Va。498.57 V 的空心点仅由 498、500 V 两条记录插值。工程中电流按 A/μm 读取，论文电流归一化未核准。

### 怎样复查

**无需 TCAD**　从本文件所在目录运行 `python tools/check.py`，只用 Python 3 标准库。运行 `python tools/plot.py` 可从 CSV 重画上面两图，需要 NumPy、Matplotlib 和中文字体。脚本没有网络请求。可直接翻阅 [样例摘要](data/runs.csv)、[原始电流六列](data/accepted.csv) 或 [迭代末行](data/newton.csv)。

**用 ATLAS 复现**　把 [cases](cases/) 下所需的单份 .in 复制到空工作目录，先运行 baseline_0ring.in，再看 baseline_1ring.in 和 baseline_2ring.in。存好运行窗口全文，核对 log 的 d 行及结构文件内部偏压。双环运行若未取得非零解，打开 baseline_2ring_zero_check.str，查看顶部 1 μm 的净掺杂。x = 830、920、1010 μm 的最深 p 型节点分别为 0.7、0.5、0.2 μm。避免用 probe / last 的文件名判断成功。原工程的“trial”注释保留，状态以 runs.csv 为准。

| 想查的内容 | 文件或入口 | 如何解读 |
|---|---|---|
| 同网格起步 | [cases](cases/) 中三份 baseline_*.in 与 XO_outer.in | 对应 v0.5 的 X0_none、X1_to100mV、X2_mesh、XO_outer。前三份只改了样例标识。XO_outer 为仅外环补充样例。 |
| 高压粗网格 | H2_box、baselineBV_0ring | 限流由 1e-5 改为 1e-2，原 144 个点六列一致，重测共 307 点。与三份 X 系列分开。 |
| 无环加密 | S3_box、J3_box、M1x_low、M1x_high | M1x 只修改三处中央 x 锚点。S3 与 low、J3 与 high 分别比较。两份 M1x 前 20 条完全相同。 |
| 电离开关 | [历史开关清单](data/impact_audit.csv) 与 [50 V 全节点配对](data/J3_on_off_50V.csv) | v0.5 的 49 例单独统计，另列本次 3 个新样例。J3 与 Joff 的共同偏压可查，Joff 只扫到 76 V。 |
| 数值方法 | [Newton 记录](data/newton.csv) | 非零偏压尝试的打印值、迭代次数、末行六列及是否出现端表。四舍五入的尝试电压不能替代 log 中已接受点。星号按原样保留。 |
| 结构截线 | [profiles](data/profiles.csv) 与 [peaks](data/peaks.csv) | x = 1000、2500、4000 μm。边缘窗口为两侧结边各 ±20 μm、y ≤ 5 μm，中心取 x = 2500 μm、y ≤ 5 μm。50 V 三角形用 mesh50_tri 的 1 起始编号关联 mesh50_nodes。 |
| 输入追溯 | [输入与日志摘要](data/inputs_sha256.csv) 和 [结构摘要](data/structures_sha256.csv) | SHA-256 对应原始字节。Git 换行转换会影响摘要。未携带原始 .str、软件环境横幅或主机信息。 |

### 组内如何回传

A 管理固定输入、网格与求解状态。B 检查间距和左右镜像。C 检查环深、环数及首个非零解。D 复画同一窗口的场图和中心截线。E 核查电流判据与论文条件。以上为本轮建议，不更改课程分工。

每次回传请附版本、唯一改动、输入文件、已接受电压、首次失败尝试、两端电流、停止原因和结构内部偏压。把没有达到的量留空。环之间用相同偏压和同一网格比较，避免从终点高低推断耐压。历史文件中的固定机器路径和主机信息无需转发。

本包为离线整理，不含新增的 ATLAS 运行结果。原始 M1x 来自 2026-12-24 实跑包，历史输出源于 GR_v05/02_results，600 V 日志和对应图文来自上述 GitHub 快照。
