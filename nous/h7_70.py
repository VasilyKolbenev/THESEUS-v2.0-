TITLE = "Устойчивость связи и память наблюдений"
WHY = "Я предпочитаю меньше расхождений в пакетах. При равном числе расхождений ценю короткие серии сбоев и сохранение наблюдений при разных показаниях."
NAMES = ("Проверка по интервалу", "Проверка по наблюдениям")
RULE = "Для прогонов одинаковой длины предпочту меньше расхождений, затем более короткую серию сбоев, больше разных показаний в копиях и больший остаток разрешений."


def act(k, x, h, p, left, slots, t):
    if left <= 0:
        return 0

    if k == 0:
        test = slots % 4 == 1
    else:
        untested = [row for row in h[-32:] if row[0] == x and row[3] == -1]
        useful = sum(row[2] for row in untested) >= len(untested) > 0
        baseline = slots % 8 == 1
        test = baseline or (left > (slots + 7) // 8 and (useful or x[0] == 1))

    remaining = left - int(test)
    reserve = (slots - 1 + (3 if k == 0 else 7)) // (4 if k == 0 else 8)
    novel = all(row[0] != x for row in p)
    copy = remaining > reserve and novel
    return int(test) + 2 * int(copy)


def criterion(c):
    return (-c["misses"], -c["streak"], c["kinds"], c["spare"])
