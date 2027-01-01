// Testbench self-checking: membandingkan SEMUA keluaran core dengan golden
// model di SETIAP siklus clock, lalu melaporkan cakupan state dan transisi.
`timescale 1ns / 1ps
module tb_reaction_core;
    parameter int CLKS_PER_MS = 10;

    logic clk = 0, rst_n = 0, btn_start = 0, btn_react = 0;
    logic led_go, led_foul;
    logic [6:0] seg_h, seg_t, seg_o;

    reaction_core #(.CLKS_PER_MS(CLKS_PER_MS)) dut (
        .clk, .rst_n, .btn_start, .btn_react, .led_go, .led_foul,
        .seg_hundreds(seg_h), .seg_tens(seg_t), .seg_ones(seg_o)
    );

    always #10 clk = ~clk;                       // 50 MHz

    integer fs, fe, fm, r;
    integer t = 0;
    integer st, s_rst, s_start, s_react;         // stimulus berikutnya
    integer et, e_go, e_foul, e_h, e_t, e_o;     // harapan berikutnya
    integer mt;                                  // penanda skenario berikutnya
    reg [8*40-1:0] name;
    reg [8*4-1:0]  shown;
    logic [22:0] want = 'x, got;
    integer errors = 0, sc_errors = 0, n_pass = 0, n_fail = 0, checks = 0;

    // Cakupan FSM: seen[dari][ke]
    integer seen [0:4][0:4];
    integer i, j, prev = 0, missing = 0;

    task next_stim; begin
        r = $fscanf(fs, "%d %d %d %d", st, s_rst, s_start, s_react);
        if (r != 4) st = -1;
    end endtask
    task next_expect; begin
        r = $fscanf(fe, "%d %d %d %h %h %h", et, e_go, e_foul, e_h, e_t, e_o);
        if (r != 6) et = -1;
    end endtask
    task next_mark; begin
        r = $fscanf(fm, "%d %s %s", mt, name, shown);
        if (r != 3) mt = -1;
    end endtask
    task need(input integer a, input integer b, input [8*24-1:0] label); begin
        if (seen[a][b] == 0) missing = missing + 1;
        $display("  %-24s %0d kali%s", label, seen[a][b], seen[a][b] == 0 ? "  <-- BELUM" : "");
    end endtask

    initial begin
        for (i = 0; i < 5; i = i + 1) for (j = 0; j < 5; j = j + 1) seen[i][j] = 0;
        fs = $fopen("stim.txt", "r"); fe = $fopen("expect.txt", "r"); fm = $fopen("marks.txt", "r");
        if (fs == 0 || fe == 0 || fm == 0) begin
            $display("FAIL: jalankan golden_model.py dulu"); $finish;
        end
        next_stim; next_expect; next_mark;
        if ($test$plusargs("vcd")) begin
            $dumpfile("reaction.vcd"); $dumpvars(0, tb_reaction_core);
        end
        // Terapkan stimulus siklus 0 sebelum tepi clock pertama.
        while (st == 0) begin rst_n = s_rst[0]; btn_start = s_start[0]; btn_react = s_react[0]; next_stim; end

        while (mt != -1) begin
            @(negedge clk);
            t = t + 1;
            if (et == t) begin
                want = {e_go[0], e_foul[0], e_h[6:0], e_t[6:0], e_o[6:0]};
                next_expect;
            end
            got = {led_go, led_foul, seg_h, seg_t, seg_o};
            checks = checks + 1;
            if (got !== want) begin
                errors = errors + 1; sc_errors = sc_errors + 1;
                if (errors <= 10)
                    $display("BEDA siklus %0d: dut=%h model=%h state=%0d", t, got, want, dut.state);
            end
            if (rst_n) begin
                seen[prev][dut.state] = seen[prev][dut.state] + 1;
                prev = dut.state;
            end else prev = 0;
            if (mt == t) begin
                if (sc_errors == 0) n_pass = n_pass + 1; else n_fail = n_fail + 1;
                $display("%s  %0s  tampilan=%0s", sc_errors == 0 ? "PASS" : "FAIL", name, shown);
                sc_errors = 0;
                next_mark;
            end
            while (st == t) begin
                rst_n = s_rst[0]; btn_start = s_start[0]; btn_react = s_react[0]; next_stim;
            end
            if ($test$plusargs("vcd") && t > 60000) $dumpoff;
        end

        $display("Cakupan transisi FSM:");
        need(0, 1, "IDLE   -> WAIT");   need(1, 4, "WAIT   -> FOUL");
        need(1, 2, "WAIT   -> GO");     need(2, 3, "GO     -> RESULT");
        need(3, 1, "RESULT -> WAIT");   need(4, 1, "FOUL   -> WAIT");
        $display("Skenario: %0d PASS, %0d FAIL | siklus dibandingkan: %0d | beda: %0d | transisi belum tercakup: %0d",
                 n_pass, n_fail, checks, errors, missing);
        if (errors == 0 && n_fail == 0 && n_pass > 0 && missing == 0) $display("HASIL AKHIR: PASS");
        else                                                          $display("HASIL AKHIR: FAIL");
        $finish;
    end
endmodule
