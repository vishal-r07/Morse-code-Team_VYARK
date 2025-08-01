#include <IRremote.h>

// Define pins
#define IR_PIN 2
#define LED_PIN 13

// Morse code timing constants (in milliseconds)
const int DOT = 100;
const int DASH = 300;
const int LETTER_SPACE = 300;
const int WORD_SPACE = 700;

// Morse code dictionary
const char* morse[] = {
    ".-", "-...", "-.-.", "-..", ".", "..-.", "--.", "....", 
    "..", ".---", "-.-", ".-..", "--", "-.", "---", ".--.",
    "--.-", ".-.", "...", "-", "..-", "...-", ".--", "-..-",
    "-.--", "--.."
};

// State variables
bool isReceiving = false;
unsigned long lastChange = 0;
String currentCode = "";
String decodedMessage = "";

// IR receiver
IRrecv irrecv(IR_PIN);
decode_results results;

void setup() {
    Serial.begin(9600);
    pinMode(LED_PIN, OUTPUT);
    irrecv.enableIRIn();
    Serial.println("Morse Code Detector Ready!");
}

void loop() {
    if (irrecv.decode(&results)) {
        handleIRSignal();
        irrecv.resume();
    }
    
    // Process Morse code sequence
    if (isReceiving) {
        unsigned long now = millis();
        if (now - lastChange > WORD_SPACE) {
            processMorseCode();
            isReceiving = false;
        }
    }
}

void handleIRSignal() {
    // Check if it's a valid signal
    if (results.value == 0xFF00FF) {  // Example IR code for Morse signal
        unsigned long now = millis();
        
        if (!isReceiving) {
            isReceiving = true;
            lastChange = now;
            currentCode = "";
        }
        
        // Toggle LED for visual feedback
        digitalWrite(LED_PIN, !digitalRead(LED_PIN));
        
        // Add dot or dash based on timing
        if (now - lastChange > DASH) {
            currentCode += "-";
        } else {
            currentCode += ".";
        }
        
        lastChange = now;
    }
}

void processMorseCode() {
    // Add space if we have a valid code
    if (currentCode.length() > 0) {
        decodedMessage += " ";
    }
    
    // Try to decode the Morse code
    for (int i = 0; i < 26; i++) {
        if (currentCode == morse[i]) {
            decodedMessage += char('A' + i);
            break;
        }
    }
    
    // Send decoded message to PC
    if (decodedMessage.length() > 0) {
        Serial.println(decodedMessage);
        decodedMessage = "";
    }
}
