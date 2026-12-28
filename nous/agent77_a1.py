def choose(p, rule, cert, past, now):
    t = len(past)
    a = [1.0 + 24.0 * x for x in p]
    b = [1.0 + 24.0 * (1.0 - x) for x in p]
    for d, counts in enumerate(cert):
        w = 0.97 ** (t - 1 - d)
        for i, count in enumerate(counts):
            a[i] += w * count
            b[i] += w * (24 - count)
    for d, entry in enumerate(past):
        w = 0.97 ** (t - 1 - d)
        for i, count in entry[0].items():
            a[i] += w * count
            b[i] += w * (12 - count)
    if now is not None:
        for i, count in now.items():
            a[i] += count
            b[i] += 12 - count
        probs = [a[i] / (a[i] + b[i]) for i in range(8)]
        return probs, "".join("K" if x <= 0.3 else "V" for x in probs)
    values = []
    for i in range(8):
        x, y = a[i], b[i]
        total = x + y
        baseline = min(10 * x / total, 3.0)
        prob = 1.0
        for j in range(12):
            prob *= (y + j) / (total + j)
        expected = 0.0
        for k in range(13):
            expected += prob * min(10 * (x + k) / (total + 12), 3.0)
            if k < 12:
                prob *= (12 - k) * (x + k) / ((k + 1) * (y + 11 - k))
        values.append((24 * (baseline - expected) - 6, i))
    values.sort(reverse=True)
    return [i for value, i in values[:2] if value > 0]
