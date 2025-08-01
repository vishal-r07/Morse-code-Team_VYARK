# Real-Time IR-Based Morse Code Translator with Autonomous GUI

**Team:** VYARK  
**Domain:** Embedded Systems, VLSI Simulation, Human-Computer Interaction  

---

### 🧠 Objective
To develop a real-time, intelligent Morse code communication system that uses IR sensor input to detect human signals and translate them into readable English text, forming characters, words, and sentences autonomously using timing-based logic. The project includes hardware sensing, signal decoding, GUI visualization, and Verilog-based FSM simulation, giving both a practical and semiconductor simulation perspective.

### ⚙️ Key Features
- **IR-Based Signal Detection:** Detects dot (·) and dash (–) inputs using an IR sensor module based on signal duration.
- **Time-Gap-Based Parsing:** Smart logic autonomously detects gaps to form letters, words, and sentences.
- **Autonomous Real-Time GUI:** A Python-based GUI displays the decoded Morse code, letters, words, and full sentences as they are formed.
- **Adaptive Speed Calibration:** The GUI can learn the user's sending speed for more robust and personalized decoding.
- **Dual Domain Integration:**
  - **Hardware:** An Arduino Uno captures and sends raw signal timings.
  - **VLSI:** A Morse code decoder is simulated using a Verilog FSM, highlighting digital logic design principles.

### 📂 Project Structure
```
/
├── MorseCodeConverter/               # Arduino Sketch folder
│   └── MorseCodeConverter.ino
├── morse_converter_gui.py            # Main Python GUI application
├── morse_decoder_fsm.v               # Verilog FSM for decoder
├── morse_decoder_tb.v                # Verilog Testbench for FSM simulation
├── requirements.txt                  # Python dependencies
└── README.md                         # Project overview and setup guide
```

### 🛠️ Setup and Usage

#### 1. Hardware Setup (Arduino)
1.  **Connect the IR Sensor:**
    - **VCC** to **5V** on Arduino
    - **GND** to **GND** on Arduino
    - **OUT** to **Digital Pin 2** on Arduino
2.  **Upload the Sketch:**
    - Open `MorseCodeConverter/MorseCodeConverter.ino` in the Arduino IDE.
    - Select your board (Arduino Uno) and COM port.
    - Upload the sketch.

#### 2. Software Setup (Python GUI)
1.  **Install Dependencies:** Open a terminal or command prompt and run:
    ```sh
    pip install -r requirements.txt
    ```
2.  **Run the Application:**
    ```sh
    python morse_converter_gui.py
    ```
3.  **Usage:**
    - The application will automatically find and connect to the Arduino.
    - To calibrate the system to your speed, send "SOS" (`... --- ...`) a few times and click the **Calibrate** button.
    - Begin sending Morse code. The decoded text will appear in the window.

#### 3. VLSI Simulation (Verilog)
1.  **Prerequisites:** You need a Verilog simulator like Icarus Verilog (open source) or ModelSim.
2.  **Compilation & Simulation (using Icarus Verilog):**
    ```sh
    # Compile the Verilog files
    iverilog -o morse_decoder.out morse_decoder_fsm.v morse_decoder_tb.v

    # Run the simulation
    vvp morse_decoder.out
    ```
3.  **Expected Output:** The simulation will run the testbench and print the decoded ASCII characters for "SOS" to the console, verifying the FSM logic.

### 🎯 Why This Project is Unique
- **Real-time and autonomous** operation.
- **Fully interactive GUI** that evolves with user input.
- **Embedded + VLSI dual approach** makes it stand out for hackathons and academic projects.
- Strong potential for **assistive communication technology**.
- Custom-built FSM showcases a strong understanding of **digital logic design**.

An advanced Morse code converter system featuring Arduino Uno with IR sensor and a sophisticated GUI interface.

## Features

- Real-time Morse code detection using IR sensor
- Bidirectional text-to-Morse and Morse-to-text conversion
- Advanced animated GUI with visual feedback
- Sentence framing feature with customizable word lists
- Text-to-speech functionality
- Serial communication between Arduino and PC
- Beautiful and intuitive user interface

## Hardware Requirements

- Arduino Uno
- IR Sensor Module
- USB Cable
- Breadboard and connecting wires

## Software Requirements

- Python 3.8+
- Arduino IDE
- Required Python packages (install using pip):
  - customtkinter
  - pyttsx3
  - pygame
  - numpy
  - opencv-python
  - pyserial

## Setup Instructions

1. Connect the IR sensor to Arduino Uno:
   - VCC -> 5V
   - GND -> GND
   - OUT -> Digital Pin 2

2. Upload the `MorseCodeConverter.ino` to your Arduino Uno using Arduino IDE

3. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Run the GUI application:
   ```
   python morse_converter_gui.py
   ```

## Usage

1. The GUI provides several main features:
   - Text Input: Enter text to convert to Morse code
   - Convert Buttons: Convert between text and Morse code
   - Sentence Framing: Enter words to create random sentences
   - Animations: Visual feedback for different operations
   - Status Display: Monitor serial communication

2. Use the IR sensor to send Morse code signals:
   - Short press for dot (.): less than 300ms
   - Long press for dash (-): more than 300ms
   - Spaces between characters and words are automatic

## Project Structure

- `MorseCodeConverter.ino`: Arduino code for IR sensor detection

## License

This project is open source and available under the MIT License.
