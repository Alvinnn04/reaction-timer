// Pembagi clock: satu pulsa 'tick' setiap CLKS_PER_MS siklus.
// 'clr' menyejajarkan ulang fase, sehingga pengukuran mulai tepat dari nol.
module tick_gen #(
    parameter int CLKS_PER_MS = 50_000
) (
    input  logic clk,
    input  logic rst_n,
    input  logic clr,
    output logic tick
);
    localparam int W = $clog2(CLKS_PER_MS);
    localparam logic [W-1:0] LAST = W'(CLKS_PER_MS - 1);

    logic [W-1:0] cnt;

    assign tick = (cnt == LAST);

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n)           cnt <= '0;
        else if (clr || tick) cnt <= '0;
        else                  cnt <= cnt + 1'b1;
    end
endmodule
