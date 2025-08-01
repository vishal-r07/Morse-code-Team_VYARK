/*
-- Verilog FSM for Morse Code Decoder
-- Team: VYARK
-- Module: morse_decoder_fsm
-- Decodes dot/dash sequences into 7-bit ASCII characters.
*/

module morse_decoder_fsm(
    input clk,
    input reset,
    input morse_in,      // 0 for dot, 1 for dash
    input morse_valid,   // Pulse to indicate a new dot/dash is available
    input letter_gap,    // Pulse to indicate the end of a letter
    output reg [6:0] ascii_out, // 7-bit ASCII output
    output reg out_valid      // Pulse to indicate ascii_out is valid
);

// FSM States - Representing the Morse code tree
localparam IDLE = 0;
// Level 1
localparam S_E = 1;  // .
localparam S_T = 2;  // -
// Level 2
localparam S_I = 3;  // ..
localparam S_A = 4;  // .-
localparam S_N = 5;  // -.
localparam S_M = 6;  // --
// Level 3 (Sample)
localparam S_S = 7;  // ...
localparam S_U = 8;  // ..-
localparam S_R = 9;  // .-.
localparam S_W = 10; // .--
localparam S_D = 11; // -..
localparam S_K = 12; // -.- 
localparam S_G = 13; // --.
localparam S_O = 14; // ---

reg [3:0] state, next_state;

// State transition logic
always @(posedge clk or posedge reset) begin
    if (reset)
        state <= IDLE;
    else
        state <= next_state;
end

// Next state and output logic
always @(*) begin
    next_state = state; // Default to stay in current state
    ascii_out = 7'h00;  // Default output
    out_valid = 0;

    if (letter_gap) begin
        next_state = IDLE;
        case(state)
            S_E: ascii_out = "E";
            S_T: ascii_out = "T";
            S_I: ascii_out = "I";
            S_A: ascii_out = "A";
            S_N: ascii_out = "N";
            S_M: ascii_out = "M";
            S_S: ascii_out = "S";
            S_O: ascii_out = "O";
            // Add other letters here
            default: ascii_out = "?"; // Unknown sequence
        endcase
        if (state != IDLE) out_valid = 1;
    end
    else if (morse_valid) begin
        out_valid = 0;
        case(state)
            IDLE: next_state = morse_in ? S_T : S_E;
            S_E:  next_state = morse_in ? S_A : S_I;
            S_T:  next_state = morse_in ? S_M : S_N;
            S_I:  next_state = morse_in ? S_U : S_S;
            S_M:  next_state = morse_in ? S_O : S_G;
            // Add other transitions here
            default: next_state = IDLE; // Invalid state, reset
        endcase
    end
end

endmodule
