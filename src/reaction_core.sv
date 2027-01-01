// Pengukur waktu reaksi: core portabel, tanpa primitif vendor.
// Tampilan: IDLE "---", WAIT/GO padam, RESULT waktu (ms), FOUL "Err".
module reaction_core #(
    parameter int CLKS_PER_MS = 50_000,   // 50 MHz
    parameter int LOCK_MS     = 10
) (
    input  logic       clk,
    input  logic       rst_n,
    input  logic       btn_start,
    input  logic       btn_react,
    output logic       led_go,
    output logic       led_foul,
    output logic [6:0] seg_hundreds,
    output logic [6:0] seg_tens,
    output logic [6:0] seg_ones
);
    typedef enum logic [2:0] {
        S_IDLE   = 3'd0,
        S_WAIT   = 3'd1,
        S_GO     = 3'd2,
        S_RESULT = 3'd3,
        S_FOUL   = 3'd4
    } state_e;

    localparam logic [11:0] DELAY_MIN_MS = 12'd2000;

    state_e      state, next_state;
    logic        tick, start_p, react_p;
    logic        begin_wait, begin_go, count_en, at_max;
    logic [10:0] rnd;
    logic [11:0] delay_ms;
    logic [3:0]  ones, tens, hundreds;
    logic [11:0] codes;
    logic [6:0]  seg_h, seg_t, seg_o;

    // ---------------- Datapath ----------------
    tick_gen #(.CLKS_PER_MS(CLKS_PER_MS)) u_tick (
        .clk, .rst_n, .clr(begin_wait || begin_go), .tick
    );
    btn_cond #(.LOCK_MS(LOCK_MS)) u_start (
        .clk, .rst_n, .tick, .btn(btn_start), .press(start_p)
    );
    btn_cond #(.LOCK_MS(LOCK_MS)) u_react (
        .clk, .rst_n, .tick, .btn(btn_react), .press(react_p)
    );
    lfsr16 u_lfsr (.clk, .rst_n, .rnd);

    // Jeda acak 2000-4047 ms, dihitung mundur per milidetik.
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n)                       delay_ms <= '0;
        else if (begin_wait)              delay_ms <= DELAY_MIN_MS + {1'b0, rnd};
        else if (tick && delay_ms != '0)  delay_ms <= delay_ms - 12'd1;
    end

    bcd_counter3 u_bcd (
        .clk, .rst_n, .clr(begin_go), .en(count_en),
        .ones, .tens, .hundreds, .at_max
    );

    // ---------------- Control path (FSM) ----------------
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) state <= S_IDLE;
        else        state <= next_state;
    end

    always_comb begin
        next_state = state;
        case (state)
            S_IDLE:   if (start_p)             next_state = S_WAIT;
            S_WAIT:   if (react_p)             next_state = S_FOUL;
                      else if (delay_ms == '0) next_state = S_GO;
            S_GO:     if (react_p || at_max)   next_state = S_RESULT;
            S_RESULT: if (start_p)             next_state = S_WAIT;
            S_FOUL:   if (start_p)             next_state = S_WAIT;
            default:                           next_state = S_IDLE;
        endcase
    end

    assign begin_wait = (state != S_WAIT) && (next_state == S_WAIT);
    assign begin_go   = (state == S_WAIT) && (next_state == S_GO);
    assign count_en   = (state == S_GO) && tick && !react_p;

    // ---------------- Tampilan ----------------
    always_comb begin
        case (state)
            S_IDLE:   codes = 12'hAAA;
            S_RESULT: codes = {hundreds, tens, ones};
            S_FOUL:   codes = 12'hBCC;
            default:  codes = 12'hFFF;
        endcase
    end

    seg7 u_seg_h (.code(codes[11:8]), .seg(seg_h));
    seg7 u_seg_t (.code(codes[7:4]),  .seg(seg_t));
    seg7 u_seg_o (.code(codes[3:0]),  .seg(seg_o));

    // Semua keluaran diregister supaya bebas glitch.
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            led_go       <= 1'b0;
            led_foul     <= 1'b0;
            seg_hundreds <= '0;
            seg_tens     <= '0;
            seg_ones     <= '0;
        end else begin
            led_go       <= (state == S_GO);
            led_foul     <= (state == S_FOUL);
            seg_hundreds <= seg_h;
            seg_tens     <= seg_t;
            seg_ones     <= seg_o;
        end
    end
endmodule
