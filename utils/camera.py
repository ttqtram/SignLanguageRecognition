import cv2


class Camera:

    def __init__(self):

        self.cap = None

    def start(self):

        if self.cap is None:
            self.cap = cv2.VideoCapture(0)

            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    def read(self):

        if self.cap is None:
            return None

        success, frame = self.cap.read()

        if success:
            return frame

        return None

    def stop(self):

        if self.cap:

            self.cap.release()
            self.cap = None