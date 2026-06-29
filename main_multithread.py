import time
from smart_tello import SmartTello
from video_thread import VideoThread
from master_controller import MasterController


drone = SmartTello()

video = VideoThread(drone)
video.daemon = True
video.start()

time.sleep(2)

pilot_controls = MasterController(drone, video)

while True:
    running = pilot_controls.get_input()
    if not running:
        break

video.stop()