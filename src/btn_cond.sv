// Pengondisi tombol: sinkronisasi 2 flip-flop, lalu "tepi pertama + kunci".
// Tepi pertama langsung diterima (latensi hanya beberapa siklus, bukan
// belasan ms), kemudian pantulan diabaikan selama LOCK_MS tick.
module btn_cond #(
    parameter int LOCK_MS = 10
) (
    input  logic clk,
    input  logic rst_n,
    input  logic tick,     // pulsa 1 ms
    input  logic btn,      // asinkron, aktif tinggi
    output logic press     // pulsa 1 siklus saat tombol ditekan
);
    localparam int W = $clog2(LOCK_MS + 1);

    logic [1:0]   sync;
    logic         level;
    logic [W-1:0] lock;
    logic         accept;

    assign accept = (sync[1] != level) && (lock == '0);
    assign press  = accept && sync[1];

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            sync  <= '0;
            level <= 1'b0;
            lock  <= '0;
        end else begin
            sync <= {sync[0], btn};
            if (accept) begin
                level <= sync[1];
                lock  <= W'(LOCK_MS);
            end else if (tick && lock != '0) begin
                lock <= lock - 1'b1;
            end
        end
    end
endmodule
