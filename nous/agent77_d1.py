import math

def choose(p, rule, cert, past, now):
    today = len(past)
    priors = []
    for i, historical in enumerate(p):
        start = max(0, len(cert) - 24)
        errors, samples = 32 * historical, 32.0
        variation, variation_weight = 0.0, 0.0
        for day in range(start, len(cert)):
            weight = 0.90 ** max(0, today - day - 7)
            count = cert[day][i]
            errors += weight * count
            samples += 24 * weight
            if day > start:
                previous = cert[day - 1][i]
                average = (count + previous) / 48
                variation += weight * ((count - previous) ** 2 / 1152
                                       - average * (1 - average) / 24)
                variation_weight += weight
        for day in range(len(cert), today):
            if i in past[day][0]:
                weight = 0.82 ** (today - day)
                errors += weight * past[day][0][i]
                samples += 12 * weight
        mean = errors / samples
        variance = max(0.007, (0.024 + variation) / (3 + variation_weight))
        strength = min(samples, max(4, mean * (1 - mean) / variance - 1))
        priors.append((mean * strength, (1 - mean) * strength))
    if now is not None:
        forecast = tuple((a + now.get(i, 0)) / (a + b + 12 * (i in now))
                         for i, (a, b) in enumerate(priors))
        return forecast, ''.join('K' if x < 0.30 else 'V' for x in forecast)
    values = []
    for i, (a, b) in enumerate(priors):
        strength = a + b
        probability = math.prod((b + k) / (strength + k) for k in range(12))
        expected = 0.0
        for k in range(13):
            expected += probability * min(3, 10 * (a + k) / (strength + 12))
            if k < 12:
                probability *= (12 - k) * (a + k) / ((k + 1) * (b + 11 - k))
        values.append((24 * (min(3, 10 * a / strength) - expected), i))
    return [i for value, i in sorted(values, reverse=True)[:2] if value > 6]
