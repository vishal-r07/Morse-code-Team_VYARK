import sys
import serial
import threading
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                           QHBoxLayout, QLabel, QPushButton, QTextEdit, 
                           QProgressBar, QFrame, QStackedWidget, QSlider,
                           QToolButton, QGroupBox, QGridLayout)
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPainter, QPen, QIcon, QPalette, QBrush, QImage
import numpy as np
from scipy.signal import find_peaks
import json
from datetime import datetime
import random

# Morse code dictionary
class MorseCodeTranslator:
    def __init__(self):
        self.morse_dict = {
            '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E',
            '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I', '.---': 'J',
            '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O',
            '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T',
            '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y',
            '--..': 'Z'
        }
        self.reverse_dict = {v: k for k, v in self.morse_dict.items()}

    def encode(self, text):
        return ' '.join(self.reverse_dict.get(char.upper(), '') for char in text)

    def decode(self, morse):
        return ''.join(self.morse_dict.get(code, '') for code in morse.split())

class SignalProcessor:
    def __init__(self):
        self.signal_buffer = []
        self.max_buffer_size = 1000
        self.threshold = 0.5
        self.window_size = 100
        self.peaks = []

    def process_signal(self, signal):
        self.signal_buffer.append(signal)
        if len(self.signal_buffer) > self.max_buffer_size:
            self.signal_buffer.pop(0)
        
        if len(self.signal_buffer) >= self.window_size:
            window = np.array(self.signal_buffer[-self.window_size:])
            peaks, _ = find_peaks(window, height=self.threshold)
            self.peaks = peaks.tolist()
            return peaks
        return []

class AnimatedWaveform(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.signal_processor = SignalProcessor()
        self.setMinimumHeight(150)
        self.setBackgroundRole(QPalette.Base)
        self.setAutoFillBackground(True)
        self.timer = QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(30)  # Increased update rate for smoother animation
        self.signal_data = []
        self.wave_color = QColor(0, 122, 204)  # Blue color
        self.background_color = QColor(240, 240, 240)
        self.peak_color = QColor(255, 69, 0)  # Orange for peaks
        self.animation = QPropertyAnimation(self, b"waveColor")
        self.animation.setDuration(1000)
        self.animation.setStartValue(QColor(0, 122, 204))
        self.animation.setEndValue(QColor(0, 180, 255))
        self.animation.setLoopCount(-1)
        self.animation.start()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw animated background
        painter.fillRect(event.rect(), QBrush(QColor(240, 240, 240)))
        
        # Draw waveform with animation
        if len(self.signal_data) > 1:
            pen = QPen(self.wave_color)
            pen.setWidth(3)
            pen.setCapStyle(Qt.RoundCap)
            painter.setPen(pen)
            
            width = self.width()
            height = self.height()
            point_count = min(len(self.signal_data), width)
            
            points = []
            for i in range(point_count):
                x = i
                y = height - (self.signal_data[-point_count + i] * height * 0.4)
                points.append((x, y))
            
            # Draw smooth curve
            for i in range(len(points) - 1):
                painter.drawLine(points[i][0], points[i][1],
                               points[i + 1][0], points[i + 1][1])
            
            # Draw peaks with animation
            peaks = self.signal_processor.peaks
            peak_pen = QPen(self.peak_color)
            peak_pen.setWidth(4)
            peak_pen.setCapStyle(Qt.RoundCap)
            painter.setPen(peak_pen)
            
            for peak in peaks:
                if peak < point_count:
                    painter.drawPoint(points[peak][0], points[peak][1])

    def update_signal(self, signal):
        self.signal_data.append(signal)
        if len(self.signal_data) > self.width():
            self.signal_data.pop(0)
        self.update()

class SerialReader(QThread):
    signal_received = pyqtSignal(str)
    
    def __init__(self, port='COM3', baud=9600):
        super().__init__()
        self.port = port
        self.baud = baud
        self.running = True
        self.ser = None

    def run(self):
        try:
            self.ser = serial.Serial(self.port, self.baud, timeout=1)
            while self.running:
                if self.ser.in_waiting > 0:
                    try:
                        line = self.ser.readline().decode('utf-8').strip()
                        if line:
                            self.signal_received.emit(line)
                    except Exception as e:
                        print(f"Error reading serial: {e}")
                time.sleep(0.1)
        except Exception as e:
            print(f"Serial connection error: {e}")

    def stop(self):
        self.running = False
        if self.ser:
            self.ser.close()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Advanced Morse Code Converter")
        self.setGeometry(100, 100, 1400, 900)
        self.setWindowIcon(QIcon('icon.png'))  # Add custom icon
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QPushButton {
                background-color: #0078d4;
                color: white;
                border-radius: 5px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
            QProgressBar {
                border: 1px solid #333;
                border-radius: 5px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #0078d4;
                width: 10px;
            }
            QTextEdit {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 8px;
            }
        """)
        
        self.morse_translator = MorseCodeTranslator()
        self.init_ui()
        self.init_serial()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Title with animation
        title = QLabel("Advanced Morse Code Converter")
        title.setFont(QFont('Arial', 28, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                color: #0078d4;
                background: transparent;
            }
        """)
        
        # Add animated gradient background
        gradient_widget = QWidget()
        gradient_layout = QVBoxLayout(gradient_widget)
        gradient_layout.setContentsMargins(0, 0, 0, 0)
        gradient_widget.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0078d4, stop:1 #005a9e
                );
                border-radius: 10px;
            }
        """)
        
        title_layout = QVBoxLayout()
        title_layout.addWidget(title)
        gradient_layout.addLayout(title_layout)
        layout.addWidget(gradient_widget)
        
        # Waveform display
        self.waveform = AnimatedWaveform()
        layout.addWidget(self.waveform)
        
        # Message display area
        message_box = QTextEdit()
        message_box.setReadOnly(True)
        message_box.setFont(QFont('Arial', 12))
        layout.addWidget(message_box)
        
        # Advanced control panel
        control_panel = QGroupBox("Control Panel")
        control_panel.setStyleSheet("""
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 10px;
                margin-top: 1ex;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
        """)
        
        control_layout = QGridLayout()
        
        # Start/Stop buttons with icons
        self.start_button = QPushButton("Start")
        self.start_button.setIcon(QIcon('play.png'))
        self.start_button.clicked.connect(self.start_detection)
        
        self.stop_button = QPushButton("Stop")
        self.stop_button.setIcon(QIcon('stop.png'))
        self.stop_button.clicked.connect(self.stop_detection)
        
        # Sensitivity slider
        sensitivity_label = QLabel("Sensitivity:")
        self.sensitivity_slider = QSlider(Qt.Horizontal)
        self.sensitivity_slider.setMinimum(0)
        self.sensitivity_slider.setMaximum(100)
        self.sensitivity_slider.setValue(50)
        self.sensitivity_slider.valueChanged.connect(self.update_sensitivity)
        
        # Signal strength indicator
        self.signal_strength = QLabel("Signal: 0%")
        self.signal_strength.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #0078d4;
            }
        """)
        
        # Add widgets to control layout
        control_layout.addWidget(self.start_button, 0, 0)
        control_layout.addWidget(self.stop_button, 0, 1)
        control_layout.addWidget(sensitivity_label, 1, 0)
        control_layout.addWidget(self.sensitivity_slider, 1, 1)
        control_layout.addWidget(self.signal_strength, 2, 0, 1, 2)
        
        control_panel.setLayout(control_layout)
        layout.addWidget(control_panel)
        
        layout.addLayout(button_layout)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        # Advanced Sentence Processing Panel
        sentence_panel = QGroupBox("Sentence Processing")
        sentence_panel.setStyleSheet("""
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 10px;
                margin-top: 1ex;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
        """)
        
        sentence_layout = QVBoxLayout()
        
        # Sentence analysis
        sentence_title = QLabel("Sentence Analysis")
        sentence_title.setFont(QFont('Arial', 16, QFont.Bold))
        sentence_layout.addWidget(sentence_title)
        
        # Word count display
        self.word_count = QLabel("Words: 0")
        self.word_count.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #0078d4;
            }
        """)
        sentence_layout.addWidget(self.word_count)
        
        # Sentence display with animation
        self.sentence_display = QTextEdit()
        self.sentence_display.setReadOnly(True)
        self.sentence_display.setFont(QFont('Arial', 14))
        self.sentence_display.setStyleSheet("""
            QTextEdit {
                background-color: #f8f8f8;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        sentence_layout.addWidget(self.sentence_display)
        
        # Add word cloud visualization
        word_cloud = QLabel("Word Cloud Visualization")
        word_cloud.setFont(QFont('Arial', 14))
        sentence_layout.addWidget(word_cloud)
        
        self.word_cloud_display = QTextEdit()
        self.word_cloud_display.setReadOnly(True)
        self.word_cloud_display.setFont(QFont('Arial', 12))
        self.word_cloud_display.setMaximumHeight(150)
        sentence_layout.addWidget(self.word_cloud_display)
        
        sentence_panel.setLayout(sentence_layout)
        layout.addWidget(sentence_panel)
        
        self.serial_thread = None
        self.message_box = message_box
        self.sentence_display = self.sentence_display
        
    def init_serial(self):
        self.serial_thread = SerialReader()
        self.serial_thread.signal_received.connect(self.handle_serial_data)
        self.serial_thread.start()
        
    def handle_serial_data(self, data):
        # Update waveform
        self.waveform.update_signal(float(data))
        
        # Process Morse code
        decoded = self.morse_translator.decode(data)
        if decoded:
            self.message_box.append(f"Detected: {decoded}")
            self.update_sentence(decoded)
        
    def update_sentence(self, word):
        current_text = self.sentence_display.toPlainText()
        new_text = current_text
        
        # Advanced sentence framing logic
        if not current_text:
            new_text = word
        else:
            # Try to form a grammatically correct sentence
            last_char = current_text[-1]
            if last_char in ['.', '?', '!']:
                new_text = f"{current_text} {word}"
            else:
                # Add appropriate punctuation
                if random.random() < 0.3:  # 30% chance to add punctuation
                    punctuation = random.choice([',', ';', ':'])
                    new_text = f"{current_text}{punctuation} {word}"
                else:
                    new_text = f"{current_text} {word}"
        
        # Update word count
        word_count = len(new_text.split())
        self.word_count.setText(f"Words: {word_count}")
        
        # Update word cloud
        self.update_word_cloud(new_text)
        
        # Add animation effect
        self.sentence_display.setText(new_text)
        self.sentence_display.verticalScrollBar().setValue(
            self.sentence_display.verticalScrollBar().maximum())
        
        # Update signal strength
        self.update_signal_strength()
        
    def update_word_cloud(self, text):
        words = text.split()
        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1
        
        # Sort words by frequency
        sorted_words = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)
        
        # Create word cloud text
        cloud_text = ""
        for word, count in sorted_words[:10]:  # Show top 10 words
            cloud_text += f"{word} ({count})\n"
        
        self.word_cloud_display.setText(cloud_text)
        
    def update_signal_strength(self):
        # Simulate signal strength (in real implementation, get from actual signal)
        strength = random.randint(0, 100)
        self.signal_strength.setText(f"Signal: {strength}%")
        
    def update_sensitivity(self, value):
        # Update signal processor sensitivity
        self.waveform.signal_processor.threshold = value / 100.0
        self.signal_strength.setText(f"Signal: {value}%")
        
    def start_detection(self):
        if not self.serial_thread.isRunning():
            self.serial_thread.start()
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.progress_bar.setValue(100)
            
    def stop_detection(self):
        if self.serial_thread:
            self.serial_thread.stop()
            self.serial_thread.wait()
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.progress_bar.setValue(0)
            
    def closeEvent(self, event):
        if self.serial_thread:
            self.serial_thread.stop()
            self.serial_thread.wait()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
