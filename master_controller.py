import pygame
import cv2
import numpy as np
import time
from smart_tello import SmartTello
from mission_thread import MissionThread


class MasterController:

    def __init__(self, drone_object, video_object):
        self.drone = drone_object
        self.video = video_object
        self.mode = "MANUAL"
        self.active_mission = None
        self.speed = 50

        self.battery = 0
        self.temperature = 0
        self.flight_time = 0
        self.is_flying = False
        self.flight_start = 0

        self.camera_is_forward = True

        self.timer_fast = time.time()
        self.timer_slow = time.time()

        pygame.init()
        pygame.font.init()
        self.window = pygame.display.set_mode((1100, 750))
        pygame.display.set_caption("Tello Ground Control Station")
        self.font_title = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_data = pygame.font.SysFont("Courier", 18)
        self.font_small = pygame.font.SysFont("Courier", 15)

    def update_telemetry(self):
        if time.time() - self.timer_slow > 10.0:
            self.battery = self.drone.drone.get_battery()
            self.temperature = self.drone.drone.get_temperature()
            self.timer_slow = time.time()

        if self.is_flying:
            self.flight_time = int(time.time() - self.flight_start)

    def draw_hud(self):
        self.window.fill((20, 20, 20))

        # Video
        frame = self.video.latest_frame
        if frame is not None:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_surface = pygame.surfarray.make_surface(np.swapaxes(frame_rgb, 0, 1))
            self.window.blit(frame_surface, (0, 0))

        # Zijpaneel
        panel_x = 820
        title = self.font_title.render("GCS TELLO", True, (0, 200, 255))
        self.window.blit(title, (panel_x, 20))

        controls = [
            "--- BEWEGING ---",
            "W / S   : Voor / Achter",
            "A / D   : Links / Rechts",
            "",
            "--- HOOGTE ---",
            "UP      : Omhoog",
            "DOWN    : Omlaag",
            "LEFT    : Draai Links",
            "RIGHT   : Draai Rechts",
            "",
            "--- ACTIES ---",
            "T       : Takeoff",
            "L       : Land",
            "M       : Missie",
            "C       : Camera wissel",
            "P       : Foto",
            "R       : Record",
            "Z / X   : Speed -/+",
            "ESC     : Afsluiten",
        ]

        for i, line in enumerate(controls):
            color = (180, 180, 180) if not line.startswith("---") else (0, 200, 255)
            img = self.font_small.render(line, True, color)
            self.window.blit(img, (panel_x, 70 + i * 22))

        # Onderpaneel
        pygame.draw.rect(self.window, (40, 40, 40), (0, 610, 810, 140))

        cam_text = "FORWARD" if self.camera_is_forward else "DOWNWARD"
        rec_text = "REC" if self.video.is_recording else "---"
        rec_color = (255, 50, 50) if self.video.is_recording else (150, 150, 150)

        status_lines = [
            (f"MODE    : {self.mode}", (0, 255, 0) if self.mode == "MANUAL" else (255, 150, 0)),
            (f"SPEED   : {self.speed}", (255, 255, 255)),
            (f"BATTERY : {self.battery} %", (100, 255, 100)),
            (f"TEMP    : {self.temperature} C", (255, 255, 255)),
            (f"FLIGHT  : {self.flight_time} s", (255, 255, 255)),
            (f"CAMERA  : {cam_text}", (255, 255, 255)),
            (f"VIDEO   : {rec_text}", rec_color),
        ]

        for i, (text, color) in enumerate(status_lines):
            img = self.font_data.render(text, True, color)
            x = 10 + (i % 4) * 195
            y = 625 + (i // 4) * 30
            self.window.blit(img, (x, y))

        pygame.display.flip()

    def get_input(self):
        self.update_telemetry()

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_t:
                    self.drone.takeoff_safe()
                    self.is_flying = True
                    self.flight_start = time.time()
                if event.key == pygame.K_l:
                    self.drone.land_safe()
                    self.is_flying = False
                if event.key == pygame.K_p:
                    self.video.take_photo()
                if event.key == pygame.K_r:
                    self.video.toggle_recording()
                if event.key == pygame.K_z:
                    self.speed = max(10, self.speed - 10)
                    print(f"Speed: {self.speed}")
                if event.key == pygame.K_x:
                    self.speed = min(100, self.speed + 10)
                    print(f"Speed: {self.speed}")
                if event.key == pygame.K_c:
                    self.camera_is_forward = not self.camera_is_forward
                    if self.camera_is_forward:
                        self.drone.drone.set_video_direction(0)
                        print("Camera: FORWARD")
                    else:
                        self.drone.drone.set_video_direction(1)
                        print("Camera: DOWNWARD")
                if event.key == pygame.K_m and self.mode == "MANUAL":
                    test_route = [
                        {"command": "up", "value": 30},
                        {"command": "forward", "value": 50},
                        {"command": "rotate_cw", "value": 90},
                        {"command": "forward", "value": 50},
                        {"command": "rotate_cw", "value": 90},
                        {"command": "forward", "value": 50},
                        {"command": "rotate_cw", "value": 90},
                        {"command": "forward", "value": 50},
                    ]
                    self.active_mission = MissionThread(self.drone, test_route)
                    self.active_mission.daemon = True
                    self.active_mission.start()
                    self.mode = "AUTO"
                    print("WARNING: Switching to AUTO mode!")
                if event.key == pygame.K_ESCAPE:
                    return False

        keys = pygame.key.get_pressed()

        if self.mode == "AUTO":
            mission_done = not self.active_mission.is_running
            emergency = (
                keys[pygame.K_LEFT] or keys[pygame.K_RIGHT] or
                keys[pygame.K_UP] or keys[pygame.K_DOWN] or
                keys[pygame.K_w] or keys[pygame.K_s] or
                keys[pygame.K_a] or keys[pygame.K_d]
            )
            if mission_done or emergency:
                if emergency:
                    print("EMERGENCY OVERRIDE ACTIVATED!")
                    self.active_mission.stop()
                    self.drone.send_command(0, 0, 0, 0)
                self.mode = "MANUAL"

        if self.mode == "MANUAL":
            lr = 0
            fb = 0
            ud = 0
            yv = 0

            if keys[pygame.K_w]:
                fb = self.speed
            if keys[pygame.K_s]:
                fb = -self.speed
            if keys[pygame.K_a]:
                lr = -self.speed
            if keys[pygame.K_d]:
                lr = self.speed
            if keys[pygame.K_UP]:
                ud = self.speed
            if keys[pygame.K_DOWN]:
                ud = -self.speed
            if keys[pygame.K_LEFT]:
                yv = -self.speed
            if keys[pygame.K_RIGHT]:
                yv = self.speed

            self.drone.send_command(lr, fb, ud, yv)

        self.draw_hud()
        time.sleep(0.05)
        return True