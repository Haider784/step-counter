import tkinter as tk
from tkinter import ttk
import time
import threading
from step_counter import StepCounter

class StepCounterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Step Counter")
        self.root.geometry("400x500")
        self.root.resizable(False, False)
        
        # Style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TFrame", background="#2b2b2b")
        self.style.configure("TLabel", background="#2b2b2b", foreground="#ffffff", font=("Helvetica", 12))
        self.style.configure("Header.TLabel", font=("Helvetica", 24, "bold"), foreground="#4a90e2")
        self.style.configure("Value.TLabel", font=("Helvetica", 48, "bold"), foreground="#ffffff")
        self.style.configure("TButton", font=("Helvetica", 11), padding=10)
        
        self.root.configure(bg="#2b2b2b")

        self.counter = StepCounter()
        self.is_auto_walking = False

        self._create_widgets()

    def _create_widgets(self):
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.pack(pady=20)
        ttk.Label(header_frame, text="Step Counter", style="Header.TLabel").pack()

        # Steps Display
        step_frame = ttk.Frame(self.root)
        step_frame.pack(pady=20)
        ttk.Label(step_frame, text="STEPS").pack()
        self.step_label = ttk.Label(step_frame, text="0", style="Value.TLabel")
        self.step_label.pack()

        # Stats Grid (Distance & Calories)
        stats_frame = ttk.Frame(self.root)
        stats_frame.pack(fill='x', padx=40, pady=10)
        
        # Distance
        dist_frame = ttk.Frame(stats_frame)
        dist_frame.pack(side='left', expand=True)
        ttk.Label(dist_frame, text="Distance (m)", font=("Helvetica", 10)).pack()
        self.dist_label = ttk.Label(dist_frame, text="0.0", font=("Helvetica", 16, "bold"), foreground="#4a90e2")
        self.dist_label.pack()

        # Calories
        cal_frame = ttk.Frame(stats_frame)
        cal_frame.pack(side='right', expand=True)
        ttk.Label(cal_frame, text="Calories (kcal)", font=("Helvetica", 10)).pack()
        self.cal_label = ttk.Label(cal_frame, text="0.0", font=("Helvetica", 16, "bold"), foreground="#ff6b6b")
        self.cal_label.pack()

        # Controls
        control_frame = ttk.Frame(self.root)
        control_frame.pack(side='bottom', pady=40, fill='x', padx=40)

        self.walk_btn = tk.Button(control_frame, text="WALK (Step)", command=self.manual_step, 
                                  bg="#4a90e2", fg="white", font=("Helvetica", 12, "bold"), 
                                  activebackground="#357abd", relief='flat', pady=10)
        self.walk_btn.pack(fill='x', pady=5)

        self.auto_btn = tk.Button(control_frame, text="Auto Walk: OFF", command=self.toggle_auto_walk,
                                  bg="#555555", fg="white", font=("Helvetica", 10),
                                  activebackground="#666666", relief='flat', pady=5)
        self.auto_btn.pack(fill='x', pady=5)

        self.reset_btn = tk.Button(control_frame, text="Reset", command=self.reset_counter,
                                   bg="#d9534f", fg="white", font=("Helvetica", 10),
                                   activebackground="#c9302c", relief='flat', pady=5)
        self.reset_btn.pack(fill='x', pady=5)

    def update_display(self):
        steps = self.counter.get_steps()
        dist = self.counter.get_distance()
        cals = self.counter.get_calories()

        self.step_label.config(text=str(steps))
        self.dist_label.config(text=f"{dist:.1f}")
        self.cal_label.config(text=f"{cals:.1f}")

    def manual_step(self):
        self.counter.add_step()
        self.update_display()

    def reset_counter(self):
        self.counter.reset()
        self.update_display()

    def toggle_auto_walk(self):
        self.is_auto_walking = not self.is_auto_walking
        if self.is_auto_walking:
            self.auto_btn.config(text="Auto Walk: ON", bg="#5cb85c")
            threading.Thread(target=self._auto_walk_loop, daemon=True).start()
        else:
            self.auto_btn.config(text="Auto Walk: OFF", bg="#555555")

    def _auto_walk_loop(self):
        while self.is_auto_walking:
            time.sleep(0.6)  # Simulate walking speed
            if not self.is_auto_walking: break
            # Schedule update on main thread
            self.root.after(0, self.manual_step)

if __name__ == "__main__":
    root = tk.Tk()
    app = StepCounterApp(root)
    root.mainloop()
