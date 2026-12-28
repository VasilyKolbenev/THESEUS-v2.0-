def choose(x, h, left, slots, t):
    """Test where recent records predict the most net benefit, reserving some
    capacity for uncertain readings and adjusting the cutoff to the quota.
    Bench coincidences provide an early signal while net credits supply the
    eventual comparison between tested and untested batches.
    """
    if not left:
        return 0

    contexts = {x: 1.0}
    records = []
    for i, record in enumerate(h):
        readings, action, net, errors, bench = record
        age = len(h) - 1 - i
        weight = 1.0 / (1.0 + age / 45.0) ** 2
        contexts[readings] = contexts.get(readings, 0.0) + weight
        records.append((readings, action, net, errors, bench, weight))

    scores = {}
    gains = {}
    for readings in contexts:
        mass = [0.0, 0.0]
        credit = [0.0, 0.0]
        error = 0.0
        coincidence = 0.0
        exact_tests = 0.0
        for old, action, net, errors, bench, weight in records:
            distance = sum(old[j] != readings[j] for j in range(4))
            affinity = (1.0, 0.18, 0.045, 0.012, 0.004)[distance]
            w = weight * affinity
            mass[action] += w
            credit[action] += w * net
            if action:
                coincidence += w * (bench == 1)
                exact_tests += weight * (distance == 0)
            else:
                error += w * errors

        error_rate = (error + 3.0) / (mass[0] + 1.5)
        p = (coincidence + 0.09 + 0.10 * error_rate) / (mass[1] + 1.2)
        prior = p * min(38.0, 9.0 + 8.0 * error_rate) - 0.48
        overlap = mass[0] * mass[1] / (mass[0] + mass[1] + 0.01)
        difference = (credit[1] / max(mass[1], 0.01)
                      - credit[0] / max(mass[0], 0.01))
        gain = (overlap * difference + 3.0 * prior) / (overlap + 3.0)
        bonus = 4.0 / (1.0 + exact_tests) ** 0.65
        gains[readings] = gain
        scores[readings] = gain + bonus

    score = scores[x]
    higher = sum(contexts[k] for k in contexts if scores[k] > score)
    tied = sum(contexts[k] for k in contexts if scores[k] == score)
    expected = sum(contexts.values())
    # Spread tests over tied readings and spend faster when quota would expire.
    phase = ((t * 37 + 13) % 101) / 101.0
    rank = (higher + phase * tied) / expected
    rate = left / slots
    if t == 1:
        return 1
    if left >= slots:
        return int(score > 0.15)
    if gains[x] <= -1.5 and score <= 0.15:
        return 0
    return int(rank < min(1.0, 1.15 * rate) and score > 0.15)
