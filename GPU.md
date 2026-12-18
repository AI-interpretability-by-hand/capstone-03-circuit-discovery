# P3 · 按位修补归纳回路 / Site-wise induction repair

## 实验说明 / Experiment

批量单位是供体与受体配对。主机枚举候选集合，设备用布尔掩码在同一批次中并行替换键和值，执行注意力、写入和恢复率计算。最小集合应为 K1。在留出集上 K1 的平均恢复率为 1，K2 与 V0 均为 0。

A batch counts donor–receiver pairs. The host enumerates candidate sets. Device-side masks patch keys and values across those sets in parallel, followed by attention, writes and recovery. The minimum set should be K1. Held-out mean recovery is 1 for K1 and 0 for K2 and V0.

## 环境 / Environment

在项目目录中打开独立的 Python 3.12 环境。下面给出 Linux 或 Windows 上兼容 CUDA 12.8 的 NVIDIA 驱动对应的安装示例。已有可用的 CUDA 版 PyTorch 时，只需安装项目依赖。其他驱动或平台请查 [PyTorch 安装选择器](https://pytorch.org/get-started/locally/) 与 [官方版本表](https://pytorch.org/get-started/previous-versions/)。

Use an isolated Python 3.12 environment in this project directory. This example targets Linux or Windows with an NVIDIA driver compatible with CUDA 12.8. Skip the second line if your PyTorch build already supports your GPU. For another platform or driver see the [PyTorch selector](https://pytorch.org/get-started/locally/) and [version matrix](https://pytorch.org/get-started/previous-versions/).

```sh
python -m pip install -r requirements.txt
python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cu128
python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

纯 CPU 环境可将第二行替换为以下命令。For a CPU environment, substitute the following second line.

```sh
python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
```

## 运行与复核 / Run and check

先用自动选择模式。检查输出中 runtime.device 与 runtime.check.passed。只要 PyTorch 能看到 CUDA，auto 就选第一块可见卡。明确选择 CUDA 时，设备不可用会直接报错。cpu 强制使用 CPU。另一块可见卡可写成 cuda:1。

Start with automatic selection. Inspect runtime.device and runtime.check.passed. Auto uses the first visible GPU if PyTorch detects CUDA. Explicit CUDA requests fail when unavailable. Use cpu to force the host or cuda:1 to select a second visible card.

```sh
python gpu.py --device auto --batch-size 256 --check
python gpu.py --device cpu --batch-size 31 --check
```

在 CUDA 机器上另做两次检查。On a CUDA machine, run both explicit checks.

```sh
python gpu.py --device cuda --batch-size 256 --check
python gpu.py --device cuda:0 --batch-size 31 --check
```

所有浮点张量均为双精度。--check 在设备运行完成后，用同一批输入重新执行 solution.run 的 NumPy 实现，逐项核对所有字段。整数与类别要求完全相等，浮点使用 math.isclose，rtol=1e-08、atol=1e-10。字段缺失或误差超限时进程返回失败并报告字段路径。时间含数据上卡与结果取回，排除读取输入和额外的参考运行。peak_allocated_bytes 是 PyTorch 分配的峰值显存。小型教学数据中设备调用开销可能大于实际运算时间。

Floating-point tensors use double precision. After the tensor run, --check independently executes the NumPy implementation in solution.run on identical inputs. It checks every field. Integers and categories must match exactly. Floating comparisons use math.isclose with rtol=1e-08 and atol=1e-10. A missing field or mismatch returns a nonzero exit code and an offending path. Timing includes transfers and result retrieval, excluding input reads and the additional reference run. peak_allocated_bytes measures peak GPU memory allocated by PyTorch. Dispatch overhead may dominate these small examples.

本版验证使用 PyTorch 2.10.0 CPU。批量 256 时，最大浮点绝对差为 0。另用 31 与 10000 复核了尾批和单批路径。尚无 CUDA 硬件实测结果。

This edition was checked with PyTorch 2.10.0 on CPU. The maximum absolute numerical difference at batch size 256 was 0. Sizes 31 and 10000 also passed. CUDA hardware execution remains unverified.
