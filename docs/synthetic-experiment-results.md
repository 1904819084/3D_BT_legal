# Synthetic 实验结果

## 1. 实验设置

5 个 synthetic 用例，规格如下（由 `src/generate_synthetic_cases.py` 生成）：

| case | terminal 数 | net 数 | die | terminal 尺寸 | spacing |
| --- | ---: | ---: | --- | --- | ---: |
| case1 | 300 | 114 | 3600×2400 | 24×24 | 12 |
| case2 | 500 | 190 | 4200×3000 | 26×26 | 12 |
| case3 | 800 | 288 | 5200×3600 | 28×28 | 14 |
| case4 | 1200 | 427 | 6200×4400 | 30×30 | 15 |
| case5 | 1500 | 534 | 7200×5200 | 30×30 | 15 |

每个用例的 GP 坐标、netlist 均保存在 `benchmark/synthetic/caseN.json`。

三种方法：

- **Abacus**：`dplacer_horizon` 的 Abacus 合法化；
- **NGLIC**：`Legalization.py` 的 NGLIC 合法化；
- **MyLegal**：NGLIC 合法解之上的两阶段后处理，见 `docs/mylegal-method.md`。

指标：Total Disp（总位移）、Max Disp（最大位移）、HPWL Growth（per-net bounding-box HPWL 增量之和）。

## 2. 运行方法

```powershell
cd E:\毕设\terminal\3D_BT_legal\src
python run_synthetic_cases.py ..\benchmark\synthetic\case1.json ..\benchmark\synthetic\case2.json ..\benchmark\synthetic\case3.json ..\benchmark\synthetic\case4.json ..\benchmark\synthetic\case5.json --compare-abacus
```

加 `--csv` 可输出 CSV 格式。

## 3. 结果

| case | 方法 | Total Disp | Max Disp | HPWL Growth |
| --- | --- | ---: | ---: | ---: |
| case1 | Abacus | 7295 | 81 | 1162 |
| case1 | NGLIC | 4575 | 61 | 760 |
| case1 | MyLegal | **4523** | **59** | **605** |
| case2 | Abacus | 24594 | 181 | 7242 |
| case2 | NGLIC | 14359 | 78 | 6600 |
| case2 | MyLegal | **14179** | **63** | **5522** |
| case3 | Abacus | 45965 | 329 | 13679 |
| case3 | NGLIC | 25111 | 93 | 9346 |
| case3 | MyLegal | **24654** | **77** | **7939** |
| case4 | Abacus | 78434 | 282 | 18348 |
| case4 | NGLIC | 42057 | 111 | 13460 |
| case4 | MyLegal | **41307** | **101** | **10697** |
| case5 | Abacus | 717330 | 1217 | 190766 |
| case5 | NGLIC | 312119 | 602 | 202468 |
| case5 | MyLegal | **301021** | **557** | **94137** |

## 4. 相对改进

| case | MyLegal 相对 Abacus（总位移） | MyLegal 相对 NGLIC（总位移） | MyLegal 相对 NGLIC（最大位移） | MyLegal 相对 NGLIC（HPWL） |
| --- | ---: | ---: | ---: | ---: |
| case1 | 38.0% | 1.2% | 3.3% | 20.4% |
| case2 | 42.4% | 1.3% | 19.2% | 16.3% |
| case3 | 46.4% | 1.8% | 17.2% | 15.1% |
| case4 | 47.3% | 1.8% | 9.0% | 20.5% |
| case5 | 58.0% | 3.5% | 7.5% | 53.5% |

## 5. 结论与限制

- 在全部 5 个用例上，MyLegal 相比 NGLIC 同时降低了总位移、最大位移和 HPWL Growth，三项指标均未变差。
- 相对 Abacus，NGLIC 与 MyLegal 的总位移降低约 37%～58%。
- 所有结果是固定输入与固定流程下的单次运行结果，未做统计重复。
- case2、case4 的 GP 坐标是按规格重建的，不是原始数据，因此这两个用例的绝对数值只能与本仓库内部结果比较。
- HPWL 基于自造 netlist 计算，只能在本项目内部比较，不代表真实设计的线长。
- `mylegal_recover` 的记账错误仍保留为默认行为，见 `docs/mylegal-method.md` 第 4 节。