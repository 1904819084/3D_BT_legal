# 3D BT Legalization

本仓库实现并对比 3-D interdie connection 的合法化方法：**Abacus**、**NGLIC** 以及在 NGLIC 合法解上的后处理方法 **MyLegal**。实验使用自造的 synthetic legalization 用例（5 个，`case1`～`case5`）。

## 目录结构

```text
src/                 核心代码与实验脚本
docs/                方法说明与实验结果
benchmark/synthetic/ 5 个 synthetic 实验用例 case1.json ~ case5.json
```

## 实验用例

| case | terminal 数 | net 数 | die | terminal 尺寸 | spacing |
| --- | ---: | ---: | --- | --- | ---: |
| case1 | 300 | 114 | 3600×2400 | 24×24 | 12 |
| case2 | 500 | 190 | 4200×3000 | 26×26 | 12 |
| case3 | 800 | 288 | 5200×3600 | 28×28 | 14 |
| case4 | 1200 | 427 | 6200×4400 | 30×30 | 15 |
| case5 | 1500 | 534 | 7200×5200 | 30×30 | 15 |

用例由 `src/generate_synthetic_cases.py` 生成。HPWL 按 per-net bounding-box 求和，netlist 为自造数据。

## 运行实验

Windows PowerShell：

```powershell
cd E:\毕设\terminal\3D_BT_legal\src
python run_synthetic_cases.py ..\benchmark\synthetic\case1.json ..\benchmark\synthetic\case2.json ..\benchmark\synthetic\case3.json ..\benchmark\synthetic\case4.json ..\benchmark\synthetic\case5.json --compare-abacus
```

加 `--csv` 输出 CSV。重新生成用例：`python generate_synthetic_cases.py`（在 `src/` 目录下）。

依赖：`numpy`、`torch`（`dplacer_horizon.py` 使用）。

## 结果

| case | 方法 | Total Disp | Max Disp | HPWL Growth |
| --- | --- | ---: | ---: | ---: |
| case1 | Abacus | 7295 | 81 | 1162 |
| case1 | NGLIC | 4575 | 61 | 760 |
| case1 | MyLegal | 4523 | 59 | 605 |
| case2 | Abacus | 24594 | 181 | 7242 |
| case2 | NGLIC | 14359 | 78 | 6600 |
| case2 | MyLegal | 14179 | 63 | 5522 |
| case3 | Abacus | 45965 | 329 | 13679 |
| case3 | NGLIC | 25111 | 93 | 9346 |
| case3 | MyLegal | 24654 | 77 | 7939 |
| case4 | Abacus | 78434 | 282 | 18348 |
| case4 | NGLIC | 42057 | 111 | 13460 |
| case4 | MyLegal | 41307 | 101 | 10697 |
| case5 | Abacus | 717330 | 1217 | 190766 |
| case5 | NGLIC | 312119 | 602 | 202468 |
| case5 | MyLegal | 301021 | 557 | 94137 |

MyLegal 相对 NGLIC 在全部 5 个用例上同时降低了总位移、最大位移和 HPWL Growth。

## 方法说明

MyLegal 的详细流程、参数与限制见 `docs/mylegal-method.md`；实验数据与结论见 `docs/synthetic-experiment-results.md`。

## 已知限制

- `mylegal_recover` 中的记账错误仍保留为默认行为，以保证已有结果可复现（见 `docs/mylegal-method.md` 第 4 节）。
- 结果为单次运行，未做统计重复。
- case2、case4 的 GP 坐标为按规格重建的数据，结果只能在本项目内部比较。