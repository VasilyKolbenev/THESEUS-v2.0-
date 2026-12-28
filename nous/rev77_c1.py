import math

def choose(p, rule, cert, past, now):
    baseline = tuple(min(0.99, max(0.01, rate)) for rate in p)
    shifted = tuple(baseline[i ^ 3] for i in range(8))
    switch = 0.035

    def update(weight, observations, size):
        first, second = 1.0 - weight, weight
        for i, count in observations:
            x, y = baseline[i], shifted[i]
            first *= x ** count * (1.0 - x) ** (size - count)
            second *= y ** count * (1.0 - y) ** (size - count)
        return second / (first + second)

    weight = 0.005
    for t, (probes, _, _) in enumerate(past):
        if t < len(cert):
            weight = update(weight, enumerate(cert[t]), 24)
        else:
            weight = update(weight, probes.items(), 12)
        weight = switch + (1.0 - 2.0 * switch) * weight

    if now is not None:
        weight = update(weight, now.items(), 12)
        forecast = tuple((1.0 - weight) * x + weight * y
                         for x, y in zip(baseline, shifted))
        return forecast, ''.join('V' if rate > 0.3 else 'K' for rate in forecast)

    def loss(first, second):
        return 24.0 * sum(min(3.0 * (first + second), 10.0 * (first * x + second * y))
                          for x, y in zip(baseline, shifted))

    prior_loss = loss(1.0 - weight, weight)
    best_value, best_probe = 6.0, []
    for i, (x, y) in enumerate(zip(baseline, shifted)):
        after = sum(loss((1.0 - weight) * math.comb(12, k) * x ** k * (1.0 - x) ** (12 - k),
                         weight * math.comb(12, k) * y ** k * (1.0 - y) ** (12 - k))
                    for k in range(13))
        if prior_loss - after > best_value:
            best_value, best_probe = prior_loss - after, [i]
    return best_probe
