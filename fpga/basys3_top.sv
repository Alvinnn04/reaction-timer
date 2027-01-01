// Wrapper Basys-3 (Artix-7). Semua hal khusus vendor/board ada di sini:
// MMCM + BUFG, sinkronisasi reset, dan multipleks 7-segment.
module basys3_top (
    input  logic        clk_100m,
    input  logic        btn_c,      // START
    input  logic        btn_u,      // REACT
    input  logic        btn_d,      // RESET
    output logic [15:0] led,
    output logic [6:0]  seg,        // aktif rendah, {g..a}
    output logic        dp,
    output logic [3:0]  an          // aktif rendah
);
    logic clk_fb, clk_unbuf, clk, locked;

    // 100 MHz x 10 / 20 = 50 MHz, sama dengan target clock ASIC.
    MMCME2_BASE #(
        .CLKIN1_PERIOD(10.0), .CLKFBOUT_MULT_F(10.0), .CLKOUT0_DIVIDE_F(20.0)
    ) u_mmcm (
        .CLKIN1(clk_100m), .CLKFBIN(clk_fb), .CLKFBOUT(clk_fb), .CLKOUT0(clk_unbuf),
        .LOCKED(locked), .PWRDWN(1'b0), .RST(1'b0),
        .CLKFBOUTB(), .CLKOUT0B(), .CLKOUT1(), .CLKOUT1B(), .CLKOUT2(), .CLKOUT2B(),
        .CLKOUT3(), .CLKOUT3B(), .CLKOUT4(), .CLKOUT5(), .CLKOUT6()
    );
    BUFG u_bufg (.I(clk_unbuf), .O(clk));

    // Reset aktif seketika, dilepas sinkron terhadap clock.
    logic       rst_req_n;
    logic [1:0] rst_sync;
    assign rst_req_n = locked && !btn_d;
    always_ff @(posedge clk or negedge rst_req_n) begin
        if (!rst_req_n) rst_sync <= 2'b00;
        else            rst_sync <= {rst_sync[0], 1'b1};
    end

    logic       go, foul;
    logic [6:0] seg_h, seg_t, seg_o;

    (* keep_hierarchy = "yes" *)
    reaction_core #(.CLKS_PER_MS(50_000)) u_core (
        .clk, .rst_n(rst_sync[1]), .btn_start(btn_c), .btn_react(btn_u),
        .led_go(go), .led_foul(foul),
        .seg_hundreds(seg_h), .seg_tens(seg_t), .seg_ones(seg_o)
    );

    assign led = {{4{foul}}, 4'b0000, {8{go}}};
    assign dp  = 1'b1;

    // Tiap digit menyala 1,3 ms; digit paling kiri selalu padam.
    logic [17:0] refresh;
    always_ff @(posedge clk or negedge rst_sync[1]) begin
        if (!rst_sync[1]) refresh <= '0;
        else              refresh <= refresh + 1'b1;
    end
    always_comb begin
        case (refresh[17:16])
            2'd0:    begin an = 4'b1110; seg = ~seg_o; end
            2'd1:    begin an = 4'b1101; seg = ~seg_t; end
            2'd2:    begin an = 4'b1011; seg = ~seg_h; end
            default: begin an = 4'b1111; seg = 7'h7F;  end
        endcase
    end
endmodule
