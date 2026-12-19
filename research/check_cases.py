"""Compare a set of playable test cases against alternative implementations.

The caller supplies valid inputs, an expected-result function, plausible faulty
rules and the selected inputs. Never change a case the caller marked required.
"""
from collections import Counter


def audit(candidates, expected, alternatives, selected, required=()):
    """Return detection gaps and single-case substitutions preserving prior detections.

    Inputs are unique, hashable scenario IDs. Rules are pure functions of one ID.
    Tie-break by supplied order. A recommendation is local, not a global minimum.
    """
    cases, selected, required = list(candidates), list(selected), set(required)
    pool = set(cases)
    used = set(selected)
    if not alternatives or not pool:
        raise ValueError("至少提供一个场景和一种待查误写")
    if len(cases) != len(pool) or len(selected) != len(used):
        raise ValueError("不能重复计算同一场景")
    if not required <= used <= pool:
        raise ValueError("必测场景须已选，所选场景须能实际走到")
    outputs, hits = {}, {}
    for key in cases:
        outputs[key] = expected(key)
        hits[key] = {bug for bug, fn in alternatives.items() if fn(key) != outputs[key]}
    counts = Counter(bug for key in selected for bug in hits[key])
    detected = set(counts)
    missing = set(alternatives) - detected
    undetectable = missing.difference(*hits.values())
    swaps = []
    for new in cases:
        gain = hits[new] & missing
        if not gain or new in used:
            continue
        for old in selected:
            if old in required or any(counts[b] == 1 and b not in hits[new] for b in hits[old]):
                continue
            swaps.append((old, new, outputs[new], gain))
    swaps.sort(key=lambda x: -len(x[3]))
    return {"detected": detected, "missing": missing, "undetectable": undetectable,
            "swaps": swaps, "hits": hits}


if __name__ == "__main__":
    # 假设玩家至多花费一次优惠券，过期或没领取时都不能用。
    cases = [(owned, expired) for owned in (False, True) for expired in (False, True)]
    rules = {"过期照用": lambda k: k[0], "只看期限": lambda k: not k[1],
             "等价规则": lambda k: not (k[1] or not k[0])}
    result = audit(cases, lambda k: k[0] and not k[1], rules, cases[:3], [cases[2]])
    assert result["detected"] == {"只看期限"}
    assert result["undetectable"] == {"等价规则"}
    assert result["swaps"] == [(cases[1], cases[3], False, {"过期照用"})]
    print("优惠券过期检查通过。保留必测行后，换一条能查出第二种错误。")
