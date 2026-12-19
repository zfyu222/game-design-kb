"""按合法动作枚举送药当天的全部走法，可以选提前收工。"""
from itertools import product

def routes(start, price):
    cap = 2 if price is None else 3
    for turns in (0, 1, 2):
        for loads in product(range(cap + 1), repeat=turns):
            cash, left = start - (price or 0), 3
            steps = [cash]
            for n in loads:
                cash -= 2 + 4 * n
                if cash < 0:
                    break
                sold = min(n, left)
                left -= sold
                cash += sold * 7
                steps.append(cash)
            else:
                yield cash, loads, steps

def best(start, price):
    return max(routes(start, price))

if __name__ == '__main__':
    for start in range(10, 18):
        values = [best(start, p) for p in (None, 2, 1)]
        print(start, *values)
        assert [v[0] - start for v in values] == [5, 0 if start == 10 else 3 if start < 16 else 5, 4 if start < 15 else 6]
    assert best(10, 1) == (14, (1, 2), [9, 10, 14])
    assert best(15, 1) == (21, (3,), [14, 21])
