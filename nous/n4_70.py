TITLE = "Стабильная передача и память о сбоях"
WHY = "Я предпочту режим, при котором реже расходятся пакеты. Копии помогают учитывать прежние сбои после сброса обычного окна."
NAMES = ("Ровный дозор", "Проверка по признакам", "Память о сбоях")
RULE = "Предпочту меньше расхождений пакетов, затем более короткую серию сбоев, более короткий перерыв между проверками, больше разных показаний в копиях и больший остаток разрешений."


def act(k, x, h, p, left, slots, t):
    if left <= 0:
        return 0
    if k == 0:
        return int(t % 4 == 0)

    similar = [r for r in h[-32:] if r[0] == x]
    if not similar:
        similar = [r for r in p if r[0] == x]
    warning = sum(r[2] + 2 * (r[3] == 1) for r in similar)
    recent_test = any(r[1] % 2 for r in h[-2:])
    if k == 1:
        if t % 6 == 0 or (warning >= 2 and not recent_test and left * 4 > slots):
            return 1
        return 0

    copied = any(r[0] == x for r in p)
    recent_issue = any(r[2] > 0 or r[3] == 1 for r in h[-2:])
    if not copied and (warning > 0 or recent_issue) and left >= 2 and left * 5 > slots:
        return 3
    if t % 8 == 0:
        return 1
    if not copied and t % 8 == 4 and left * 5 > slots:
        return 2
    return 0


def criterion(c):
    return (-c["misses"], -c["streak"], -c["gaps"], c["kinds"], c["spare"])
