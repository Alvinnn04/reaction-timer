// Menghubungkan top ke tampilan DESim lewat DPI (dpi/desim_dpi.c).
// 1 ms alat = CLKS_PER_MS clock simulasi = 1 ms waktu nyata.
`timescale 1ns / 1ns
module tb;
    localparam int CLKS_PER_MS = 50;

    import "DPI-C" function int desim_open();
    import "DPI-C" function int desim_sync(input int ms, input int led,
                                           input int hex_hi, input int hex_lo,
                                           output int key);
    import "DPI-C" function void desim_close();

    logic       CLOCK_50 = 1'b0;
    logic [3:0] KEY = 4'b1110;          // mulai dalam keadaan reset
    logic [9:0] LEDR;
    logic [6:0] HEX0, HEX1, HEX2, HEX3, HEX4, HEX5;

    top #(.CLKS_PER_MS(CLKS_PER_MS)) DUT (.*);

    always #10 CLOCK_50 = ~CLOCK_50;

    initial begin
        int ms, key;
        repeat (5) @(negedge CLOCK_50);
        KEY = 4'b1111;
        if (desim_open() == 0) $finish;
        else begin
            ms = 0;
            forever begin
                repeat (CLKS_PER_MS) @(negedge CLOCK_50);
                ms++;
                if (desim_sync(ms, int'(LEDR),
                               int'({1'b0, HEX0, 1'b0, HEX1, 1'b0, HEX2}),
                               int'({1'b0, HEX3, 1'b0, HEX4, 1'b0, HEX5}), key) == 0)
                    break;
                KEY = key[3:0];
            end
            desim_close();
            $finish;
        end
    end
endmodule
