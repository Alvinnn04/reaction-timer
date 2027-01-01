// Penghitung desimal 3 digit (000-999), berhenti di 999.
module bcd_counter3 (
    input  logic       clk,
    input  logic       rst_n,
    input  logic       clr,
    input  logic       en,
    output logic [3:0] ones,
    output logic [3:0] tens,
    output logic [3:0] hundreds,
    output logic       at_max
);
    assign at_max = (ones == 4'd9) && (tens == 4'd9) && (hundreds == 4'd9);

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            ones     <= 4'd0;
            tens     <= 4'd0;
            hundreds <= 4'd0;
        end else if (clr) begin
            ones     <= 4'd0;
            tens     <= 4'd0;
            hundreds <= 4'd0;
        end else if (en && !at_max) begin
            if (ones != 4'd9) begin
                ones <= ones + 4'd1;
            end else begin
                ones <= 4'd0;
                if (tens != 4'd9) begin
                    tens <= tens + 4'd1;
                end else begin
                    tens     <= 4'd0;
                    hundreds <= hundreds + 4'd1;
                end
            end
        end
    end
endmodule
