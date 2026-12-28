def choose(p, rule, cert, past, now):
    if now is None:
        return []
    probs = []
    actions = []
    for i in range(8):
        errors = 4.0 * p[i]
        total = 4.0
        for counts in cert[-12:]:
            errors = errors * 0.8 + counts[i]
            total = total * 0.8 + 24.0
        if i in now:
            errors += now[i]
            total += 12.0
        q = errors / total
        probs.append(q)
        actions.append("K" if q <= 0.3 else "V")
    return probs, "".join(actions)
