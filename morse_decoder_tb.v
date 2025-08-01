/*
-- Verilog Testbench for Morse Code Decoder FSM
-- Team: VYARK
-- Module: morse_decoder_tb
*/

`timescale 1ns / 1ps

module morse_decoder_tb;

    reg clk, reset;
    reg morse_in, morse_valid, letter_gap;
    wire [6:0] ascii_out;
    wire out_valid;

    morse_decoder_fsm dut (
        .clk(clk),
        .reset(reset),
        .morse_in(morse_in),
        .morse_valid(morse_valid),
        .letter_gap(letter_gap),
        .ascii_out(ascii_out),
        .out_valid(out_valid)
    );

    // Clock generation
    initial begin
        clk = 0;
        forever #5 clk = ~clk;
    end

    // Test sequence
    initial begin
        reset = 1;
        morse_in = 0; morse_valid = 0; letter_gap = 0;
        #20 reset = 0;

        $display("--- Testing 'SOS' ---");
        // S (...)
        send_morse(0); // .
        send_morse(0); // .
        send_morse(0); // .
        end_letter();

        // O (---)
        send_morse(1); // -
        send_morse(1); // -
        send_morse(1); // -
        end_letter();

        // S (...)
        send_morse(0); // .
        send_morse(0); // .
        send_morse(0); // .
        end_letter();

        #50 $finish;
    end

    // Task to send a morse symbol
    task send_morse(input symbol);
        begin
            #10;
            morse_in = symbol;
            morse_valid = 1;
            #10;
            morse_valid = 0;
        end
    endtask

    // Task to signal end of a letter
    task end_letter;
        begin
            #10;
            letter_gap = 1;
            #10;
            letter_gap = 0;
        end
    endtask

    // Monitor output
    always @(posedge clk)
    begin
        if (out_valid)
            $display("Time: %0t | Decoded ASCII: %s", $time, ascii_out);
    end

endmodule
