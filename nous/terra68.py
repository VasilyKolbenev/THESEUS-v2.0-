def choose(x, h, left, slots, t):
    """Spend the quota steadily while favoring contexts with higher observed test gains.

    Similar equipment readings share evidence, with global averages providing
    shrinkage when a context has few observations. Scheduled tests preserve
    coverage as conditions change, and unused quota is spent before expiry.
    """
    if left <= 0:
        return 0
    if left >= slots:
        return 1
    sums = [0.0, 0.0]
    weights = [0.0, 0.0]
    global_sums = [0.0, 0.0]
    global_weights = [0.0, 0.0]
    n = len(h)
    for i in range(n):
        old, action, net, errors, bench = h[i]
        age_weight = (i + 40.0) / (n + 40.0)
        distance = sum(1 for j in range(4) if old[j] != x[j])
        w = age_weight * (0.32 ** distance)
        sums[action] += w * net
        weights[action] += w
        global_sums[action] += age_weight * net
        global_weights[action] += age_weight
    if global_weights[0] and global_weights[1]:
        avg0 = global_sums[0] / global_weights[0]
        avg1 = global_sums[1] / global_weights[1]
        estimate0 = (sums[0] + 3.0 * avg0) / (weights[0] + 3.0)
        estimate1 = (sums[1] + 3.0 * avg1) / (weights[1] + 3.0)
        gain = estimate1 - estimate0
        if gain > 1.5 and slots > 2 * left:
            return 1
        if gain > 0.25 and slots <= 6 * left:
            return 1
    if slots <= 4 * left:
        return 1
    return 0
