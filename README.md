# PCB 04 · A20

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
