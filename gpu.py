"""Batched PyTorch companion. Try python gpu.py --device auto --check."""
import argparse
import json
import math
import time

import numpy as np
import torch

import solution as ref

DTYPE = torch.float64


def device_for(name):
    if name == "auto":
        name = "cuda" if torch.cuda.is_available() else "cpu"
    if name == "cpu":
        return torch.device("cpu")
    if name == "cuda":
        name = "cuda:0"
    if not (name.startswith("cuda:") and name[5:].isdigit()):
        raise ValueError("choose auto, cpu, cuda, or cuda:N")
    if not torch.cuda.is_available():
        raise ValueError("CUDA requested but unavailable. Check the driver and PyTorch wheel or select --device cpu.")
    i = int(name[5:])
    if i >= torch.cuda.device_count():
        raise ValueError(f"CUDA device {i} is outside the visible device list")
    return torch.device("cuda", i)


def check_result(result, expected, path="result"):
    """Recurse over the entire NumPy output. Reject missing fields and nonfinite values."""
    if isinstance(expected, dict):
        if not isinstance(result, dict) or result.keys() != expected.keys():
            raise AssertionError(f"field mismatch at {path}")
        return max((check_result(result[k], v, f"{path}.{k}") for k, v in expected.items()), default=0.)
    if isinstance(expected, (list, tuple)):
        if not isinstance(result, (list, tuple)) or len(result) != len(expected):
            raise AssertionError(f"length mismatch at {path}")
        return max((check_result(a, b, f"{path}[{i}]")
                    for i, (a, b) in enumerate(zip(result, expected))), default=0.)
    if isinstance(expected, (float, np.floating)):
        if not math.isfinite(result) or not math.isclose(result, expected, rel_tol=RTOL, abs_tol=ATOL):
            raise AssertionError(f"{path}: torch={result} numpy={expected}")
        return abs(result-expected)
    if result != expected:
        raise AssertionError(f"{path}: torch={result} numpy={expected}")
    return 0.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="auto", help="auto, cpu, cuda or cuda:N")
    parser.add_argument("--batch-size", type=int, default=256, help=BATCH_HELP)
    parser.add_argument("--check", action="store_true", help="also run the independent NumPy experiment")
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size must be positive")
    try:
        device = device_for(args.device)
    except ValueError as exc:
        parser.error(str(exc))
    torch.set_num_threads(1)
    rows = ref.load()
    cuda = device.type == "cuda"
    if cuda:
        torch.cuda.reset_peak_memory_stats(device)
        torch.cuda.synchronize(device)
    start = time.perf_counter()
    with torch.no_grad():
        result = run(rows, device, args.batch_size)
    if cuda:
        torch.cuda.synchronize(device)
    report = dict(device=str(device), gpu=torch.cuda.get_device_name(device) if cuda else None,
                  torch_version=str(torch.__version__), cuda_build=torch.version.cuda,
                  batch_size=args.batch_size, batch_unit=BATCH_HELP, dtype=str(DTYPE),
                  rows=len(rows), elapsed_seconds=time.perf_counter()-start,
                  peak_allocated_bytes=torch.cuda.max_memory_allocated(device) if cuda else None)
    if args.check:
        error = check_result(result, ref.run(rows.copy()))
        report["check"] = dict(reference="solution.run", passed=True,
                               max_abs_error=error, rtol=RTOL, atol=ATOL)
    print(json.dumps(dict(runtime=report, result=result), ensure_ascii=False, allow_nan=False, indent=2))



from itertools import combinations

RTOL, ATOL = 1e-8, 1e-10
BATCH_HELP = "sequence pairs per patching chunk"
SITES = tuple(f"{side}{i}" for side in "KV" for i in range(4))


def cache(sequence, identity):
    values = identity[sequence]
    keys = torch.cat((torch.zeros_like(values[:, :1]), values[:, :-1]), dim=1)
    return keys, values, values[:, -1]


def attend(keys, values, queries):
    # All candidate masks share the same receiver queries.
    logits = math.log(9.)*(keys*queries[..., None, :]).sum(-1)
    return (logits.softmax(dim=-1)[..., None]*values).sum(-2)


def recover(rows, choices, batch, identity):
    mask = torch.tensor([[site in subset for site in SITES] for subset in choices],
                        dtype=torch.bool, device=rows.device)
    chunks = []
    for part in rows.split(batch):
        _, a, b, x, d = part.T
        donor = cache(torch.stack((a, b, x, a), 1), identity)
        receiver = cache(torch.stack((d, b, x, a), 1), identity)
        readout = identity[b]-identity[x]
        base = (attend(*receiver)*readout).sum(-1)
        target = (attend(*donor)*readout).sum(-1)
        keys = torch.where(mask[:, None, :4, None], donor[0], receiver[0])
        vals = torch.where(mask[:, None, 4:, None], donor[1], receiver[1])
        edited = (attend(keys, vals, receiver[2])*readout).sum(-1)
        denom = target-base
        valid = denom.abs() >= 1.e-10
        chunks.append((edited-base)/torch.where(valid, denom, torch.nan))
    fractions = torch.cat(chunks, 1)
    if not torch.isfinite(fractions).all().item():
        raise ValueError("unidentified recovery")
    return fractions


def run(rows, device, batch):
    x = torch.as_tensor(rows, device=device, dtype=torch.long)
    train, test = x[x[:, 0] == 0], x[x[:, 0] == 1]
    identity = torch.eye(6, dtype=DTYPE, device=device)
    repairs = []
    for size in range(len(SITES)+1):
        choices = list(combinations(SITES, size))
        r = recover(train, choices, batch, identity)
        good = ((r-1.).abs() < 1.e-8).all(1).tolist()
        repairs = [list(s) for s, keep in zip(choices, good) if keep]
        if repairs:
            break
    checks = [[], ["K2"], ["V0"], *repairs]
    means = recover(test, checks, batch, identity).mean(1).tolist()
    sequence = x.new_tensor([[0, 1, 0, 2, 0]])
    y = attend(*cache(sequence, identity))[0]
    return dict(ambiguous=dict(first=y[1].item(), second=y[2].item(),
                               gap=(y[1]-y[2]).item()),
                train_pairs=len(train), held_out_pairs=len(test), minimal=repairs,
                held_out={",".join(s) or "none": v for s, v in zip(checks, means)})


if __name__ == "__main__":
    main()
