import typing
import numpy as np


def waveSimilarity(curve: np.ndarray, target: np.ndarray) -> typing.Tuple[float, int]:
    """
    Sweep `target` across `curve` and return the best normalized correlation and shift.

    Correlation is in [-1.0, 1.0]:
    1.0 = perfect match, 0.0 = no linear match, -1.0 = perfect inversion.
    """
    curve = np.asarray(curve, dtype=float)
    target = np.asarray(target, dtype=float)

    if curve.ndim != 1 or target.ndim != 1:
        raise ValueError("waveSimilarity expects 1D arrays")
    if len(curve) == 0 or len(target) == 0:
        raise ValueError("curve and target must be non-empty")

    lags = sp.signal.correlation_lags(len(curve), len(target), mode='full')
    required_overlap = min(len(curve), len(target))
    correlations = []

    for lag in lags:
        # lag > 0 means target is shifted right relative to curve
        start_curve = max(0, lag)
        start_target = max(0, -lag)
        overlap_len = min(len(curve) - start_curve, len(target) - start_target)

        # Ignore partial-overlap edge positions to avoid boundary artifacts.
        if overlap_len < required_overlap:
            correlations.append(np.nan)
            continue

        c_seg = curve[start_curve:start_curve + overlap_len]
        t_seg = target[start_target:start_target + overlap_len]

        c_centered = c_seg - np.mean(c_seg)
        t_centered = t_seg - np.mean(t_seg)
        denom = np.linalg.norm(c_centered) * np.linalg.norm(t_centered)

        if denom == 0.0:
            corr = 0.0
        else:
            corr = float(np.dot(c_centered, t_centered) / denom)

        correlations.append(corr)

    correlations = np.asarray(correlations, dtype=float)
    if np.all(np.isnan(correlations)):
        raise ValueError("No valid overlap positions for correlation")

    best_idx = int(np.nanargmax(np.abs(correlations)))
    best_correlation = float(np.clip(correlations[best_idx], -1.0, 1.0))
    best_shift = int(lags[best_idx])

    return best_correlation, best_shift