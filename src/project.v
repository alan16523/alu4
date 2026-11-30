/*
 * Copyright (c) 2026 Equipo UTCJ - IEEE Open Silicon Bootcamp 2026
 * SPDX-License-Identifier: Apache-2.0
 *
 * ALU-4: the bootcamp exercise, finished. A 4-bit arithmetic-logic unit that
 * shows its result as a hexadecimal digit on the 7-segment display, with the
 * four classic flags. A second mode spells the name of the school.
 */

`default_nettype none

module tt_um_alan16523_alu4 (
    input  wire [7:0] ui_in,    // [3:0] A, [7:4] B
    output wire [7:0] uo_out,   // [6:0] 7-segment a..g, [7] dp = carry / borrow
    input  wire [7:0] uio_in,   // [2:0] operation, [3] name mode
    output wire [7:0] uio_out,  // [4] zero [5] carry [6] negative [7] overflow
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,      // 32768 Hz
    input  wire       rst_n
);

  // ---------------------------------------------------------------- reset
  reg [1:0] rst_sync;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) rst_sync <= 2'b00;
    else        rst_sync <= {rst_sync[0], 1'b1};
  wire rstn = rst_sync[1];

  // ------------------------------------------------------------------ ALU
  wire [3:0] a  = ui_in[3:0];
  wire [3:0] b  = ui_in[7:4];
  wire [2:0] op = uio_in[2:0];

  reg [4:0] r;                  // {carry, result}
  reg       v;                  // signed overflow
  always @(*) begin
    v = 1'b0;
    case (op)
      3'd0: begin                                   // A + B
        r = {1'b0, a} + {1'b0, b};
        v = (a[3] == b[3]) & (r[3] != a[3]);
      end
      3'd1: begin                                   // A - B, carry = borrow
        r = {1'b0, a} - {1'b0, b};
        v = (a[3] != b[3]) & (r[3] != a[3]);
      end
      3'd2:    r = {1'b0, a & b};
      3'd3:    r = {1'b0, a | b};
      3'd4:    r = {1'b0, a ^ b};
      3'd5:    r = {1'b0, ~a};
      3'd6:    r = {a, 1'b0};                       // A << 1, carry = bit shifted out
      default: r = {a[0], 1'b0, a[3:1]};            // A >> 1, carry = bit shifted out
    endcase
  end

  // One register stage: the inputs are switches and the outputs are stable
  // for a whole clock cycle.
  reg [3:0] res_q;
  reg       c_q, v_q, name_q;
  always @(posedge clk or negedge rstn)
    if (!rstn) begin
      res_q <= 4'd0; c_q <= 1'b0; v_q <= 1'b0; name_q <= 1'b0;
    end else begin
      res_q <= r[3:0]; c_q <= r[4]; v_q <= v; name_q <= uio_in[3];
    end

  // ------------------------------------------------------------ name mode
  // One letter every half second, with a short blank before each one.
  reg [15:0] cnt;
  always @(posedge clk or negedge rstn)
    if (!rstn) cnt <= 16'd0;
    else       cnt <= cnt + 16'd1;
  wire gap = (cnt[13:12] == 2'b00);

  reg [6:0] letter;
  always @(*)
    case (cnt[15:14])
      2'd0:    letter = 7'h3E;   // U
      2'd1:    letter = 7'h78;   // t
      2'd2:    letter = 7'h39;   // C
      default: letter = 7'h1E;   // J
    endcase

  // -------------------------------------------------------------- display
  reg [6:0] hex;
  always @(*)
    case (res_q)
      4'h0: hex = 7'h3F;
      4'h1: hex = 7'h06;
      4'h2: hex = 7'h5B;
      4'h3: hex = 7'h4F;
      4'h4: hex = 7'h66;
      4'h5: hex = 7'h6D;
      4'h6: hex = 7'h7D;
      4'h7: hex = 7'h07;
      4'h8: hex = 7'h7F;
      4'h9: hex = 7'h6F;
      4'hA: hex = 7'h77;
      4'hB: hex = 7'h7C;
      4'hC: hex = 7'h39;
      4'hD: hex = 7'h5E;
      4'hE: hex = 7'h79;
      default: hex = 7'h71;
    endcase

  assign uo_out  = name_q ? {1'b0, gap ? 7'h00 : letter} : {c_q, hex};
  assign uio_out = {v_q, res_q[3], c_q, res_q == 4'd0, 4'b0000};
  assign uio_oe  = 8'b1111_0000;

  wire _unused = &{ena, uio_in[7:4], 1'b0};

endmodule
