"""只测操作串。一次只开一个故障，状态相同但可用操作不同也算可见差别。"""
from dataclasses import dataclass, replace
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent
ARMS = dict(B="CH", G="BE", K="AG", S="FD")
# 交卷后固定的替换，用稿号和原串定位，不覆盖原始交付。
FIXES = {"A":("TDETRCXPTH","PTETQTHCX"), "C":("XTEPTHCT","XPTQTHCT"),
         "F":("PTDRDHETC","PTQTDHETC"), "H":("PTDRDHCT","PTDRCTHC")}


@dataclass(frozen=True)
class State:
    whistle: str = "ground"
    letter: str = "held"
    open: bool = False
    visits: int = 0
    shifts: int = 0
    mailed: int = 0
    withdrawn: bool = False

    def actions(self, fault=0):
        if not self.open:
            pick = self.whistle == "ground" and (fault != 1 or self.visits)
            post = self.letter == "held" and not (fault == 10 and self.shifts)
            return "T" + ("P" if pick else "") + ("X" if post else "")
        buttons = "CEQ"
        if self.whistle == "held":
            buttons += "H"
        if self.letter == "held" and (not self.shifts or fault == 4):
            if not ((fault == 3 and self.visits == 1 and self.whistle == "held")
                    or (fault == 5 and self.whistle == "ground")):
                buttons += "D"
        if self.letter == "stored" or (fault == 11 and self.letter == "carried"):
            buttons += "R"
        return buttons

    def view(self, fault=0):
        return self.whistle, self.letter, self.open, self.shifts, self.mailed, self.actions(fault)

    def step(self, key, fault=0):
        assert key in self.actions(fault)
        if key == "P":
            lose = fault == 16 and self.letter == "stored"
            return replace(self, whistle="held", letter="held" if lose else self.letter)
        if key == "X":
            return replace(self, letter="posted", mailed=self.mailed+1)
        if key == "T":
            s = replace(self, open=True, visits=min(2, self.visits+1))
            if fault == 2 and self.whistle == "held":
                return s.step("H")
            if fault == 12 and self.shifts:
                return replace(s, shifts=2)
            return s
        if key == "D":
            if fault == 6:
                return replace(self, letter="carried", mailed=1)
            return replace(self, letter="stored")
        if key == "R":
            return replace(self, letter="held", withdrawn=True)
        if key == "H":
            send = self.letter == "stored" or (fault == 7 and self.withdrawn and self.letter == "held")
            double = fault == 9 and self.letter == "posted"
            return replace(self, whistle="returned", shifts=self.shifts+1,
                           letter="carried" if send else self.letter,
                           mailed=self.mailed+int(send or double))
        s = self
        if fault == {"E":13, "C":14, "Q":15}[key] and self.whistle == "held":
            s = self.step("H")
        if fault == 8 and self.letter == "stored":
            s = replace(self, letter="held")
        return replace(s, open=False)


def audit(seq):
    s = State()
    alts = {i:s for i in range(1,17)}
    for step, key in enumerate(seq, 1):
        if key not in s.actions():
            return set(), f"{seq} 第{step}步 {key} 未开放，可用 {s.actions()}"
        s = s.step(key)
        for i, a in list(alts.items()):
            if key not in a.actions(i):
                del alts[i]
                continue
            a = a.step(key,i)
            if s.view() != a.view(i):
                del alts[i]
            else:
                alts[i] = a
    return set(range(1,17))-alts.keys(), ""


def report(strings):
    seen, errors = set(), []
    assert len(strings) == 5
    for seq in strings:
        assert re.fullmatch("[PTXDRHCEQ]{1,10}",seq)
        hit, err = audit(seq)
        seen.update(hit)
        if err:
            errors.append(err)
    return len(seen), sorted(set(range(1,17))-seen), errors


def entry(tag):
    raw = (HERE / (tag+".txt")).read_text(encoding="utf8")
    body, tests = raw.split("TEST")
    return len("".join(body.split())), tests.split()


if __name__ == "__main__":
    judges = [json.loads((HERE/f"judge{i}.json").read_text(encoding="utf8")) for i in (1,2)]
    assert len((HERE/"review.md").read_text(encoding="utf8").strip()) == len((HERE/"general.md").read_text(encoding="utf8").strip()) == 341
    assert len({tag for tags in ARMS.values() for tag in tags}) == 8
    for arm, tags in ARMS.items():
        for tag in tags:
            n, seqs = entry(tag)
            assert n <= 550
            scores = [j[tag]["score"] for j in judges]
            assert all(re.fullmatch("[01]{6}",score) for score in scores)
            original = report(seqs)
            print(arm,tag,n,*scores,original)
            if tag in FIXES:
                old,new = FIXES[tag]
                assert len(new) <= len(old)
                seqs[seqs.index(old)] = new
                print("  替换",old,new,report(seqs))
            assert report(seqs) == (16,[],[])
    for j in judges:
        print("逐项通过", [sum(int(j[tag]["score"][i]) for tag in j) for i in range(6)])
