import cv2
import threading
import time
import os


class VideoThread(threading.Thread):

    def __init__(self, drone):
        super().__init__()
        self.drone = drone
        self.is_active = True
        self.is_recording = False
        self.video_writer = None
        self.video_resolution = (800, 600)
        self.latest_frame = None

        os.makedirs("media/foto", exist_ok=True)
        os.makedirs("media/movie", exist_ok=True)

    def take_photo(self):
        img = self.drone.get_current_frame()
        filename = f"media/foto/photo_{int(time.time())}.jpg"
        cv2.imwrite(filename, img)
        print(f"Photo saved: {filename}")

    def toggle_recording(self):
        if not self.is_recording:
            filename = f"media/movie/video_{int(time.time())}.avi"
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            self.video_writer = cv2.VideoWriter(filename, fourcc, 30.0, self.video_resolution)
            self.is_recording = True
            print(f"Recording started: {filename}")
        else:
            self.is_recording = False
            self.video_writer.release()
            self.video_writer = None
            print("Recording stopped.")

    def stop_recording(self):
        if self.is_recording:
            self.is_recording = False
            self.video_writer.release()
            self.video_writer = None
            print("Recording stopped.")

    def run(self):
        print("Video thread started...")
        self.drone.start_stream()

        while self.is_active:
            img = self.drone.get_current_frame()
            img = cv2.resize(img, self.video_resolution)

            if self.is_recording:
                self.video_writer.write(img)

            self.latest_frame = img
            time.sleep(0.033)

        self.stop_recording()
        self.drone.stop_stream()

    def stop(self):
        self.is_active = False