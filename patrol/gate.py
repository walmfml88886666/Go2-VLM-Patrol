"""Model input is a preference over checked indices, never a path or a command."""
from math import isfinite


def choose(rows, baseline, reply, seq, elapsed, limit=2.5):
    """Rows: length, swept margin, cumulative turn, relative heading."""
    if not isinstance(reply, dict) or type(reply.get('seq')) is not int or reply['seq'] != seq:
        return baseline, 'invalid'
    if not 0 <= elapsed <= limit:
        return baseline, 'timeout'
    scores = reply.get('scores')
    keys = 'ABCD'[:len(rows)] + 'X'
    if (not 1 <= len(rows) <= 4 or not isinstance(scores, list) or len(scores) != len(keys)
            or any(type(x) not in (int, float) or not 0 <= x <= 1 for x in scores)
            or sum(scores) > 1.001 or any(not isfinite(x) for row in rows for x in row)):
        return baseline, 'invalid'
    i = scores.index(max(scores))
    if keys[i] != reply.get('letter'):
        return baseline, 'invalid'
    if keys[i] == 'X' or scores[i] < .55:
        return baseline, 'abstain'
    d, m, t, _ = rows[i]
    d0, m0, t0, _ = rows[baseline]
    if i != baseline and m <= m0 + 1e-6 and d >= d0 and t >= t0:
        return baseline, 'dominated'
    if d > 1.12*d0 or m + 1e-6 < m0 or t > t0 + .65:
        return baseline, 'guard'
    return i, 'changed' if i != baseline else 'confirmed'
