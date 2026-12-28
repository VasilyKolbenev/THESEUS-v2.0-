def choose(p, rule, cert, past, now):
    day = len(past)
    history_weight = 44.0 * 0.94 ** day + 4.0
    forecasts, values = [], []
    for i, historical in enumerate(p):
        a = 0.5 + history_weight * historical
        b = 0.5 + history_weight * (1.0 - historical)
        errors = samples = 0.0
        for t in range(max(0, day - 70), day):
            age = day - t
            weight = 0.89 ** (age - 1)
            if t < len(cert):
                errors += weight * cert[t][i]
                samples += weight * 24
            if i in past[t][0]:
                errors += weight * past[t][0][i]
                samples += weight * 12
        scale = 1.0 / (1.0 + samples / 55.0)
        a += scale * errors
        b += scale * (samples - errors)
        n = a + b
        if now is not None:
            prob = (a + now[i]) / (n + 12) if i in now else a / n
            forecasts.append(prob)
            continue
        mass = 1.0
        for k in range(12):
            mass *= (b + k) / (n + k)
        after = 0.0
        for k in range(13):
            after += mass * min(3.0, 10.0 * (a + k) / (n + 12))
            if k < 12:
                mass *= (12 - k) * (a + k) / ((k + 1) * (b + 11 - k))
        value = 24.0 * (min(3.0, 10.0 * a / n) - after) - 6.0
        if value > 0.0:
            values.append((value, i))
    if now is None:
        return [i for _, i in sorted(values, reverse=True)[:2]]
    return forecasts, ''.join('V' if prob > 0.3 else 'K' for prob in forecasts)
