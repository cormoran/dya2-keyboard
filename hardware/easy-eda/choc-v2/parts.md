# Choc V2 assembly parts

Import the left or right draft with **Import Project** in EasyEDA Pro. The PCB placements reference the following LCSC library models. The model references use the routed footprints' local coordinates, including the offset between the Choc switch center and the hot-swap socket.

| Part | Manufacturer part | JLCPCB part | Class | Left | Right |
| --- | --- | --- | --- | ---: | ---: |
| Matrix diode | 1N4148W | [C81598](https://jlcpcb.com/partdetail/C81598) | Basic | 48 | 56 |
| 100 Ω resistor | 0805W8F1000T5E | [C17408](https://jlcpcb.com/partdetail/C17408) | Basic | 1 | 1 |
| P-channel MOSFET | AO3401A | [C15127](https://jlcpcb.com/partdetail/C15127) | Basic | 1 | 1 |
| 24-pin FPC connector | FH34SRJ-24S-0.5SH(50) | [C324726](https://jlcpcb.com/partdetail/C324726) | Economic eligible | 1 | 1 |
| M2 nut | SMTSOM205BTR | [C5301790](https://jlcpcb.com/partdetail/C5301790) | Economic eligible | 6 | 4 |
| Addressable RGB LED | SK6812MINI-EA | [C5378731](https://jlcpcb.com/partdetail/C5378731) | Economic eligible | 4 | 4 |
| Front settings switch | SKQYACE010 | [C262417](https://jlcpcb.com/partdetail/C262417) | Hand solder, excluded from PCBA | 2 | 2 |
| Touch controller | TTP224C-BSBN | [C2890350](https://jlcpcb.com/partdetail/C2890350) | Economic eligible, limited supply | 1 | 1 |
| Choc V2 hot-swap socket | CPG135001S30 | [C5333465](https://jlcpcb.com/partdetail/C5333465) | Owner-supplied | 35 | 43 |

The LED uses the reverse-bent EA package. The placements match the existing VDD, GND, DIN and DOUT pads. The two front settings switches on each board use the [Alps Alpine SKQYACE010](https://tech.alpsalpine.com/j/products/detail/SKQYACE010/). The body measures 6.1 × 3.7 × 2.5 mm, the operating force is 0.98 N and travel is 0.25 mm. The two 2.0 × 1.0 mm lands have 6.0 mm center spacing. Exclude SWSL1, SWSL2, SWSR1 and SWSR2 from assembly placement exports. The Hirose model aligns to the signal row and both mounting tabs. The routed footprint numbers the signal row in the opposite direction to the LCSC footprint. Check pin 1 against the mating flex before assembly.

CL1–CL4 and CR1–CR4 are unpopulated touch-sensitivity options. The generic CSV exporter can still list these parts with the comment `DNP`. The solder jumpers are bare copper features. These positions have no supplier or 3D model assignment. Counts above are PCB placements and include alternative key positions.

The reusable socket footprint in `ChocV2-Socket-No-Third-Pin.epro2` has a 5.1 mm center hole and two 3.0 mm contact holes. The optional 1.5 × 2.0 mm third-pin slot is omitted on both PCBs. The left board retains stabilizer features at SWL19 and SWDL1. All right-board stabilizer openings have been removed. The right board has four touch contacts, TR1–TR4. TR2 sits on the opposite side of SWR24 from the socket body, matching the other touch-key pairs. All 43 right sockets mount on the underside.

![Underside of both boards, rendered from the bound LCSC meshes](lcsc-models-underside.jpg)

The underside view is an independent render using the linked meshes and PCB placement transforms.

Assembly class checked on 2026-12-07. The JLCPCB listing for C2890350 reported three units in overseas stock and zero available for presale.

Library device and model references come from the [JLCEDA](https://lceda.cn/) / [EasyEDA Official Library](https://easyeda.com/). The socket footprint license is in [LICENSE-footprint.txt](LICENSE-footprint.txt).
