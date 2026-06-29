import pygame
import time
from smart_tello import SmartTello
from mission_thread import MissionThread


class KeyboardController:

    def __init__(self, drone_object, video_object):
        self.drone = drone_object
        self.video = video_object
        self.mode = "MANUAL"
        self.active_mission = None
        pygame.init()
        self.window = pygame.display.set_mode((400, 400))
        self.speed = 50

    def get_input(self):
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_t:
                    self.drone.takeoff_safe()
                if event.key == pygame.K_l:
                    self.drone.land_safe()
                if event.key == pygame.K_p:
                    self.video.take_photo()
                if event.key == pygame.K_r:
                    self.video.toggle_recording()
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
                    print("OVERRIDE ACTIVATED")
                    self.active_mission.stop()
                    self.drone.send_command(0, 0, 0, 0)
                self.mode = "MANUAL"

        if self.mode == "MANUAL":
            lr = 0
            fb = 0
            ud = 0
            yv = 0

            if keys[pygame.K_LEFT]:
                lr = -self.speed
            if keys[pygame.K_RIGHT]:
                lr = self.speed
            if keys[pygame.K_UP]:
                fb = self.speed
            if keys[pygame.K_DOWN]:
                fb = -self.speed
            if keys[pygame.K_w]:
                ud = self.speed
            if keys[pygame.K_s]:
                ud = -self.speed
            if keys[pygame.K_a]:
                yv = -self.speed
            if keys[pygame.K_d]:
                yv = self.speed

            self.drone.send_command(lr, fb, ud, yv)

        time.sleep(0.05)
        return True


if __name__ == "__main__":
    tello = SmartTello()
    from video_thread import VideoThread
    video = VideoThread(tello)
    controller = KeyboardController(tello, video)

    while True:
        if not controller.get_input():
            break