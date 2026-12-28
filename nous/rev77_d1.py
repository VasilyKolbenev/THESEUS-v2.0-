import math

def choose(p, rule, cert, past, now):
    regimes = (tuple(p), tuple(p[i ^ 3] for i in range(8)))
    def update(weight, observations, size):
        odds = math.log(weight / (1 - weight))
        for i, count in observations:
            a, b = regimes[0][i], regimes[1][i]
            odds += count * math.log(b / a)
            odds += (size - count) * math.log((1 - b) / (1 - a))
        return 1 / (1 + math.exp(-max(-30, min(30, odds))))
    def forecast(weight):
        return tuple(a + weight * (b - a) for a, b in zip(*regimes))
    def loss(weight):
        return 24 * sum(min(3, 10 * error) for error in forecast(weight))
    weight = 0.01
    for day, (probes, _, _) in enumerate(past):
        if day:
            weight = 0.02 + 0.96 * weight
        if day < len(cert):
            weight = update(weight, enumerate(cert[day]), 24)
        else:
            weight = update(weight, probes.items(), 12)
    if past:
        weight = 0.02 + 0.96 * weight
    if now is not None:
        errors = forecast(update(weight, now.items(), 12))
        return errors, ''.join('K' if error < 0.30 else 'V' for error in errors)
    baseline = loss(weight)
    best_value, best_index = 6, None
    for i, (a, b) in enumerate(zip(*regimes)):
        expected = 0.0
        for count in range(13):
            first = (1 - weight) * a ** count * (1 - a) ** (12 - count)
            second = weight * b ** count * (1 - b) ** (12 - count)
            expected += math.comb(12, count) * (first + second) * loss(
                second / (first + second))
        value = baseline - expected
        if value > best_value:
            best_value, best_index = value, i
    return [] if best_index is None else [best_index]
