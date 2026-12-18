# P3 · Discover a circuit by patching

**Given A B X A, which single patch restores the advantage of B?**

[中文任务](#zh) · [Worked tutorial](WALKTHROUGH.md) · [Reference report](REPORT.md)

## Set up

Use Python 3.10–3.13 with NumPy. The included files run on a CPU, without API keys, model downloads or external data. Run commands in this folder. On Windows, use `py` in place of `python` if needed.

```sh
python -m pip install -r requirements.txt
python test_student.py
```

The first run should fail at each unfinished task. Edit the three marked blocks in [starter.py](starter.py). Preserve the function signatures. Rerun the tests after each block. Record your prediction before looking at [solution.py](solution.py).

### Optional PyTorch run

With a matching [PyTorch installation](https://pytorch.org/get-started/locally/), run `python gpu.py --device auto --check` for the companion implementation and the NumPy comparison. Use `--device cuda` to require CUDA, or `--device cpu` to run PyTorch on the CPU. Record the actual device when reporting timings. The core starter and tests need only NumPy.

## Data and measurement

Enumerate the 360 ordered choices of four distinct symbols A, B, X and D from an alphabet of six. A clean sequence is A B X A, its receiver D B X A. Discover repairs on the 240 rows with query ID below four and reserve the other 120. The first head copies the previous token into a key. The second reads one-hot values according to key matches.


Use a score of log(9) for equality and 0 otherwise. Normalize over positions. The gap is the B score minus the X score. Recovery is (patched − receiver) / (clean − receiver). Raise an error on a zero denominator. In a clean trial the four unnormalized weights are 1, 9, 1, 1.


## Assignment

1. Implement stable attention and predict the clean and corrupted gaps.
2. Replace rows in freshly copied key and value buffers. Compare a changed value with an unchanged sham key.
3. Enumerate subsets of all eight rows in increasing cardinality. Return all smallest repairs that recover every training gap. Evaluate the selected set once on the reserved queries.


**Independent study.** Reverse donor and receiver to probe necessity. Then use A B A X A and replace only the competing key at index 3 with a nonmatching key. Predict both score gaps, check all held-out identities, and give one alternative circuit that can resolve the tie using recency.


Submit minimal repair sets, a held-out identity test and a sequence that forces a tie. Include your completed code, hypotheses, row counts, a labeled figure, and a one-page report. Explain one result that would make you revise your interpretation.

## Check your work

```sh
python test_student.py
python starter.py
python -m unittest -v
python solution.py
```

The first two commands run your code. The last two run the reference tests and solution. The [saved run](reference.json) is an audit trail. Compare the scientific quantities with tolerances. Minor numerical differences are possible across platforms. The checks include independent inputs and invariants. Passing them covers implementation only.

## Rubric · 100 points

| Points | Evidence |
|---:|---|
| 10 | A prediction with the expected sign or failure case, recorded before the run |
| 30 | Ten points per tested function, `attend`, `patch`, `discover` |
| 15 | Exact data split or pairing, input provenance, recorded environment and repeatable command |
| 15 | Complete result table, annotated visual and a calculation checked by hand |
| 20 | Independent study with a controlled change, predicted outcome and executed check |
| 10 | A defensible limit on the claim and a concrete disconfirming observation |

<a id="zh"></a>

## 从替换实验发现回路

**看到 A B X A，哪一次局部替换足以让 B 恢复优势？**

在本目录运行页首命令。使用 Python 3.10 至 3.13 和 NumPy，普通 CPU 即可，无需额外权重和数据。Windows 如需使用 Python 启动器，可将命令里的 `python` 换成 `py`。第一次运行 `python test_student.py`，未完成的任务会报错。在 [starter.py](starter.py) 中按标记完成三处函数，保留函数签名。先写下预测，逐步运行测试，最后再对照参考实现。

### 可选的 PyTorch 对照

安装与平台匹配的 [PyTorch](https://pytorch.org/get-started/locally/) 后，运行 `python gpu.py --device auto --check`，并对照 NumPy 结果。指定 `--device cuda` 强制使用 CUDA，或 `--device cpu` 在 CPU 上运行。记录耗时时注明实际设备。核心练习和测试只需要 NumPy。

### 数据与测量

在六个符号中依次取四个不同符号 A、B、X、D，共 360 种。供体为 A B X A，受体为 D B X A。查询编号小于四的 240 行用于发现，另留 120 行。第一个头把前词复制到键，第二个头依据键匹配读取独热值。

相等时得 log(9)，否则为零，沿位置归一化。分差为 B 分数减 X 分数。恢复率为（替换后减受体）除以（供体减受体）。分母为零时应报错。干净样本的四个未归一化权重为 1、9、1、1。

### 实验任务

1. 实现稳定的注意力，预测供体和受体分差。
2. 使用全新缓存副本替换键或值。比较发生变化的值与没有变化的空操作键。
3. 从八行候选中按集合大小递增枚举，返回所有使训练分差完全恢复的最小集合。冻结集合后在留出查询上评估一次。

**独立研究。** 反转供体和受体检验必要性。再用 A B A X A，只把三号位置的竞争键替换为不匹配键。预估两次分差，在所有留出身份上检验，设计一条靠近因偏好打破平局的替代回路。

提交最小修复集合、留出身份测试及一条必然打平的序列。附上完整代码、预先写下的假说、数据行数、带标注的图和一页报告。说明什么结果会让你改变解释。

运行上方核对区的四条命令。前两条检查并运行你的代码，后两条检查并运行参考实现。与 [参考输出](reference.json) 比较时允许浮点误差。测试通过只占实现部分的分数。[逐步讲解](WALKTHROUGH.md) 按视频顺序定位到文件与代码行。[参考报告](REPORT.md) 给出基线结果和进一步检验。

### 评分标准 · 100 分

| 分数 | 依据 |
|---:|---|
| 10 | 运行前写明预期方向或失败情形 |
| 30 | 三个函数各 10 分，要求实现正确并通过测试 |
| 15 | 划分或配对正确，注明数据来源、运行环境和复现命令 |
| 15 | 完整表格、有标注的图、至少一项手算核对 |
| 20 | 独立研究包含受控改变、可检验预测和实测结果 |
| 10 | 说明结论适用范围，并给出具体的反驳条件 |

## Reproduction record · 复现记录

[Background paper · 对读文献](https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html) · Olsson et al. · In-context Learning and Induction Heads

[Related chapters · 对读章节](https://ai-interpretability-by-hand.chris02.chatgpt.site/#02) · 02 · 17 · 18 · M1

The original teaching dataset in [data.csv](data.csv) comes from `generate()` in this folder. The first test regenerates it in memory and compares every row. Run used Python 3.12 and NumPy 2.3.5. 教学数据由本目录的 `generate()` 产生。第一项测试会在内存中重新生成并逐行核对。参考运行使用 Python 3.12 和 NumPy 2.3.5。

SHA-256 · `5a136d047b4db91fc7760916902610f371928205a137b39a062a39fa377419ed`
