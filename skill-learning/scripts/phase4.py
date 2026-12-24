"""Compute four-phase luma spread from aligned frame means, in gray levels."""
import argparse
import json
import numpy as np


def measure(x, start=0, stride=1):
    if x.ndim == 1:
        x = x[:, None]
    if x.ndim != 2 or x.shape[1] == 0 or len(x) < 12:
        raise ValueError("Expected at least 12 samples of shape (N,) or (N,C)")
    if not np.isfinite(x).all() or np.min(x) < 0 or np.max(x) > 255:
        raise ValueError("Expected finite luma values in [0,255]")
    x = x.astype(float)
    y = x[2:-2] - (x[:-4] + 2*x[1:-3] + 2*x[2:-2] + 2*x[3:-1] + x[4:])/8
    cycles = y[:len(y)//4*4].reshape(-1, 4, x.shape[1])
    med = np.median(cycles, axis=0)
    result = dict(frames=len(x), phase0_frame=start + 2*stride,
                  medians=med.tolist(), spread=np.ptp(med, axis=0).tolist(),
                  sustained=None, window_start=None)
    if len(y) >= 64:
        scores = []
        for i in range(0, len(y)-63, 8):
            p = np.median(y[i:i+64].reshape(2, 8, 4, -1), axis=1)
            delta = p[:, :, None, :] - p[:, None, :, :]
            scores.append(delta.min(axis=0).max(axis=(0, 1)))
        result.update(sustained=np.max(scores, axis=0).tolist(),
                      window_start=(start + (2 + 8*np.argmax(scores, axis=0))*stride).tolist())
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+")
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--stop", type=int)
    p.add_argument("--stride", type=int, default=1)
    a = p.parse_args()
    if a.start < 0 or a.stride < 1 or (a.stop is not None and a.stop <= a.start):
        p.error("Invalid frame range or stride")
    reports = []
    for path in a.paths:
        x = np.load(path, allow_pickle=False)
        if not isinstance(x, np.ndarray) or x.dtype.kind not in "iuf" or x.ndim not in (1, 2):
            p.error(f"{path}: expected a real numeric NPY vector or matrix")
        if a.stop is not None and a.stop > len(x):
            p.error(f"{path}: requested range exceeds frame count")
        r = measure(x[a.start:a.stop:a.stride], a.start, a.stride)
        if reports and (reports[0]["frames"] != r["frames"] or
                        len(reports[0]["spread"]) != len(r["spread"])):
            p.error("Inputs differ in frame or camera count")
        reports.append(dict(path=path, **r))
    print(json.dumps(reports, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
