# PCB 04 · A20

## Human vs. Knit  ·  人工与 Knit 布局对比

**飞线总长少了 46%，为什么过半反而更长？**  
115 对里，57 对更近、58 对更远。20 路缓冲输入合计少了 1,757.12 mm，20 路输出却多了 187.82 mm。网口时钟从 8.75 mm 增到 55.66 mm。

**A 46% drop in total distance, yet most gaps grew.**  
Of 115 eligible pairs, 57 got closer and 58 farther. The 20 buffer inputs saved 1,757.12 mm, while 20 outputs added 187.82 mm. The clock gap grew from 8.75 to 55.66 mm.

[**Download interactive comparison · 下载离线对照页**](https://github.com/knitpcb/pcb-case-04/raw/refs/heads/main/layout-comparison.html)　|　[**Pad pairs · 逐对数据**](./pairs.csv)　|　[**Groups · 分组结果**](./groups.csv)

Open the downloaded HTML locally. It includes both sides, matched 3D illustrations and all 115 eligible pairs. Click a row to locate both pads.  
下载 HTML 后本地打开。点击数据行，可同步查看两版的焊盘位置。模型按工程坐标重建，器件外形为示意。

| A20 · ESP32-S3 | Engineer 人工 | Knit |
|---|---:|---:|
| Top / back · 正面 / 背面位号 | 201 / 4 | 205 / 0 |
| Closer pairs · 较近的对数 | 58 | 57 |
| Selected gaps · 直线距离合计 | 3,067.38 mm | 1,656.66 mm |
| Placement time · 布局用时 | Unrecorded 未记录 | 104.7 s |

- **Scope** — 205 designators, 7 fixed. The fixed set comes from the supplied run configuration. One proposal, seed 1, effort 0.8. The kit provides an original Altium project and a proposed placement, without a second routed PcbDoc.
- **Measure** — 115 of 115 named nets with exactly two pads on two different components. Both components must be on top in both layouts. Rotate the pad offsets around each component origin and translate to the new position. Add the direct XY distances between pad centers. Change relative to manual is **-45.99%**. This does not measure copper length or electrical quality.
- **范围**　共 205 个位号，固定 7 个。固定件沿用该案例的输入配置。 单次运行，种子 1，effort 0.8。原板有 AD 工程，Knit 侧提供候选位置数据。没有第二份已布线的 PcbDoc，也没有人工实测用时。
- **复算**　115 条有名网络各连接两个不同器件上的两个焊盘。只保留两版均在顶面的 115 对。以封装原点为基准，按转角和位移还原焊盘中心，逐对量取平面直线距离后求和。Knit 相对人工变化 **-45.99%**。不据此推断实际走线长度或电气性能。

<details>
<summary>Recalculate from the same AD kit · 用同一份工程包复算</summary>

Download [compare_layout.py](./compare_layout.py) and the original ZIP below into the same directory. Python 3.9+ with the standard library is sufficient.  
将脚本和下方原始 ZIP 放在同一目录运行。在 recalculated 文件夹可查看各网的两端坐标、分组、换面位号及排除项。

~~~sh
python compare_layout.py
~~~

In pairs.csv, h and k denote original and proposed XY coordinates in millimeters. Delta is Knit minus manual. Positive values indicate longer gaps. The supplementary all-net-spans.csv instead adds X and Y spans of component origins on each named, multi-component net.  
pairs.csv 中 h 与 k 对应两版的焊盘坐标，单位为毫米。差值等于 Knit 减人工。另附的 all-net-spans.csv 统计全部跨器件有名网络的器件原点横纵跨度之和，独立于片中指标。

</details>

## Original engineering kit · 原始参考工程

[**Download the engineering kit · 下载参考工程**](https://github.com/knitpcb/pcb-case-04/raw/refs/heads/main/PCB-04-A20-AD.zip)

Original Altium project and a placement proposal. Extract the ZIP and open **compare.html** locally. Select a designator, switch sides or click a measurement row. No network connection is required.

完整解压后，打开 **compare.html**，可离线检索位号、切换板面、点选测量数据。用 Altium Designer 打开项目时请保留目录结构。

## Five relays line up with each other. Do they line up with the terminals?  
**继电器排得齐，和端子对齐了吗？**

**LOAD11** connects K511 pin 5 to J603 pin 1. In the routed original, their pad centers differ by **+0.481 mm along X**. With J603 fixed, the proposal puts the offset at **+9.6753 mm**. Read LOAD11 through LOAD15 together. The two sets of output pads have the same 10.16 mm pitch.

1. In the original PCB, highlight `LOAD11`. Measure **X distance** between the pad centers. Ignore the diagonal measurement.
2. In `audit/measurements.csv`, compare J603 pads 1, 3, 5, 7 and 9 against pad 5 on K511–K515. The relay orientations and sides stay the same. The proposed pad X equals the original pad X plus the footprint’s X displacement.
3. As a what-if, subtract 9.6753 mm from those five relay X values in a copy. Verify board-edge clearance, neighbors and the control-side connections before applying anything. The kit preserves the unmodified proposal. A change in X alignment alone cannot predict routed length.

**第 11 路**连接 K511 的 5 脚和 J603 的 1 脚。原板两焊盘横向相差 **+0.481 mm**，候选布局中相差 **+9.6753 mm**。继续查到第 15 路，两组输出焊盘的节距都是 10.16 mm。

1. 在原板高亮 `LOAD11`，用两焊盘中心的 X 坐标相减。不要把斜距读成横向偏差。
2. 在 `audit/measurements.csv` 对照 J603 的 1、3、5、7、9 脚和 K511 至 K515 的 5 脚。继电器转角和面都没变，因此可以把封装 X 位移直接加到原焊盘 X 坐标上。
3. 可以在副本中把这五个继电器向左试移 9.6753 mm。真正改板前，仍要查板边、相邻器件和控制端连接。工程包保留原候选坐标，试移为教学演示，线长变化要布完再量。

## Contents · 文件说明

- `01-altium/` contains the original PrjPcb, PcbDoc and supplied schematics.
- `02-placement/` contains the recorded candidate positions, layout preview and check report. The run used cluster placement, seed 1 and effort 0.8. Only placement was exported. There is **no routed candidate PcbDoc**. No missing parts or violations in the provided report is a placement result only.
- `audit/` contains original and candidate coordinates, source references, fixed parts, original pads and the calculations. Distances use one coordinate system at a time. Side codes are T for top and B for bottom.

`01-altium` 为原始 AD 工程。`02-placement` 提供本次候选布局的坐标、预览和核查报告，种子为 1，effort 为 0.8。流程没有输出候选 PcbDoc。报告中的零违规、零漏放仅限该次布局检查。`audit` 含两份位置表、源位号、固定件、原板焊盘和复算结果。

Open A20 in a compatible Altium release. Older versions can warn about newer features. Work on a copy.

较早的 AD 版本可能提示文件含有新版特性，请在副本上查看。

## Verify · 复核

Run `python verify.py` with Python 3.8+ next to the downloaded ZIP and its SHA256SUMS.txt, or run the copy inside the extracted kit. No additional packages are required. It checks file hashes, project document references and the supplied data exports. The viewer plots footprint origins from above. It omits tracks, pads and component bodies.

用 Python 3.8 以上版本运行 `python verify.py`，即可校验文件摘要、项目文档引用和导出表计算。对照页始终以顶面俯视显示原点。焊盘、实体、布线、装配和设计规则请在工程里另行复核。

Source materials retain their original notices and terms. Machine-local paths and unavailable project links have been cleaned where applicable. External libraries, templates and output jobs may be absent. Review a working copy before making changes or manufacturing.

原始资料保留原有权利声明和使用条款。公开副本整理了本机路径和无效工程引用，可能不含外部库、模板或输出任务。请在副本上操作，投产前由工程师复核。

[Knit](https://knitpcb.com)
