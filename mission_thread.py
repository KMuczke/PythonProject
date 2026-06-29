import threading


class MissionThread(threading.Thread):

    def __init__(self, drone_object, route):
        super().__init__()
        self.drone = drone_object
        self.route = route
        self.is_running = True

    def run(self):
        print("Mission started...")
        for step in self.route:
            if not self.is_running:
                print("Mission Aborted!")
                break

            command = step["command"]
            value = step["value"]
            print(f"Executing: {command} {value}")

            try:
                if command == "forward":
                    self.drone.drone.move_forward(value)
                elif command == "back":
                    self.drone.drone.move_back(value)
                elif command == "left":
                    self.drone.drone.move_left(value)
                elif command == "right":
                    self.drone.drone.move_right(value)
                elif command == "up":
                    self.drone.drone.move_up(value)
                elif command == "down":
                    self.drone.drone.move_down(value)
                elif command == "rotate_cw":
                    self.drone.drone.rotate_clockwise(value)
                elif command == "rotate_ccw":
                    self.drone.drone.rotate_counter_clockwise(value)
            except Exception as e:
                print(f"Command failed: {e}")
                print("Aborting mission!")
                break

        self.is_running = False
        print("Mission complete!")

    def stop(self):
        self.is_running = False