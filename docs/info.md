<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

This is the first chip of a team of beginners from Ciudad Juárez, Mexico: the 4-bit ALU exercise of the
IEEE Open Silicon Bootcamp 2026, finished and tested. `A` and `B` are two 4-bit numbers on the input
switches, `OP` selects one of eight operations, and the result is shown as a hexadecimal digit on the
7-segment display.

| `OP` | Operation | Carry flag |
|---|---|---|
| 0 | `A + B` | carry out of bit 3 |
| 1 | `A - B` | borrow (1 when `A < B`) |
| 2 | `A AND B` | 0 |
| 3 | `A OR B` | 0 |
| 4 | `A XOR B` | 0 |
| 5 | `NOT A` | 0 |
| 6 | `A << 1` | the bit shifted out, `A[3]` |
| 7 | `A >> 1` | the bit shifted out, `A[0]` |

Flags on the `uio` pins: `ZERO` (the result is 0), `CARRY` (also on the decimal point), `NEGATIVE` (bit 3
of the result) and `OVERFLOW` (the signed result of `A + B` or `A - B` does not fit in 4 bits).

The inputs go through one register, so the outputs change one clock cycle after the switches.

With `NAME` high the display spells `U`, `t`, `C`, `J`, one letter every half second, for Universidad
Tecnológica de Ciudad Juárez. The flags keep showing the ALU result.

## How to test

Clock: 32768 Hz. `uio[3:0]` are inputs, `uio[7:4]` are outputs.

Set `A` on `ui_in[3:0]`, `B` on `ui_in[7:4]` and the operation on `uio_in[2:0]`:

| `A` | `B` | `OP` | Display | Decimal point | Flags set |
|---|---|---|---|---|---|
| 7 | 9 | 0 (add) | `0` | on | zero, carry |
| 7 | 1 | 0 (add) | `8` | off | negative, overflow |
| 3 | 5 | 1 (subtract) | `E` | on | carry, negative |
| 12 | 10 | 2 (and) | `8` | off | negative |
| 12 | 10 | 4 (xor) | `6` | off | none |
| 9 | any | 6 (shift left) | `2` | on | carry |

```python
from ttboard.demoboard import DemoBoard
tt = DemoBoard.get()
tt.shuttle.tt_um_alan16523_alu4.enable()
tt.clock_project_PWM(32768)
tt.uio_oe_pico.value = 0b00001111      # the board drives uio[3:0]
tt.reset_project(True); tt.reset_project(False)
tt.ui_in.value = (9 << 4) | 7          # B = 9, A = 7
tt.uio_in.value = 0                    # add: display 0, decimal point on
tt.uio_in.value = 0b1000               # NAME: the display spells UtCJ
```

To set `ui_in` with the DIP switches, put the demo board in manual-input mode first.

The cocotb tests in `test/` check all 2048 combinations of `A`, `B` and `OP` against a Python model.

## External hardware

None: the switches and the 7-segment display of the demo board are enough.
