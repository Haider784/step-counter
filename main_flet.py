import flet as ft
import time
import threading
import math
import random

# Mock plyer if not available (for PC testing)
try:
    from plyer import accelerometer
except ImportError:
    accelerometer = None

class StepCounterLogic:
    def __init__(self):
        self.steps = 0
        self.calories_per_step = 0.04
        self.meters_per_step = 0.76

    def add_step(self):
        self.steps += 1

    def reset(self):
        self.steps = 0

    def get_stats(self):
        return {
            "steps": self.steps,
            "dist": self.steps * self.meters_per_step,
            "cals": self.steps * self.calories_per_step
        }

class SensorManager:
    def __init__(self, on_step_callback):
        self.on_step = on_step_callback
        self.is_running = False
        self.use_simulation = accelerometer is None
        self._last_x = 0
        self._last_y = 0
        self._last_z = 0
        self._last_accel = 0
        self._threshold = 12.0  # Sensitivity for step detection (m/s^2)

    def start(self):
        self.is_running = True
        if self.use_simulation:
            threading.Thread(target=self._simulate_walking, daemon=True).start()
        else:
            try:
                accelerometer.enable()
                threading.Thread(target=self._monitor_sensor, daemon=True).start()
            except Exception as e:
                print(f"Sensor error: {e}. Falling back to simulation.")
                self.use_simulation = True
                threading.Thread(target=self._simulate_walking, daemon=True).start()

    def stop(self):
        self.is_running = False
        if not self.use_simulation and accelerometer:
            try:
                accelerometer.disable()
            except:
                pass

    def _monitor_sensor(self):
        # Very distinct logic to detect shaking steps
        while self.is_running:
            try:
                # Read accelerometer
                val = accelerometer.acceleration
                if val == (None, None, None):
                    time.sleep(0.1)
                    continue
                
                x, y, z = val
                
                # Calculate total acceleration magnitude
                accel = math.sqrt(x*x + y*y + z*z)
                
                # Simple peak detection
                delta = accel - self._last_accel
                
                if accel > self._threshold and delta > 2:
                    self.on_step()
                    # Debounce
                    time.sleep(0.4)
                
                self._last_accel = accel
                time.sleep(0.1)

            except Exception as e:
                print(f"Error reading sensor: {e}")
                time.sleep(1)

    def _simulate_walking(self):
        print("Starting Simulation Mode (No Sensors Found)")
        while self.is_running:
            time.sleep(0.6 + random.uniform(-0.1, 0.1))
            self.on_step()

def main(page: ft.Page):
    page.title = "Step Counter Mobile"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20
    page.window_width = 380
    page.window_height = 700
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    # Logic
    logic = StepCounterLogic()
    
    # Callback for UI Update
    def update_ui():
        stats = logic.get_stats()
        step_text.value = str(stats["steps"])
        dist_text.value = f"{stats['dist']:.1f}"
        cal_text.value = f"{stats['cals']:.1f}"
        page.update()

    # Step callback (called from thread)
    def on_step():
        logic.add_step()
        update_ui()

    sensor_mgr = SensorManager(on_step)

    # UI Elements
    step_text = ft.Text("0", size=80, weight=ft.FontWeight.BOLD, color="blue200")
    dist_text = ft.Text("0.0", size=25, weight=ft.FontWeight.BOLD, color="green400")
    cal_text = ft.Text("0.0", size=25, weight=ft.FontWeight.BOLD, color="orange400")
    
    status_text = ft.Text("Ready", size=16, color="grey400")

    def toggle_tracking(e):
        if sensor_mgr.is_running:
            sensor_mgr.stop()
            btn_toggle.content.value = "START TRACKING"
            btn_toggle.icon = "play_arrow"
            btn_toggle.bgcolor = "blue700"
            status_text.value = "Paused"
        else:
            sensor_mgr.start()
            btn_toggle.content.value = "STOP TRACKING"
            btn_toggle.icon = "stop"
            btn_toggle.bgcolor = "red700"
            mode = "Simulation" if sensor_mgr.use_simulation else "Sensor"
            status_text.value = f"Tracking ({mode})..."
        page.update()

    def reset(e):
        logic.reset()
        update_ui()

    btn_toggle = ft.ElevatedButton(
        content=ft.Text("START TRACKING", size=18, weight=ft.FontWeight.BOLD),
        icon="play_arrow",
        style=ft.ButtonStyle(
            color="white",
            bgcolor="blue700",
            padding=20,
        ),
        on_click=toggle_tracking,
        width=280
    )

    btn_reset = ft.TextButton(
        content=ft.Text("Reset Counter"),
        icon="refresh",
        style=ft.ButtonStyle(color="grey500"),
        on_click=reset
    )

    # Layout
    page.add(
        ft.Column(
            [
                ft.Text("Step Counter", size=30, weight=ft.FontWeight.BOLD),
                ft.Container(height=20),
                ft.Text("STEPS", size=14, color="grey400"),
                step_text,
                ft.Container(height=20),
                ft.Row(
                    [
                        ft.Column([ft.Text("Distance (m)"), dist_text], horizontal_alignment="center"),
                        ft.Container(width=40),
                        ft.Column([ft.Text("Calories (kcal)"), cal_text], horizontal_alignment="center"),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER
                ),
                ft.Container(height=60),
                btn_toggle,
                ft.Container(height=10),
                status_text,
                ft.Container(height=30),
                btn_reset
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=5
        )
    )

if __name__ == "__main__":
    ft.app(main)
