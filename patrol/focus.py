"""Reduce checked routes before visual inference. Indices refer to the original plan."""


def shortlist(rows, baseline=0):
    d0, m0, t0, _ = rows[baseline]
    keep = [baseline]
    for i, (d, m, t, _) in enumerate(rows):
        if i == baseline or d > 1.12*d0 or m + 1e-6 < m0 or t > t0 + .65:
            continue
        if m <= m0 + 1e-6 and d >= d0 and t >= t0:
            continue
        keep.append(i)
    return keep
