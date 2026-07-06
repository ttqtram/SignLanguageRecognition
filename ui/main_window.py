from PIL import Image, ImageTk

import cv2
import time

from utils.camera import Camera
from utils.predictor import Predictor
from ui.rounded_button import RoundedButton

import tkinter as tk
from tkinter import ttk

BG_COLOR = "#ffffff"


class MainWindow:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Nhận diện ngôn ngữ ký hiệu hỗ trợ người khiếm thính")
        self.root.geometry("1200x760")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        self.mode = tk.StringVar(value="ASL")

        self.camera = Camera()
        self.predictor = Predictor()
        self.last_predict_time = 0

        self.camera_running = False

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.setup_styles()
        self.create_widgets()
        self.check_model_loading()

    def setup_styles(self):
        """Cấu hình theme + màu nền cho các widget ttk.

        Theme 'clam' cần thiết để một số widget ttk custom màu được,
        nhưng nó cũng đổi màu nền mặc định sang xám be. Ta ép lại toàn
        bộ về trắng (BG_COLOR) để đồng bộ với nền cửa sổ.
        Nút bấm không dùng ttk.Button nữa (không bo góc được) mà dùng
        RoundedButton (Canvas) riêng, xem ui/rounded_button.py.
        """

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(".", background=BG_COLOR)
        style.configure("TFrame", background=BG_COLOR)
        style.configure("TLabelframe", background=BG_COLOR, bordercolor="#d0d0d0")
        style.configure("TLabelframe.Label", background=BG_COLOR, font=("Arial", 11, "bold"))
        style.configure("TLabel", background=BG_COLOR)
        style.configure("TRadiobutton", background=BG_COLOR, font=("Arial", 11))
        style.map("TRadiobutton", background=[("active", BG_COLOR)])
        style.configure("TSeparator", background=BG_COLOR)

    def create_widgets(self):

        # ===========================
        # Tiêu đề
        # ===========================

        title = tk.Label(
            self.root,
            text="NHẬN DIỆN NGÔN NGỮ KÝ HIỆU HỖ TRỢ NGƯỜI KHIẾM THÍNH",
            font=("Arial", 22, "bold"),
            bg=BG_COLOR
        )

        title.pack(pady=15)

        # ===========================
        # Radio Button
        # ===========================

        mode_frame = ttk.Frame(self.root)
        mode_frame.pack(anchor="w", padx=30)

        ttk.Label(
            mode_frame,
            text="Chế độ nhận diện:",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, padx=(0, 20))

        ttk.Radiobutton(
            mode_frame,
            text="ASL Alphabet",
            variable=self.mode,
            value="ASL"
        ).grid(row=0, column=1)

        ttk.Radiobutton(
            mode_frame,
            text="Hand Gesture",
            variable=self.mode,
            value="HAND"
        ).grid(row=0, column=2, padx=20)

        # ===========================
        # Khung giữa
        # ===========================

        center = ttk.Frame(self.root)
        center.pack(fill="both", expand=True, padx=30, pady=20)

        # ===========================
        # Webcam
        # ===========================

        webcam_frame = ttk.LabelFrame(
            center,
            text="Webcam"
        )

        webcam_frame.pack(side="left", padx=(0, 20))

        webcam_frame.config(width=720, height=405)
        webcam_frame.pack_propagate(False)

        self.camera_label = tk.Label(
            webcam_frame,
            bg="black",
            fg="white",
            text="Camera sẽ hiển thị tại đây",
            font=("Arial", 14)
        )

        self.camera_label.pack(fill="both", expand=True)

        # ===========================
        # Kết quả
        # ===========================

        result_frame = ttk.LabelFrame(
            center,
            text="Kết quả nhận diện",
            padding=15
        )

        result_frame.pack(side="left", padx=25, fill="y")

        # Model

        ttk.Label(
            result_frame,
            text="Model",
            font=("Arial", 11)
        ).pack(anchor="w")

        self.model_label = ttk.Label(
            result_frame,
            text="MobileNetV2",
            font=("Arial", 15, "bold")
        )

        self.model_label.pack(anchor="w", pady=5)

        ttk.Separator(result_frame).pack(fill="x", pady=10)

        # Nhãn

        ttk.Label(
            result_frame,
            text="Nhãn",
            font=("Arial", 11)
        ).pack(anchor="w")

        self.result_label = ttk.Label(
            result_frame,
            text="--",
            font=("Arial", 30, "bold")
        )

        self.result_label.pack(anchor="w", pady=5)

        ttk.Separator(result_frame).pack(fill="x", pady=10)

        # Confidence

        ttk.Label(
            result_frame,
            text="Độ tin cậy",
            font=("Arial", 11)
        ).pack(anchor="w")

        self.confidence_label = ttk.Label(
            result_frame,
            text="0 %",
            font=("Arial", 20)
        )

        self.confidence_label.pack(anchor="w", pady=5)

        ttk.Separator(result_frame).pack(fill="x", pady=10)

        # Status

        ttk.Label(
            result_frame,
            text="Trạng thái",
            font=("Arial", 11)
        ).pack(anchor="w")

        self.status_label = ttk.Label(
            result_frame,
            text="Camera đang tắt",
            foreground="red",
            font=("Arial", 11)
        )

        self.status_label.pack(anchor="w")

        # ===========================
        # Button
        # ===========================

        button_frame = tk.Frame(self.root, bg=BG_COLOR)
        button_frame.pack(pady=10)

        RoundedButton(
            button_frame,
            text="▶  Bắt đầu",
            command=self.start_camera,
            btn_color="#2ecc71",
            hover_color="#27ae60",
            bg=BG_COLOR
        ).grid(row=0, column=0, padx=8)

        RoundedButton(
            button_frame,
            text="■  Dừng",
            command=self.stop_camera,
            btn_color="#e74c3c",
            hover_color="#c0392b",
            bg=BG_COLOR
        ).grid(row=0, column=1, padx=8)

        RoundedButton(
            button_frame,
            text="🗑  Xóa kết quả",
            command=self.clear_result,
            btn_color="#f39c12",
            hover_color="#d68910",
            bg=BG_COLOR
        ).grid(row=0, column=2, padx=8)

        RoundedButton(
            button_frame,
            text="✖  Thoát",
            command=self.on_close,
            btn_color="#7f8c8d",
            hover_color="#5f6a6a",
            bg=BG_COLOR
        ).grid(row=0, column=3, padx=8)

    def run(self):
        self.root.mainloop()

    def start_camera(self):
        if self.camera_running:
            return

        self.camera.start()

        # Kiểm tra camera có thực sự mở được không, tránh trường hợp
        # cap khác None nhưng isOpened() = False (camera bị chiếm dụng, lỗi driver...)
        if self.camera.cap is None or not self.camera.cap.isOpened():
            self.status_label.config(
                text="Không thể mở camera",
                foreground="red"
            )
            self.camera.stop()
            return

        self.camera_running = True

        self.status_label.config(
            text="Camera đang bật",
            foreground="green"
        )

        self.update_frame()

    def stop_camera(self):
        self.camera_running = False

        self.camera.stop()

        self.status_label.config(
            text="Camera đang tắt",
            foreground="red"
        )

        self.camera_label.configure(
            image=None,
            text="Camera sẽ hiển thị tại đây",
            bg="black"
        )

        self.camera_label.image = None

    def update_frame(self):
        if not self.camera_running:
            return

        frame = self.camera.read()

        if frame is not None:
            frame = cv2.flip(frame, 1)

            h, w, _ = frame.shape

            # Kích thước khung ROI, tự động thu nhỏ nếu webcam có độ phân giải
            # nhỏ hơn box_width/box_height mặc định (vd 640x480) để tránh toạ độ âm.
            box_width = min(350, w - 20)
            box_height = min(350, h - 20)

            x1 = (w - box_width) // 2
            y1 = (h - box_height) // 2

            x2 = x1 + box_width
            y2 = y1 + box_height

            # Dự đoán nhãn từ ảnh vùng ROI
            current_time = time.time()
            if current_time - self.last_predict_time > 0.15:
                self.last_predict_time = current_time
                if x1 >= 0 and y1 >= 0 and x2 <= w and y2 <= h:
                    roi = frame[y1:y2, x1:x2]
                    label, confidence = self.predictor.predict(roi, mode=self.mode.get())
                    self.result_label.config(text=label)
                    self.confidence_label.config(text=f"{confidence * 100:.1f} %")
                else:
                    # ROI vượt khung hình (webcam quá nhỏ) -> báo rõ thay vì
                    # âm thầm không predict, để dễ debug hơn.
                    self.result_label.config(text="--")
                    self.confidence_label.config(text="ROI ngoài khung hình")

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)

            cv2.putText(
                frame,
                "Dat tay vao khung",
                (x1 + 20, max(y1 - 15, 15)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            image = Image.fromarray(frame)

            w = self.camera_label.winfo_width()
            h = self.camera_label.winfo_height()

            image = self.resize_keep_ratio(image, w, h)

            photo = ImageTk.PhotoImage(image)

            self.camera_label.configure(image=photo, text="")

            self.camera_label.image = photo

        self.root.after(10, self.update_frame)

    def on_close(self):

        self.camera.stop()

        self.root.destroy()

    def resize_keep_ratio(self, image, max_width, max_height):

        w, h = image.size

        scale = min(max_width / w, max_height / h)

        new_w = int(w * scale)
        new_h = int(h * scale)

        return image.resize((new_w, new_h), Image.Resampling.LANCZOS)

    def clear_result(self):
        self.result_label.config(text="--")
        self.confidence_label.config(text="0 %")

    def check_model_loading(self):
        if self.predictor.loading:
            self.status_label.config(
                text="Đang tải mô hình...",
                foreground="orange"
            )
            self.root.after(500, self.check_model_loading)
        else:
            if self.camera_running:
                self.status_label.config(
                    text="Camera đang bật",
                    foreground="green"
                )
            else:
                self.status_label.config(
                    text="Camera đang tắt",
                    foreground="red"
                )