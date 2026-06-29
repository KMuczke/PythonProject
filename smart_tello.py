import threading
import time
from djitellopy import Tello


class SmartTello:

    def __init__(self):
        print("Initializing SmartTello")
        self.drone = Tello()
        self.drone.connect()
        battery = self.drone.get_battery()
        print(f"Connected successfully. Battery level: {battery}%")

        self.is_busy = False

        self._rc_lock = threading.Lock()
        self._rc_values = (0, 0, 0, 0)
        self._rc_thread_running = True
        self._rc_thread = threading.Thread(target=self._rc_loop, daemon=True)
        self._rc_thread.start()

    def takeoff_safe(self):
        if self.is_busy:
            print("Ignore takeoff: drone is al bezig.")
            return
        battery = self.drone.get_battery()
        if battery < 20:
            print("Battery too low")
            return

        def _do_takeoff():
            self.is_busy = True
            print("Taking off")
            try:
                self.drone.takeoff()
            except Exception as e:
                print(f"Takeoff failed: {e}")
            finally:
                self.is_busy = False

        threading.Thread(target=_do_takeoff, daemon=True).start()

    def land_safe(self):
        if self.is_busy:
            print("Ignore land: drone is al bezig")
            return

        def _do_land():
            self.is_busy = True
            print("Landing protocol initiated")
            try:
                self.drone.land()
            except Exception as e:
                print(f"Land failed: {e}")
            finally:
                self.is_busy = False

        threading.Thread(target=_do_land, daemon=True).start()

    def send_command(self, left_right, forward_back, up_down, yaw):
        with self._rc_lock:
            self._rc_values = (left_right, forward_back, up_down, yaw)

    def _rc_loop(self):
        while self._rc_thread_running:
            with self._rc_lock:
                lr, fb, ud, yv = self._rc_values
            try:
                self.drone.send_rc_control(lr, fb, ud, yv)
            except Exception as e:
                print(f"RC send failed: {e}")
            time.sleep(0.05)

    def stop_rc_thread(self):
        self._rc_thread_running = False

    def start_stream(self):
        self.drone.streamon()

    def stop_stream(self):
        self.drone.streamoff()

    def get_current_frame(self):
        return self.drone.get_frame_read().frame