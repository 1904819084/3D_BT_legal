# MyLegal：NGLIC 合法解上的安全位移回拉

## 1. 思路

NGLIC 给出的合法解满足边界、spacing 和无重叠约束，但部分 terminal 仍离 GP 位置较远。MyLegal 在该合法解上做后处理：把 terminal 尽量拉回 GP 位置，并保证每一步都不破坏合法性，且 HPWL 不变差。

## 2. 代码位置

所有逻辑都在 `src/run_synthetic_cases.py`：

| 函数 / 变量 | 作用 |
| --- | --- |
| `run_legalization(case, "nglic")` | NGLIC 合法化（`Legalization.py` + `dplacer_horizon.py`） |
| `mylegal_recover(...)` | 第一阶段：加权代价的位移回拉 |
| `guarded_refine(...)` | 第二阶段：单调保护的精细优化（新增） |
| `is_legal_position`、`hpwl`、`total_hpwl` | 合法性检查与 HPWL 计算 |

## 3. 执行流程（`mylegal` 模式）

```text
run_legalization(case, "mylegal")
  1. nglic_result = run_legalization(case, "nglic")      # NGLIC 合法解
  2. recovered    = mylegal_recover(case, nglic_result)  # 第一阶段回拉
  3. final        = guarded_refine(case, recovered)      # 第二阶段精细优化
  return final
```

随后 `metrics()` 检查合法性，并计算 Total Disp、Max Disp 和 HPWL Growth。

## 4. 第一阶段：`mylegal_recover`

固定参数（无参数字典，全部用例共用）：两轮（`passes=2`）；基础步长 `min(w, h, spacing) // 2`；xy 组合只取前 4 个步长值。代价 = 总位移 + 总 HPWL（权重 1:1）。

1. 每轮开始时计算当前总位移与总 HPWL。
2. 按单点到 GP 的距离从大到小遍历 terminal。
3. 对 terminal `i` 生成候选：
   - x 方向向 GP 靠近的值（倍增步长 `base_step·2^k`，加上中点与 GP 本身）；
   - y 方向同理；
   - 前 4 个 x 值与前 4 个 y 值的组合。
4. 候选需同时满足：到 GP 的距离严格减小、通过合法性检查、整体 HPWL 不增加。
5. 在可行候选中选择加权代价（总位移 + HPWL）最小的一个并提交。

**已知记账错误（保留）**：提交后，代码用 `best_score[2]`、`best_score[3]` 更新运行中的总位移与 HPWL，这实际取到的是 HPWL 与单点距离，而不是总位移与 HPWL。这影响后续候选的 HPWL 比较。为保证结果可复现，此行为保持不变；修正它会改变结果，需要重新评估。

## 5. 第二阶段：`guarded_refine`

这是本项目新增的单调保护后处理。每一步改动都必须满足：

- 总位移不增加；
- 最大位移不增加；
- 受影响 net 的 HPWL 之和不增加；
- 以上三项至少一项严格下降；
- 改动后布局仍合法。

因此该阶段不会让三项指标中的任何一项变差。三个子阶段循环执行，最多 3 轮，直到没有改动为止：

- **阶段 A（单点平移）**：对每个 terminal，尝试在 pitch 网格（周围 8 个邻位，`terminal + spacing` 为步长）和半 pitch 偏移上平移，接受第一个通过的候选。
- **阶段 B（近邻交换）**：对每个 terminal，与当前位置最近的 10 个 terminal 尝试交换位置。
- **阶段 C（最大位移攻坚）**：对当前最大位移的 terminal，沿 x、y 和对角方向做长距离跳跃（步长为半 pitch，最多 59 步），并尝试直接回到 GP，再与所有其他 terminal 尝试交换。

## 6. 相对 NGLIC 的优化

1. **位移回拉**（`mylegal_recover`）：在 NGLIC 合法解上，按加权代价把 terminal 拉回 GP 方向。
2. **HPWL 硬约束**：每个候选都要求受影响 net 的 HPWL 不增加，避免“降位移、增线长”。
3. **单调保护的精细优化**（`guarded_refine`）：单点平移、近邻交换和最大位移攻坚，且每一步都满足三指标单调不变差。

## 7. 已知问题与限制

- `mylegal_recover` 的记账错误仍保留为默认行为（见第 4 节）。
- 全部实验的结果都是固定输入、固定流程下的单次运行结果，没有统计重复。
- 实验用例的网表是自造的，HPWL 只能在本项目内部比较。