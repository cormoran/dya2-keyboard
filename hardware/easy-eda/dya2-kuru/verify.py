"""Check the distributed EasyEDA projects, module pinouts and scan table."""
import csv
import hashlib
import json
import math
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(file):
    with (ROOT / file).open() as f:
        return list(csv.DictReader(f))


def read(row):
    name = row["Board"]
    file = ROOT / f"DYA2-Kuru-{name}.epro2"
    assert hashlib.sha256(file.read_bytes()).hexdigest() == row["SHA256"], name
    docs = defaultdict(lambda: defaultdict(list))
    with zipfile.ZipFile(file) as archive:
        for line in archive.read(file.stem + ".epru").decode().splitlines():
            if "||" not in line:
                continue
            h, d = map(json.loads, line.rstrip("|").split("||", 1))
            if h["type"] == "DOCHEAD":
                key = d["uuid"] if d["docType"] == "FOOTPRINT" else d["docType"]
            else:
                docs[key][h["type"]].append((h.get("id"), d))
    b = docs["PCB"]
    attrs = defaultdict(dict)
    for _, a in b["ATTR"]:
        attrs[a["parentId"]][a["key"]] = a["value"]
    nets = defaultdict(dict)
    for key, d in b["PAD_NET"]:
        if d["padNet"]:
            _, i, j, _ = json.loads(key)
            nets[attrs[i]["Designator"]][int(j)] = d["padNet"]
    labels = Counter(
        a["value"] for _, a in docs["SCH_PAGE"]["ATTR"] if a["key"] == "NET"
    )
    assert labels == Counter(n for group in nets.values() for n in group.values())
    assert sum(labels.values()) == int(row["Pins"])
    assert len(b["LINE"]) == int(row["Traces"]) and len(b["VIA"]) == int(row["Vias"])
    assert {q["layerId"] for _, q in b["LINE"]} == {1, 2}
    assert all(
        q["netName"] in labels and q["width"] * 0.0254 >= 0.159 for _, q in b["LINE"]
    )
    assert all(
        q["netName"] in labels and q["holeDiameter"] * 0.0254 >= 0.299
        for _, q in b["VIA"]
    )
    assert sum(q["layerId"] == 11 for _, q in b["POLY"]) == 1
    main = name.startswith(("left", "right"))
    for k, d in b["COMPONENT"]:
        r = attrs[k]["Designator"]
        if not (r.startswith("J") or main and r.startswith("U")):
            continue
        if name == "ffc" and r == "J1":
            continue
        assert d["layerId"] == (2 if main else 1)
        pads = [p for _, p in docs[attrs[k]["FootprintName"]]["PAD"]]
        assert len(pads) == (
            10 if r == "J2" and main or name.startswith("touch") else 24
        )
        for y in {p["centerY"] for p in pads}:
            xs = sorted(p["centerX"] for p in pads if p["centerY"] == y)
            if r.startswith("J"):
                assert len(xs) in ((5,) if len(pads) == 10 else (10, 14)) and all(
                    round((v - u) / 100) in (1, 7)
                    and math.isclose(v - u, 100 * round((v - u) / 100), abs_tol=0.001)
                    for u, v in zip(xs, xs[1:])
                )
            else:
                assert len(xs) == 2
        if r.startswith("U"):
            ys = sorted({p["centerY"] for p in pads})
            assert len(ys) == 12 and all(
                math.isclose(v - u, 50, abs_tol=0.001) for u, v in zip(ys, ys[1:])
            )
        if not main:
            assert all(
                p["plated"] and p["hole"]["width"] * 0.0254 > 0.799 for p in pads
            )
    print(name, sum(labels.values()), "pins")
    return nets


def check():
    boards = {row["Board"]: read(row) for row in rows("review.csv")}
    f = boards["ffc"]
    assert f["J1"] == {i: f"F{i}" for i in range(1, 25)}
    assert sorted(f["J1"].values()) == sorted(f["J2"].values())
    for i, k in enumerate((5, 7, 3), 1):
        assert f[f"R{i}"] == {1: f"F{k}", 2: "F24"}
    t = boards["touch"]

    assert t["U1"] == {
        1: "E1",
        2: "E2",
        3: "E3",
        4: "E4",
        5: "3V3",
        6: "3V3",
        10: "GND",
        13: "Q4",
        14: "Q3",
        15: "Q2",
        16: "Q1",
    }
    bus = {
        3: "INT",
        5: "SDA",
        7: "SCL",
        12: "GND",
        13: "GND",
        17: "LED_DATA",
        18: "LED_EN",
        19: "Q1",
        20: "Q2",
        21: "Q3",
        22: "Q4",
        24: "3V3",
    }
    for s, count in [("left", 36), ("left-wide", 35), ("right", 42), ("right-iso", 41)]:
        b = boards[s]
        side = s[0].upper()
        assert b[f"Q{side}5"] == {1: "GATE", 2: "3V3", 3: "VLED"}
        assert b[f"R{side}5"] == {1: "LED_EN", 2: "GATE"}
        for j in range(1, 5):
            led = b[f"LED{j}"]
            assert led[2] == "GND" and led[4] == "VLED"
            assert led[3] == ("LED_DATA" if j == 1 else f"DATA{j-1}")
            if j < 4:
                assert led[1] == f"DATA{j}"
        assert b["J2"] == t["J1"]
        assert {int(f["J2"][k][1:]): v for k, v in b["J1"].items()} == bus
        table = [a for a in rows("inputs.csv") if a["Board"] == s]
        assert len(table) == len({a["Switch"] for a in table}) == count
        for i in range(3):
            u = b[f"U{i+1}"]
            for k, v in {
                1: "INT",
                2: "3V3" if i == 2 else "GND",
                3: "GND",
                12: "GND",
                21: "3V3" if i == 1 else "GND",
                22: "SCL",
                23: "SDA",
                24: "3V3",
            }.items():
                assert u[k] == v
        for a in table:
            r = a["Switch"]
            p = int(a["Pin"])
            bit = int(a["Bit"])
            assert 0 <= bit < 8 and p == (4, 13)[int(a["Port"])] + bit
            assert int(a["Address"], 16) == 31 + int(a["Expander"][1])
            assert b[r] == {1: "GND", 2: r} and b[a["Expander"]][p] == r


if __name__ == "__main__":
    check()
