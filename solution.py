"""An exactly inspectable two-head induction circuit over six symbols."""
from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent

from itertools import permutations, combinations
HEADER = "split,A,B,X,D"


def generate():
    # The test split holds out the query identity 4 or 5.
    return np.array([[int(a >= 4), a,b,x,d] for a,b,x,d in permutations(range(6),4)])


def cache(seq):
    # A previous-token head writes one-hot rows to the key stream.
    values = np.eye(6)[seq]
    keys = np.vstack([np.zeros(6), values[:-1]])
    return dict(K=keys, V=values, Q=values[-1])


def attend(c):
    """An equality match must receive nine times the weight of a mismatch."""
    # TASK 1. Compute scaled scores, normalize over positions, read a six-vector.
    scores = np.log(9.) * (c["K"] @ c["Q"])
    weights = np.exp(scores - scores.max())
    return (weights / weights.sum()) @ c["V"]


def patch(receiver, donor, sites):
    """Replace selected receiver rows from donor. Leave both caches untouched."""
    # TASK 2. Copy every buffer. K1 is the key used to read the second token.
    out = {k:v.copy() for k,v in receiver.items()}
    for site in sites:
        name, i = site[0], int(site[1:])
        out[name][i] = donor[name][i]
    return out


def trial(row, sites):
    _, a,b,x,d = map(int,row)
    donor = cache([a,b,x,a])
    receiver = cache([d,b,x,a])
    def gap(c):
        y = attend(c)
        return y[b] - y[x]
    g0, g1 = gap(receiver), gap(donor)
    if abs(g1-g0) < 1.e-10:
        raise ValueError("unidentified recovery")
    return (gap(patch(receiver, donor, sites)) - g0)/(g1-g0)


def discover(train):
    """Find every smallest full repair across the training split."""
    # TASK 3. Stop at the first cardinality at which all pairs are repaired.
    pool = [f"{s}{i}" for s in "KV" for i in range(4)]
    for size in range(len(pool)+1):
        hits = [list(S) for S in combinations(pool, size)
                if all(abs(trial(row,S)-1) < 1.e-8 for row in train)]
        if hits:
            return hits
    return []


def ambiguous_case():
    # Two positions now have the same previous token, with incompatible continuations.
    h = cache([0,1,0,2,0])
    y = attend(h)
    return dict(first=float(y[1]), second=float(y[2]), gap=float(y[1]-y[2]))


def run(rows):
    train, test = rows[rows[:,0] == 0], rows[rows[:,0] == 1]
    repairs = discover(train)
    return dict(ambiguous=ambiguous_case(), train_pairs=len(train), held_out_pairs=len(test), minimal=repairs,
                held_out={",".join(sites) or "none":float(np.mean([trial(x,sites) for x in test]))
                          for sites in [[], ["K2"], ["V0"], *repairs]})

def load():
    return np.loadtxt(ROOT / "data.csv", delimiter=",", skiprows=1)


if __name__ == "__main__":
    print(json.dumps(run(load()), ensure_ascii=False, indent=2, allow_nan=False))
