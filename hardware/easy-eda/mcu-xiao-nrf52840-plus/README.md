# XIAO MCU board · Rev 2.0

Use the supplied `mcu-xiao-nrf52840-plus.epro2` directly in EasyEDA Pro.
The PCB and schematic use LCSC device references while retaining the KiCad pad numbering,
footprints and routing. The 154 connected pads match the source KiCad board.
A second conversion through Chameleon removes the PCB model attributes.

The 23 model placements include the six-pin J3 with its body rotated 180 degrees.
The rightmost J6 retains its holes and pads only.
J4 shares space with J1 and has no assigned part. J4, J5 and JP1 remain pads only.
U2 has no confirmed XIAO nRF52840 Plus library model and is omitted from the standard export.
Check the connector clearances on hardware before using this as a case reference.

## STEP export

With KiCad CLI, curl and Python 3.11 with build123d 0.11.1 installed, run from this directory:

```sh
python3 export_step.py assembly.step
```

This reads the original KiCad outline and holes, models a black 1.2 mm substrate,
and places native-size STEP solids using the EasyEDA PCB model IDs, rotations and offsets.
It downloads the referenced EasyEDA assets on first use and caches them under
`~/.cache/mcu-xiao-nrf52840-plus`. Use `--kicad PATH` to specify the CLI.
Keep the two source files in sync. This exporter supports the current top-side placements
with Z rotations only. It omits copper, silkscreen and solder.

## Inverted XIAO assembly

Extract `XIAO-nRF52840 v15.step` from [Seeed's Sense model archive](https://files.seeedstudio.com/wiki/XIAO-BLE/seeed-studio-xiao-nrf52840-3d-model.zip).
The optional STEP assembly places this proxy above the carrier, component side down,
with two illustrative 7-pin strips on the 2.54 mm pitch rows. These parts are added
during STEP export. The EasyEDA project retains the original electrical footprint.

```sh
python3 export_step.py --xiao "XIAO-nRF52840 v15.step" aligned.step
python3 export_step.py --xiao "XIAO-nRF52840 v15.step" --gap 2.5 gap-2.5.step
```

The default face-to-face gap is 2.085 mm. The JL3 centre is 0.480 mm above the
carrier top and the proxy USB centre is 1.605 mm below the module face.
Both centres sit 1.680 mm above the carrier bottom. A 2.5 mm gap raises the
module port by 0.415 mm. Verify with the actual Plus module and header before
finalising enclosure clearances. The 1.2 mm stack applies to the EasyEDA copy and
exported assembly. The KiCad source retains its original stack.
