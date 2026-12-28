def choose(p, rule, cert, past, now):
    t = len(past)
    start = 0
    for j in range(3, len(cert) - 1):
        diff = 0.0
        for i in range(8):
            old = sum(cert[k][i] for k in range(j - 3, j)) / 72
            new = (cert[j][i] + cert[j + 1][i]) / 48
            diff += abs(new - old)
        if diff > 2.0:
            start = j
    a = [1.0 + 8.0 * x for x in p]
    b = [1.0 + 8.0 * (1 - x) for x in p]
    if start:
        a = [1.0] * 8
        b = [1.0] * 8
    for d in range(start, len(cert)):
        w = 0.85 ** (len(cert) - 1 - d)
        for i, count in enumerate(cert[d]):
            a[i] += w * count
            b[i] += w * (24 - count)
    for d in range(start, len(past)):
        w = 0.85 ** max(0, len(cert) - 1 - d)
        for i, count in past[d][0].items():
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
