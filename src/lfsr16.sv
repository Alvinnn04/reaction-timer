// LFSR Fibonacci 16-bit, x^16 + x^14 + x^13 + x^11 + 1 (periode 65535).
// Berputar terus setiap clock; saat tombol ditekan manusia menentukan nilai
// yang terambil, sehingga jeda tidak dapat ditebak pemain.
module lfsr16 (
    input  logic        clk,
    input  logic        rst_n,
    output logic [10:0] rnd
);
    localparam logic [15:0] SEED = 16'hACE1;

    logic [15:0] q;

    assign rnd = q[10:0];

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) q <= SEED;
        else        q <= {q[14:0], q[15] ^ q[13] ^ q[12] ^ q[10]};
    end
endmodule
