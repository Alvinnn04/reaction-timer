// Uji wrapper Basys-3 lewat pin board: MMCM, reset, tombol, LED, dan 7-segment.
// Model MMCM sangat lambat, jadi setelah terkunci dan periodenya diperiksa,
// clock 50 MHz diberikan langsung oleh testbench.
// Nilai delay_ms dipendekkan sekali lewat force/release, karena jeda aslinya diuji di tb_clock_asli.
`timescale 1ns / 1ps
module tb_basys3_top;
    logic clk_100m = 0, btn_c = 0, btn_u = 0, btn_d = 1, dp;
    logic [15:0] led; logic [6:0] seg; logic [3:0] an;
    int gagal = 0;
    basys3_top dut (.*);
    logic jalan = 1, clk50 = 0;
    always #5 if (jalan) clk_100m = ~clk_100m;
    always #10 clk50 = ~clk50;

    task cek(input bit ok, input string s);
        $display("%s  %s", ok ? "PASS" : "FAIL", s); if (!ok) gagal++;
    endtask
    // Baca tampilan seperti mata melihatnya: kumpulkan tiap digit selama satu putaran penuh.
    logic [6:0] dig [0:3];
    task baca; begin
        dig = '{default: 7'h00};
        for (int i = 0; i < 54; i++) begin
            #100_000;
            for (int k = 0; k < 4; k++) if (!an[k]) dig[k] = ~seg;
        end
    end endtask

    realtime a, b;
    initial begin
        #2000 btn_d = 0;
        wait (dut.locked); @(posedge dut.clk) a = $realtime; @(posedge dut.clk) b = $realtime;
        cek(b - a > 19.99 && b - a < 20.01, $sformatf("MMCM menghasilkan periode %0.2f ns", b - a));
        force dut.locked = 1'b1; force dut.clk = clk50;
        force dut.u_mmcm.PWRDWN = 1'b1; force dut.u_mmcm.RST = 1'b1; jalan = 0;
        baca; cek({dig[3], dig[2], dig[1], dig[0]} == {7'h00, {3{7'h40}}} && led == 0 && dp, "tampil ---, LED padam");
        btn_c = 1; #11_000_000 btn_c = 0; #11_000_000;
        btn_u = 1; #1_000_000 cek(led == 16'hF000, "REACT saat menunggu: LED 15-12 menyala");
        baca; cek({dig[2], dig[1], dig[0]} == {7'h79, 7'h50, 7'h50}, "tampil Err");
        #5_000_000 btn_u = 0; #11_000_000;
        btn_c = 1; #1_000_000 force dut.u_core.delay_ms = 12'd20; #40 release dut.u_core.delay_ms; #11_000_000 btn_c = 0;
        wait (led == 16'h00FF); cek(1, "jeda habis: LED 7-0 menyala");
        #12_500_000 btn_u = 1; #1_000_000;
        baca; cek({dig[2], dig[1], dig[0]} == {7'h3F, 7'h06, 7'h5B} && led == 0, "REACT 12,5 ms setelah GO tampil 012");
        btn_d = 1; #1000 cek(led == 0, "reset ditekan"); btn_d = 0;
        baca; cek({dig[2], dig[1], dig[0]} == {3{7'h40}}, "setelah reset tampil ---");
        $display("HASIL AKHIR: %s", gagal ? "FAIL" : "PASS"); $finish;
    end
endmodule
