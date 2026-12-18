# P3 · Reference report / 参考报告

[Brief · 任务](README.md) · [Saved measurements · 逐项结果](reference.json) · [Code · 代码](solution.py)

## Discover a circuit by patching

**In this constructed circuit, only the key at position two, K1, fully repaired the gap on its own. All 120 held-out pairs passed. Conflicting matches still produced a tie.**

| Condition | B minus X | Recovery |
|---|---:|---:|
| Receiver | 0 | 0 |
| V0 | 0 | 0 |
| K2 | 0 | 0 |
| K1 | 8/12 | 1 |
| Clean | 8/12 | 1 |

The restored key at index one contains A and therefore addresses B. The changed first value influences neither B nor X. K2 already agrees across the pair. With two conflicting matches, B and X each have score 9/21. Replacing the competing key in the five-token case would yield a gap of 8/13.


### What could invalidate the interpretation?

The uniqueness claim concerns eight candidate rows, a fixed query and one score. A second singleton that passes every trial refutes uniqueness. A gap restored with D still present shows why equal output scores cannot certify identical intermediate states.


### Transfer study

Choose a head on discovery sequences in a trained decoder. Hold out token identities and use a fresh forward pass for each site. Report a key-only repair, a value-only repair, a matched non-predecessor and a competing continuation at equal distance.


## 从替换实验发现回路

**在构造的双头回路中，只有第二个位置的键 K1 能单独完全修复。留出的 120 对序列全部通过，两个匹配互相冲突时仍会打平。**

零号位值虽有变化，却不写入 B 或 X。二号位键在供受体上本就相同。一号位键恢复为 A 后，B 获得 9/12，X 获得 1/12，恢复比例为一。冲突匹配时 B 和 X 各得 9/21。预测移走五词元样本中的竞争键会得到 8/13 的分差。

### 什么会推翻解释？

唯一性只针对八个候选行、固定查询和单项分差。若另有一个单点全部通过，唯一性便被推翻。首值仍为 D 却修复了分差，也说明分数相等不能保证中间状态相同。

### 迁移研究设计

在训练过的解码器中用探索序列选头，留出词元身份，每个位置重新前向。分别报告单换键、单换值、匹配的非前词对照以及等距竞争续写。

The measurements above come from the packaged calculation. The transfer study is a proposed experiment. 上述测量取自本目录的实际计算。迁移研究为待执行的实验设计。
