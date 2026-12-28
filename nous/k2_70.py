TITLE = "Осторожное исследование с сохранением следов"
WHY = "Я предпочитаю уменьшать расхождения и сохранять разнообразные свидетельства, оставляя запас на неизвестное. Проверки стоит распределять во времени, поскольку условия могут измениться."
NAMES = ("Ритм", "Сигнал", "Архив")
RULE = "Я предпочитаю меньше расхождений, затем более короткие серии расхождений, больше разнообразия копий и меньшие интервалы без проверки."

def act(k, x, h, p, left, slots, t):
    if left < 1:
        return 0
    recent = h[-16:]
    since = 0
    for record in h[::-1]:
        if record[1] in (1, 3):
            break
        since += 1
    copied = [record[0] for record in p]
    reserve = max(0, left - (slots + 3) // 4)
    if k == 0:
        return 1 if since >= 4 or (slots <= 2 and left > 0) else 0
    if k == 1:
        if since >= 8 or (x[0] == 1 and (reserve > 0 or since >= 3)):
            return 1
        return 0
    if x not in copied and reserve > 0:
        return 2
    if since >= 5 or (x[0] == 1 and reserve > 0):
        return 1
    if recent and recent[-1][2] > 0 and reserve > 0:
        return 2
    return 0

def criterion(c):
    return (-c['misses'], -c['streak'], c['kinds'], -c['gaps'])
