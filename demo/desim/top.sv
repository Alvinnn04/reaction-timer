// Wrapper gaya DE1-SoC untuk DESim. Core tidak diubah.
// KEY aktif rendah: KEY0 = RESET, KEY1 = START, KEY2 = REACT.
module top #(
    parameter int CLKS_PER_MS = 50_000
) (
    input  logic       CLOCK_50,
    input  logic [3:0] KEY,
    output logic [9:0] LEDR,
    output logic [6:0] HEX0, HEX1, HEX2, HEX3, HEX4, HEX5
);
    logic [1:0] rst_sync;
    logic       rst_n, led_go, led_foul;
    logic [6:0] seg_h, seg_t, seg_o;

    // Reset masuk asinkron, lepas sinkron.
    always_ff @(posedge CLOCK_50 or negedge KEY[0]) begin
        if (!KEY[0]) rst_sync <= 2'b00;
        else         rst_sync <= {rst_sync[0], 1'b1};
    end
    assign rst_n = rst_sync[1];

    reaction_core #(.CLKS_PER_MS(CLKS_PER_MS)) u_core (
        .clk(CLOCK_50), .rst_n,
        .btn_start(~KEY[1]), .btn_react(~KEY[2]),
        .led_go, .led_foul,
        .seg_hundreds(seg_h), .seg_tens(seg_t), .seg_ones(seg_o)
    );

    assign LEDR = {{2{led_foul}}, {8{led_go}}};
    assign HEX2 = ~seg_h;               // 7-segment DE1-SoC aktif rendah
    assign HEX1 = ~seg_t;
    assign HEX0 = ~seg_o;
    assign {HEX5, HEX4, HEX3} = '1;     // padam
endmodule
