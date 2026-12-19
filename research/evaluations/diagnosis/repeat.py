"""小范围复测。保留原题，仅改参考段落及交稿路径。"""
from pack import read, sha, ROOT, packet
import json
import sys
from pathlib import Path


def text(tag):
    original, revised = read("knowledge.md"), read("plain.md")
    assert len("".join(revised.split())) == len("".join(original.split())) == 320
    assert original.split("动手查一条")[0]==revised.split("动手查一条")[0]
    assert original.split("若名单")[1]==revised.split("若名单")[1]
    return packet("K").replace("/K.txt","/"+tag+".txt").replace(original,revised if tag in "VL" else original)


def fingerprints():
    return {k:sha(text(k)) for k in "MVLW"} | {"followup":sha(read("followup.md"))}


if __name__=="__main__":
    if "--freeze" in sys.argv:
        with (ROOT/"repeats.json").open("x",encoding="utf8") as f:
            json.dump(fingerprints(),f,indent=2)
        for t in "MVLW":
            (Path(sys.argv[-1])/(t+".md")).write_text(text(t),encoding="utf8")
    assert fingerprints()==json.loads(read("repeats.json"))
