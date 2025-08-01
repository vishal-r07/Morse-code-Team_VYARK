import customtkinter as ctk
import numpy as np
from sklearn.cluster import KMeans

class CalibrationWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.master = master  # master is the main MorseApp
        self.interpreter = master.interpreter

        self.title("Calibration Settings")
        self.geometry("450x350")
        self.transient(master) # Keep this window on top of the main app
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- State & Data ---
        self.dot_timings = []
        self.dash_timings = []

        # --- UI Elements ---
        self.label = ctk.CTkLabel(self, text="Calibrate by providing samples for dots and dashes.", font=("Helvetica", 14), wraplength=380)
        self.label.grid(row=0, column=0, columnspan=2, padx=20, pady=20)

        self.calibrate_dot_button = ctk.CTkButton(self, text="Record Dot (.)", command=self.start_dot_calibration, height=40)
        self.calibrate_dot_button.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

        self.calibrate_dash_button = ctk.CTkButton(self, text="Record Dash (-)", command=self.start_dash_calibration, height=40)
        self.calibrate_dash_button.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        self.dot_samples_label = ctk.CTkLabel(self, text="Dot Samples: 0")
        self.dot_samples_label.grid(row=2, column=0, padx=10, pady=5)

        self.dash_samples_label = ctk.CTkLabel(self, text="Dash Samples: 0")
        self.dash_samples_label.grid(row=2, column=1, padx=10, pady=5)

        self.apply_button = ctk.CTkButton(self, text="Apply & Close", command=self.apply_calibration, state="disabled", height=40)
        self.apply_button.grid(row=3, column=0, columnspan=2, padx=20, pady=20, sticky="ew")

        self.status_label = ctk.CTkLabel(self, text="Press a button to start recording samples.", anchor="center")
        self.status_label.grid(row=4, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

    def start_dot_calibration(self):
        self.master.set_calibration_mode("dot", self)
        self.status_label.configure(text="Status: Recording DOTS. Send short signals now...")
        self.calibrate_dot_button.configure(fg_color="#D35400")
        self.calibrate_dash_button.configure(fg_color=["#3a7ebf", "#1f538d"])

    def start_dash_calibration(self):
        self.master.set_calibration_mode("dash", self)
        self.status_label.configure(text="Status: Recording DASHES. Send long signals now...")
        self.calibrate_dash_button.configure(fg_color="#D35400")
        self.calibrate_dot_button.configure(fg_color=["#3a7ebf", "#1f538d"])

    def add_sample(self, duration):
        if self.master.calibration_state == "dot":
            self.dot_timings.append(duration)
            self.dot_samples_label.configure(text=f"Dot Samples: {len(self.dot_timings)}")
        elif self.master.calibration_state == "dash":
            self.dash_timings.append(duration)
            self.dash_samples_label.configure(text=f"Dash Samples: {len(self.dash_timings)}")
        
        if self.dot_timings and self.dash_timings:
            self.apply_button.configure(state="normal")

    def apply_calibration(self):
        MIN_SAMPLES = 3
        if len(self.dot_timings) < MIN_SAMPLES or len(self.dash_timings) < MIN_SAMPLES:
            self.status_label.configure(text=f"Error: Please record at least {MIN_SAMPLES} dots and dashes.")
            return

        try:
            # Combine all timings into one dataset for clustering
            all_timings = np.array(self.dot_timings + self.dash_timings).reshape(-1, 1)

            # Use KMeans to find the two clusters (dots and dashes)
            kmeans = KMeans(n_clusters=2, random_state=0, n_init=10).fit(all_timings)
            centers = sorted(kmeans.cluster_centers_.flatten())

            dot_center = centers[0]
            dash_center = centers[1]

            # Sanity check: dashes must be significantly longer than dots
            if dot_center * 1.5 > dash_center:
                self.status_label.configure(text="Error: Dots and dashes are too similar. Please try again.")
                self._reset_calibration_state()
                return

            # The new UNIT is the center of the 'dot' cluster
            new_unit = dot_center
            # The threshold is the midpoint between the two cluster centers
            new_dash_threshold = (dot_center + dash_center) / 2.0

            self.interpreter.set_timing(new_unit)
            self.interpreter.DASH_THRESHOLD = new_dash_threshold

        except Exception as e:
            self.status_label.configure(text=f"Error: Calibration failed. {e}")
            self._reset_calibration_state()
            return

        status_text = f"Status: Calibrated! Speed: {self.interpreter.UNIT:.1f}ms"
        self.master.status_label.configure(text=status_text)
        print(f"[INFO] Calibration successful. New Unit: {self.interpreter.UNIT:.2f}ms, New Dash Threshold: {self.interpreter.DASH_THRESHOLD:.2f}ms")
        self.on_closing()

    def _reset_calibration_state(self):
        self.dot_timings.clear()
        self.dash_timings.clear()
        self.dot_samples_label.configure(text="Dot Samples: 0")
        self.dash_samples_label.configure(text="Dash Samples: 0")
        self.apply_button.configure(state="disabled")

    def on_closing(self):
        self.master.set_calibration_mode("none", None) # Signal main app that calibration is over
        self.destroy()
