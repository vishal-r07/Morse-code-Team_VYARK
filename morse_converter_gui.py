import customtkinter as ctk
import serial
import serial.tools.list_ports
import threading
import time
import numpy as np
from sklearn.cluster import KMeans
from collections import deque
from calibration_window import CalibrationWindow

# --- Morse Code Definitions ---
MORSE_CODE_DICT = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
    'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
    'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
    'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..', '1': '.----', '2': '..---', '3': '...--',
    '4': '....-', '5': '.....', '6': '-....', '7': '--...', '8': '---..',
    '9': '----.', '0': '-----', ',': '--..--', '.': '.-.-.-', '?': '..--..',
    '/': '-..-.', '-': '-....-', '(': '-.--.', ')': '-.--.-', '_': '..--.-'
}
REVERSE_MORSE_CODE_DICT = {v: k for k, v in MORSE_CODE_DICT.items()}

class MorseInterpreter:
    def __init__(self):
        self.UNIT = 150  # Default unit time in ms
        self.set_timing(self.UNIT)
        self.current_morse = ""
        self.last_signal_time = time.time()

    def set_timing(self, unit_ms):
        self.UNIT = unit_ms
        self.DASH_THRESHOLD = self.UNIT * 2.5  # Signals longer than this are dashes
        # Set fixed, long gaps as requested by the user for a slower, more deliberate pacing.
        self.LETTER_GAP_MIN = 5000  # 5-second gap for letters
        self.WORD_GAP_MIN = 7000    # 7-second gap for words
        self.SENTENCE_GAP_MIN = 9000 # 9-second gap for sentences
        print(f"[TIMING] New Unit: {self.UNIT:.2f}ms, Dash Threshold: {self.DASH_THRESHOLD:.2f}ms")

    def process_timing(self, state, duration):
        self.last_signal_time = time.time()
        if state == 'H':  # High signal represents a dot or dash
            if duration < self.DASH_THRESHOLD:
                self.current_morse += "."
                return "."
            else: # Anything longer is a dash
                self.current_morse += "-"
                return "-"
        return None

    def check_timeout(self):
        time_since_last = (time.time() - self.last_signal_time) * 1000
        if not self.current_morse:
            return None

        char = None
        if self.SENTENCE_GAP_MIN < time_since_last:
            char = REVERSE_MORSE_CODE_DICT.get(self.current_morse, "?") + ". "
            self.current_morse = ""
        elif self.WORD_GAP_MIN < time_since_last:
            char = REVERSE_MORSE_CODE_DICT.get(self.current_morse, "?")
            self.current_morse = ""
        elif self.LETTER_GAP_MIN < time_since_last:
            char = REVERSE_MORSE_CODE_DICT.get(self.current_morse, "?")
            self.current_morse = ""
        return char



def find_arduino_port():
    """Robustly find the COM port that the Arduino is connected to."""
    print("--- Searching for Arduino Port ---")
    ports = serial.tools.list_ports.comports()
    print("[DEBUG] Available COM ports:")
    for p in ports:
        print(f"  {p.device}: {p.description} | HWID: {p.hwid}")
    
    # --- Primary Method: Find by description ---
    # The Arduino Uno often shows up as 'USB Serial Device'. Prioritize this.
    for port in ports:
        if 'usb serial' in port.description.lower():
            print(f"SUCCESS: Found Arduino on {port.device} by description.")
            return port.device
            
    # --- Fallback Method: Find by HWID for official Arduinos ---
    for port in ports:
        if 'vid:pid' in port.hwid.lower() and '2341' in port.hwid.lower():
            print(f"SUCCESS: Found Arduino on {port.device} by HWID.")
            return port.device

    print("--- Search Complete: No definitive Arduino found. Will try to connect to first available port. ---")
    return ports[0].device if ports else None

class MorseApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("VYARK - Real-Time Morse Code Translator")
        self.geometry("800x600")
        ctk.set_appearance_mode("dark")
        
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.textbox = ctk.CTkTextbox(self, font=("Helvetica", 24), wrap="word")
        self.textbox.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        self.indicator = ctk.CTkFrame(self, width=20, height=20, fg_color="grey", corner_radius=10)
        self.indicator.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        
        self.status_label = ctk.CTkLabel(self, text="Status: Searching... | Speed: Default (150ms)", anchor="w")
        self.status_label.grid(row=2, column=0, columnspan=2, padx=10, pady=5, sticky="ew")

        self.clear_button = ctk.CTkButton(self, text="Clear", command=self.clear_text)
        self.clear_button.grid(row=1, column=0, padx=(10, 0), pady=5, sticky="w")

        self.calibrate_button = ctk.CTkButton(self, text="Settings & Calibration", command=self.open_calibration_window)
        self.calibrate_button.grid(row=1, column=0, padx=(0, 10), pady=5, sticky="e")

        # --- Sentence Framing Panel ---
        self.word_frame = ctk.CTkFrame(self)
        self.word_frame.grid(row=0, column=1, rowspan=3, padx=10, pady=10, sticky="nsew")
        self.word_frame.grid_columnconfigure(0, weight=1)

        self.word_label = ctk.CTkLabel(self.word_frame, text="Quick Words", font=("Helvetica", 16, "bold"))
        self.word_label.grid(row=0, column=0, padx=10, pady=10)

        common_words = ["THE", "AND", "A", "IS", "HELLO", "GOODBYE", "YES", "NO"]
        for i, word in enumerate(common_words):
            button = ctk.CTkButton(self.word_frame, text=word, command=lambda w=word: self.insert_word(w))
            button.grid(row=i+1, column=0, padx=10, pady=5, sticky="ew")

        self.ser = None
        self.interpreter = MorseInterpreter()
        self.running = True

        # --- Calibration State ---
        self.calibration_window = None
        self.calibration_state = "none"  # "none", "dot", "dash"

        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.serial_thread = threading.Thread(target=self.read_serial, daemon=True)
        self.serial_thread.start()

    def clear_text(self):
        self.textbox.delete("1.0", "end")

    def insert_word(self, word):
        self.textbox.insert("end", f" {word.upper()} ")

    def open_calibration_window(self):
        if self.calibration_window is None or not self.calibration_window.winfo_exists():
            self.calibration_window = CalibrationWindow(self)
        else:
            self.calibration_window.focus() # If it exists, bring it to the front

    def set_calibration_mode(self, mode, window_instance):
        self.calibration_state = mode
        if mode == "none":
            self.calibration_window = None

    def update_text_display(self, text, is_signal):
        if is_signal:
            self.indicator.configure(fg_color="yellow")
            self.after(100, lambda: self.indicator.configure(fg_color="grey"))
        if text:
            # If it's a translated character (not a raw signal), add a newline.
            # Otherwise, just append it to the current line.
            if not is_signal:
                self.textbox.insert("end", text + "\n")
            else:
                self.textbox.insert("end", text)
            self.textbox.see("end")

    def read_serial(self):
        while self.running:
            if not self.ser:
                port = find_arduino_port()
                if port:
                    try:
                        self.ser = serial.Serial(port, 9600, timeout=1)
                        self.after(0, self.status_label.configure, {"text": f"Status: Connected to {port} | Speed: {self.interpreter.UNIT:.1f}ms"})
                        print(f"[INFO] Successfully connected to {port}")
                    except serial.SerialException as e:
                        print(f"[ERROR] Failed to connect to {port}: {e}")
                        self.ser = None
                time.sleep(2)
                continue

            try:
                # --- Handle incoming serial data ---
                if self.ser.in_waiting > 0:
                    line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    if ':' in line:
                        state, duration_str = line.split(':', 1)
                        duration = int(duration_str)

                        # If in calibration mode, pass data ONLY to the calibration window
                        if self.calibration_state != "none" and self.calibration_window and self.calibration_window.winfo_exists():
                            if state == 'H':
                                self.after(0, self.calibration_window.add_sample, duration)
                        # Otherwise, process as normal Morse code
                        else:
                            if state == 'H':
                                char = self.interpreter.process_timing(state, duration)
                                self.after(0, self.update_text_display, char, True)
                # --- Handle timeouts for letter/word gaps ---
                else:
                    if self.calibration_state == "none":
                        char = self.interpreter.check_timeout()
                        self.after(0, self.update_text_display, char, False)

                time.sleep(0.02)
            except (serial.SerialException, OSError) as e:
                print(f"[ERROR] Serial connection error: {e}. Reconnecting...")
                self.ser.close()
                self.ser = None
                self.after(0, self.status_label.configure, {"text": "Status: Disconnected. Searching..."})

    def on_closing(self):
        self.running = False
        if self.ser:
            self.ser.close()
        self.destroy()

if __name__ == "__main__":
    app = MorseApp()
    app.mainloop()
