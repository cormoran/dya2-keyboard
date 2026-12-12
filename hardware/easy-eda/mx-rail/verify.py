"""Check the released EasyEDA archives and the MX-to-TCA9555 maps with Python 3."""
import csv
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).parent


def board(name):
    base = ROOT / ("DYA2-MX-" + name)
    with zipfile.ZipFile(base.with_suffix(".epro2")) as archive:
        lines = archive.read(base.name + ".epru").decode().splitlines()
    records = defaultdict(list)
    page = None
    for line in lines:
        if "||" not in line:
            continue
        header, data = map(json.loads, line.rstrip("|").split("||", 1))
        if header["type"] == "DOCHEAD":
            page = data["docType"]
        elif page == "PCB":
            records[header["type"]].append((header["id"], data))
    refs = {a["parentId"]: a["value"] for _, a in records["ATTR"] if a["key"] == "Designator"}
    nets = defaultdict(dict)
    for key, data in records["PAD_NET"]:
        if data["padNet"]:
            _, component, pad, _ = json.loads(key)
            nets[refs[component]][int(pad)] = data["padNet"]
    assert sum(p["layerId"] == 11 for _, p in records["POLY"]) == 1
    assert {a["layerId"] for _, a in records["LINE"]} == {1, 2}
    assert all(a["width"] * 0.0254 >= 0.15 for _, a in records["LINE"])
    assert all(a["holeDiameter"] * 0.0254 >= 0.299 for _, a in records["VIA"])
    with zipfile.ZipFile(ROOT / (base.name + "-Gerber.zip")) as archive:
        assert archive.testzip() is None
        suffixes = {Path(f).suffix for f in archive.namelist()}
        assert {".gtl", ".gbl", ".gts", ".gbs", ".gm1", ".drl"} <= suffixes
        job = json.loads(archive.read(name + "-job.gbrjob"))["GeneralSpecs"]
        assert job["LayerNumber"] == 2
        assert job["BoardThickness"] == (1.6 if name in ("left", "right") else 0.8)
        if name not in ("left", "right"):
            assert job["Castellated"]
            with open(ROOT / (base.name + "-BOM.csv")) as f:
                bom = [r for row in csv.DictReader(f) for r in row["Designator"].split(",")]
            with open(ROOT / (base.name + "-CPL.csv")) as f:
                placements = list(csv.DictReader(f))
            cpl = [row["Designator"] for row in placements]
            assert all(row["Layer"] == "Top" for row in placements)
            # Rotation is relative to the JLCPCB part model. Check the reviewed choices.
            for row in placements:
                if row["Designator"].startswith("U"):
                    assert float(row["Rotation"]) == {"touch": 270, "io": 0}[name]
            assert sorted(bom) == sorted(cpl) == sorted(set(refs.values()) - {"J2"})
    print(name, sum(map(len, nets.values())), "connected pads,", len(records["VIA"]), "vias")
    return nets


def check():
    io, touch, ffc = map(board, ["io", "touch", "ffc"])
    assert ffc["J1"] == {i: f"F{i}" for i in range(1, 25)}
    assert set(ffc["J2"].values()) == set(ffc["J1"].values())
    assert all(ffc[f"R{i}"] == {1: pin, 2: "F24"} for i, pin in enumerate(["F5", "F7", "F3"], 1))
    assert io["U1"] == dict(enumerate(
        ["INT", "A1", "A2"] + [f"P0{i}" for i in range(8)] + ["GND"]
        + [f"P1{i}" for i in range(8)] + ["A0", "SCL", "SDA", "3V3"], 1))
    for i in range(1, 5):
        assert touch[f"U{i}"] == dict(enumerate(
            [f"Q{i}", "GND", f"E{i}", "GND", "3V3", "GND"], 1))
    for side, count in (("left", 36), ("right", 42)):
        host = board(side)
        for pad, signal in ffc["J2"].items():
            wanted = {"F3": "INT", "F5": "SDA", "F7": "SCL", "F12": "GND",
                      "F13": "GND", "F24": "3V3", "F19": "Q1", "F20": "Q2",
                      "F21": "Q3", "F22": "Q4"}.get(signal)
            assert host["J1"].get(pad) == wanted
        assert host["J2"] == touch["J2"]
        keys = Counter()
        with open(ROOT / f"DYA2-MX-{side}-map.csv") as f:
            for row in csv.DictReader(f):
                net = "K" + str(int(row["I2C"], 16) - 32) + row["Port"] + row["Bit"]
                assert set(host[row["Key"]].values()) == {"GND", net}
                keys[net] += 1
        assert len(keys) == count == sum(keys.values())
        assert len([r for r in host if r.startswith("SW")]) == count
        for i in range(3):
            for pin, signal in io["J2"].items():
                if signal.startswith("P"):
                    net = f"K{i}" + signal[1:]
                    wanted = net
                elif signal.startswith("A"):
                    wanted = "3V3" if i & (1 << int(signal[1])) else "GND"
                else:
                    wanted = signal
                assert host[f"J{i + 3}"].get(pin) == wanted
        assert not any(r.startswith("D") for r in host)


if __name__ == "__main__":
    check()
