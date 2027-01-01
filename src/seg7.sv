// Dekoder 7-segment, aktif tinggi, urutan bit {g,f,e,d,c,b,a}.
// Kode 0-9 = angka, A = '-', B = 'E', C = 'r', lainnya = padam.
module seg7 (
    input  logic [3:0] code,
    output logic [6:0] seg
);
    always_comb begin
        case (code)
            4'h0:    seg = 7'h3F;
            4'h1:    seg = 7'h06;
            4'h2:    seg = 7'h5B;
            4'h3:    seg = 7'h4F;
            4'h4:    seg = 7'h66;
            4'h5:    seg = 7'h6D;
            4'h6:    seg = 7'h7D;
            4'h7:    seg = 7'h07;
            4'h8:    seg = 7'h7F;
            4'h9:    seg = 7'h6F;
            4'hA:    seg = 7'h40;
            4'hB:    seg = 7'h79;
            4'hC:    seg = 7'h50;
            default: seg = 7'h00;
        endcase
    end
endmodule
