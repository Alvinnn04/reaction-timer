// Uji core dengan nilai hardware, CLKS_PER_MS = 50_000, tanpa jalan pintas:
// satu putaran penuh dengan jeda acak asli dan REACT 215 ms setelah GO.
`timescale 1ns / 1ps
module tb_clock_asli;
    localparam int N = 50_000;
    logic clk = 0, rst_n = 0, btn_start = 0, btn_react = 0, led_go, led_foul;
    logic [6:0] sh, st, so;
    longint cyc = 0, t_wait, t_go, want;
    int gagal = 0;
    reaction_core dut (.clk, .rst_n, .btn_start, .btn_react, .led_go, .led_foul,
                       .seg_hundreds(sh), .seg_tens(st), .seg_ones(so));
    always #10 clk = ~clk;
    always @(posedge clk) cyc <= cyc + 1;

    function automatic logic [15:0] maju(input logic [15:0] q);
        return {q[14:0], q[15] ^ q[13] ^ q[12] ^ q[10]};
    endfunction
    task cek(input bit ok, input string s);
        $display("%s  %s", ok ? "PASS" : "FAIL", s); if (!ok) gagal++;
    endtask

    logic [15:0] nanti;
    initial begin
        repeat (5) @(negedge clk); rst_n = 1;
        repeat (5) @(negedge clk);
        cek({sh, st, so} == {3{7'h40}}, "setelah reset tampil ---");
        // Tekan START saat LFSR akan memberi jeda pendek, supaya simulasi singkat.
        do begin @(negedge clk); nanti = maju(maju(dut.u_lfsr.q)); end while (nanti[10:0] > 20);
        btn_start = 1;
        @(posedge dut.begin_wait); #1 want = 2000 + dut.rnd;
        @(posedge clk); #1 t_wait = cyc;
        repeat (30 * N) @(negedge clk); btn_start = 0;
        @(posedge dut.begin_go); @(posedge clk); #1 t_go = cyc;
        cek(t_go - t_wait == want * N + 1,
            $sformatf("jeda %0d ms = %0d siklus", want, t_go - t_wait));
        // react_p aktif tepat 215 ms + 100 siklus setelah GO (2 tepi sinkronisasi).
        while (cyc < t_go + 215 * N + 98) @(negedge clk);
        btn_react = 1;
        repeat (10) @(negedge clk);
        cek({sh, st, so} == {7'h5B, 7'h06, 7'h6D} && !led_go, "REACT pada 215 ms tampil 215");
        $display("HASIL AKHIR: %s", gagal ? "FAIL" : "PASS"); $finish;
    end
endmodule
