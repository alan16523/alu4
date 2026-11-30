# SPDX-FileCopyrightText: © 2026 Equipo UTCJ - IEEE Open Silicon Bootcamp 2026
# SPDX-License-Identifier: Apache-2.0
"""Tests for ALU-4. They only use the pins, so the same file runs on the RTL
and on the gate-level netlist."""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge, Timer

CLK_NS = 30_000
HEX = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07,
       0x7F, 0x6F, 0x77, 0x7C, 0x39, 0x5E, 0x79, 0x71]
LETTERS = {0x3E: "U", 0x78: "t", 0x39: "C", 0x1E: "J", 0x00: " "}
ADD, SUB, AND, OR, XOR, NOT, SHL, SHR = range(8)
NAME = 8
SLOT = 16384      # clock cycles per letter (half a second)


def model(a, b, op):
    """Reference ALU: returns (result, carry, overflow)."""
    sa, sb = a - 16 * (a >> 3), b - 16 * (b >> 3)      # signed values
    if op == ADD:
        return (a + b) & 15, (a + b) >> 4, int(not -8 <= sa + sb <= 7)
    if op == SUB:
        return (a - b) & 15, int(a < b), int(not -8 <= sa - sb <= 7)
    if op == AND:
        return a & b, 0, 0
    if op == OR:
        return a | b, 0, 0
    if op == XOR:
        return a ^ b, 0, 0
    if op == NOT:
        return ~a & 15, 0, 0
    if op == SHL:
        return (a << 1) & 15, a >> 3, 0
    return a >> 1, a & 1, 0


async def start(dut, ui=0, uio=0):
    cocotb.start_soon(Clock(dut.clk, CLK_NS, unit="ns", impl="gpi").start())
    dut.ena.value = 1
    dut.ui_in.value = ui
    dut.uio_in.value = uio
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 4)


async def clocks(dut, n):
    await Timer((n - 1) * CLK_NS + CLK_NS // 4, unit="ns")
    await RisingEdge(dut.clk)


async def compute(dut, a, b, op):
    """Apply the inputs and return (digit, dp, zero, carry, negative, overflow)."""
    dut.ui_in.value = (b << 4) | a
    dut.uio_in.value = op
    await ClockCycles(dut.clk, 3)
    uo, uio = int(dut.uo_out.value), int(dut.uio_out.value)
    assert uio & 0x0F == 0, "uio[3:0] are inputs and must read as 0 on uio_out"
    return (HEX.index(uo & 0x7F), uo >> 7,
            (uio >> 4) & 1, (uio >> 5) & 1, (uio >> 6) & 1, (uio >> 7) & 1)


@cocotb.test()
async def test_reset_state(dut):
    """After reset the display shows 0 and only the zero flag is set."""
    await start(dut)
    assert int(dut.uio_oe.value) == 0xF0
    assert int(dut.uo_out.value) == HEX[0]
    assert int(dut.uio_out.value) == 0x10


@cocotb.test()
async def test_every_input(dut):
    """All 2048 combinations of A, B and operation against the reference model."""
    await start(dut)
    for op in range(8):
        for b in range(16):
            for a in range(16):
                res, carry, ovf = model(a, b, op)
                want = (res, carry, int(res == 0), carry, res >> 3, ovf)
                got = await compute(dut, a, b, op)
                assert got == want, f"op {op}, A={a}, B={b}: got {got}, expected {want}"


@cocotb.test()
async def test_worked_examples(dut):
    """The cases used in the bootcamp: (digit, dp, zero, carry, negative, overflow)."""
    await start(dut)
    assert await compute(dut, 7, 9, ADD) == (0, 1, 1, 1, 0, 0)       # 7 + 9 = 16: 0, carry
    assert await compute(dut, 7, 1, ADD) == (8, 0, 0, 0, 1, 1)       # 7 + 1 = -8 signed: overflow
    assert await compute(dut, 3, 5, SUB) == (0xE, 1, 0, 1, 1, 0)     # 3 - 5 = -2: borrow
    assert await compute(dut, 5, 5, SUB) == (0, 0, 1, 0, 0, 0)
    assert await compute(dut, 0xC, 0xA, AND) == (8, 0, 0, 0, 1, 0)
    assert await compute(dut, 0xC, 0xA, OR) == (0xE, 0, 0, 0, 1, 0)
    assert await compute(dut, 0xC, 0xA, XOR) == (6, 0, 0, 0, 0, 0)
    assert await compute(dut, 0x5, 0x0, NOT) == (0xA, 0, 0, 0, 1, 0)
    assert await compute(dut, 0x9, 0x0, SHL) == (2, 1, 0, 1, 0, 0)
    assert await compute(dut, 0x9, 0x0, SHR) == (4, 1, 0, 1, 0, 0)


@cocotb.test()
async def test_name_mode(dut):
    """With NAME high the display spells U, t, C, J, one letter per half second."""
    await start(dut, ui=0xFF, uio=NAME | ADD)
    seen = []
    for slot in range(8):
        # first quarter of the slot: blank; rest of the slot: the letter
        await clocks(dut, 2000 if slot == 0 else SLOT - 8000)
        blank = int(dut.uo_out.value)
        await clocks(dut, 8000)
        letter = int(dut.uo_out.value)
        assert blank == 0x00, f"slot {slot}: expected a blank, got {blank:#04x}"
        assert letter in LETTERS and letter != 0, f"slot {slot}: unknown pattern {letter:#04x}"
        seen.append(LETTERS[letter])
    assert "".join(seen) == "UtCJUtCJ", f"display spelled {''.join(seen)}"
    # the ALU keeps working behind the name: 15 + 15 = 30 -> E, carry
    assert (int(dut.uio_out.value) >> 4) == 0b0110
    dut.uio_in.value = ADD
    await ClockCycles(dut.clk, 3)
    assert int(dut.uo_out.value) == 0x80 | HEX[0xE]
