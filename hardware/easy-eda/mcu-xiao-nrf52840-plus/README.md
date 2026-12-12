# XIAO MCU board · Rev 2.0

Use the supplied `mcu-xiao-nrf52840-plus.epro2` directly in EasyEDA Pro.
The PCB and schematic use LCSC device references while retaining the KiCad pad numbering,
footprints and routing. The 154 connected pads match the source KiCad board.
A second conversion through Chameleon removes the PCB model attributes.

The 24 model placements include J6 (C28952, a representative 1.27 mm vertical header).
J4 shares space with J1 and has no assigned part. J4, J5 and JP1 remain pads only.
U2 has no confirmed XIAO nRF52840 Plus library model and is omitted from the standard export.
Check the connector clearances on hardware before using this as a case reference.

## STEP export

With KiCad CLI, curl and Python 3.11 with build123d 0.11.1 installed, run from this directory:

```sh
python3 export_step.py assembly.step
```

This reads the original KiCad outline and holes, sets the nominal thickness to 1.6 mm,
and places native-size STEP solids using the EasyEDA PCB model IDs, rotations and offsets.
It downloads the referenced EasyEDA assets on first use and caches them under
`~/.cache/mcu-xiao-nrf52840-plus`. Use `--kicad PATH` to specify the CLI.
Keep the two source files in sync. This exporter supports the current top-side placements
with Z rotations only. It omits copper, silkscreen and solder.
