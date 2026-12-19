"""复核原始输入、交稿长度、人工判分和独立选稿。分数不由程序推断。"""
import json
import re
from inputs import PAIRS, check, fingerprint, packet, read


def parts(tag):
    text = read(tag + ".txt")
    headings = list(re.finditer(r"(?m)^(拾色格|双色印章)(?:：|$)", text))
    assert len(headings) == 2, tag
    grid_first = any(tag in rounds[0] for rounds in PAIRS.values())
    assert (headings[0][1] == "拾色格") == grid_first
    cut = headings[1].start()
    out = [text[:cut], text[cut:]]
    return out if grid_first else out[::-1]


def main():
    assert check() == json.loads(read("inputs.json"))
    scores = json.loads(read("scores.json"))
    reviews = json.loads(read("reviews.json"))
    assert set(scores) == set("ABCDEFGH")
    assert len(reviews) == 2
    assert {p for p in json.loads(read("dispatch.json"))} == set("GACH")
    for n in (0, 1):
        group = "".join(rounds[n] for rounds in PAIRS.values())
        for reviewer, picks in reviews.items():
            for task in ("grid","stamp"):
                pick = picks["r"+str(n+1)][task]
                assert pick["pick"] in group and pick["why"] and pick["against"]
        print("轮次",n+1,"拾色格、双色印章各含标题的非空白字符数，核验分，评审选中次数")
        for model, rounds in PAIRS.items():
            for i, tag in enumerate(rounds[n]):
                assert packet(tag) == packet(PAIRS["local"][n][i])
                row = scores[tag]
                assert row["sha256"] == fingerprint(read(tag+".txt")), tag
                lengths = [len("".join(s.split())) for s in parts(tag)]
                values, votes = [], []
                for task in ("grid","stamp"):
                    assert re.fullmatch("[01]{4}",row[task])
                    values.append(row[task].count("1"))
                    votes.append(sum(r["r"+str(n+1)][task]["pick"]==tag for r in reviews.values()))
                print(model,tag,["题面","节选"][i],lengths,values,votes,"超长" if max(lengths)>420 else "")


if __name__ == "__main__":
    main()
