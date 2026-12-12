"""Export this board's EasyEDA placements on the corresponding KiCad substrate."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from build123d import Color, Compound, Pos, Rot, export_step, import_step, scale

NAME = "mcu-xiao-nrf52840-plus"
HERE = Path(__file__).resolve().parent


def placements(project):
    with ZipFile(project) as archive:
        (source,) = [n for n in archive.namelist() if n.endswith(".epru")]
        lines = archive.read(source).decode().splitlines()
    components = {}
    attrs = {}
    pcb = False
    for line in lines:
        h, b = map(json.loads, line.removesuffix("|").split("||", 1))
        if h["type"] == "DOCHEAD":
            pcb = b["docType"] == "PCB"
        elif pcb and h["type"] == "COMPONENT":
            components[h["id"]] = b
        elif pcb and h["type"] == "ATTR":
            attrs.setdefault(b["parentId"], {})[b["key"]] = b["value"]
    for key, part in components.items():
        fields = attrs[key]
        ref = fields["Designator"]
        if ref in {"REF**", "JP1", "J4", "J5", "U2"}:
            continue
        if part["layerId"] != 1:
            raise ValueError(f"Unexpected bottom placement: {ref}")
        yield ref, fields["Supplier Part"], part


def download(url):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "2", url])


def model_file(cache, uuid):
    if not re.fullmatch("[0-9a-f]{32}", uuid):
        raise ValueError(uuid)
    path = cache / (uuid + ".step")
    if not path.exists():
        # The SOD-323 model is addressed directly by its mesh ID.
        asset = uuid
        if uuid != "ce36e75fe1e54e2eb1a63ddc7552c85f":
            data = json.loads(
                download("https://pro.easyeda.com/api/components/" + uuid)
            )
            asset = json.loads(data["result"]["dataStr"])["model"]
        if not re.fullmatch("[0-9a-f]{32}", asset):
            raise ValueError(asset)
        body = download("https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/" + asset)
        if not body.startswith(b"ISO-10303-21"):
            raise ValueError(f"No STEP for {uuid}")
        path.write_bytes(body)
    return path


def build(args):
    parts = []
    with tempfile.TemporaryDirectory() as folder:
        bare = Path(folder) / "board.step"
        subprocess.run(
            [
                args.kicad,
                "pcb",
                "export",
                "step",
                "--board-only",
                "-o",
                str(bare),
                str(args.board),
            ],
            check=True,
        )
        (board,) = import_step(bare).solids()
    # KiCad board-only export omits copper and mask thickness.
    board = scale(board, by=(1, 1, 1.6 / board.bounding_box().size.Z))
    board.label = "PCB"
    board.color = Color("#203736")
    parts.append(board)
    args.cache.mkdir(parents=True, exist_ok=True)
    for ref, code, p in placements(args.project):
        a = p["attrs"]
        uuid = a["3D Model"].split("|")[0]
        shape = import_step(model_file(args.cache, uuid))
        box = shape.bounding_box()
        mid = box.center()
        # All assigned parts use native STEP dimensions and Z rotation only.
        _, _, _, rz, rx, ry, x, y, z = map(float, a["3D Model Transform"].split(","))
        if rx or ry:
            raise ValueError(ref)
        datum = Pos(-mid.X, -mid.Y, -box.min.Z)
        offset = Pos(x * 0.0254, y * 0.0254, z * 0.0254) * Rot(0, 0, rz)
        placement = Pos(p["x"] * 0.0254, p["y"] * 0.0254, 1.6) * Rot(0, 0, p["angle"])
        part = placement * offset * datum * shape
        part.label = f"{ref}_{code}"
        parts.append(part)
    if len(parts) < 2:
        raise ValueError("No PCB placements found")
    export_step(Compound(children=parts, label=NAME), args.output)
    print(f"Exported board and {len(parts)-1} parts to {args.output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--board",
        type=Path,
        default=HERE.parents[1] / "dya-v2" / NAME / (NAME + ".kicad_pcb"),
    )
    parser.add_argument("--project", type=Path, default=HERE / (NAME + ".epro2"))
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache" / NAME)
    parser.add_argument(
        "--kicad",
        default=shutil.which("kicad-cli")
        or "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli",
    )
    parser.add_argument("output", type=Path)
    build(parser.parse_args())
