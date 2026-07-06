import os
import cv2
import numpy as np
import threading


class Predictor:

    def __init__(self):
        # Đường dẫn tới các file model
        self.model_asl_path = "models/mobilenet_asl.keras"
        self.model_hand_path = "models/mobilenet_hand.keras"

        self.model_asl = None
        self.model_hand = None
        self.loading = True

        # Nhãn mặc định cho ASL (thường là 29 nhãn: A-Z, del, nothing, space)
        self.asl_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', 'del', 'nothing', 'space']

        # Nhãn cử chỉ tay (leapGestRecog) - thứ tự phải khớp đúng thứ tự lớp lúc train.
        # image_dataset_from_directory luôn sort theo tên thư mục (bảng chữ cái),
        # nên thứ tự đúng là 01_palm -> 10_down như dưới đây, KHÔNG phải "Gesture i".
        self.hand_labels_default = [
            "01_palm", "02_l", "03_fist", "04_fist_moved", "05_thumb",
            "06_index", "07_ok", "08_palm_moved", "09_c", "10_down"
        ]
        self.hand_labels = []

        # Khởi chạy luồng tải mô hình ngầm
        threading.Thread(target=self._load_models_async, daemon=True).start()

    def _load_models_async(self):
        try:
            print("Importing tensorflow in background...")
            import tensorflow as tf
            print("TensorFlow imported. Loading models...")

            # Tải mô hình ASL
            if os.path.exists(self.model_asl_path):
                try:
                    self.model_asl = tf.keras.models.load_model(self.model_asl_path)
                    print("Loaded mobilenet_asl.keras successfully.")
                    
                    num_classes = self.model_asl.output_shape[-1]
                    if num_classes == 29:
                        self.asl_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', 'del', 'nothing', 'space']
                    elif num_classes == 26:
                        self.asl_labels = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
                    else:
                        self.asl_labels = [f"Class {i}" for i in range(num_classes)]
                except Exception as e:
                    print(f"Error loading {self.model_asl_path}: {e}")
            else:
                print(f"Warning: {self.model_asl_path} not found.")

            # Tải mô hình Hand
            if os.path.exists(self.model_hand_path):
                try:
                    self.model_hand = tf.keras.models.load_model(self.model_hand_path)
                    print("Loaded mobilenet_hand.keras successfully.")
                    
                    num_classes = self.model_hand.output_shape[-1]
                    if num_classes == len(self.hand_labels_default):
                        self.hand_labels = self.hand_labels_default
                    else:
                        self.hand_labels = [f"Gesture {i}" for i in range(num_classes)]
                except Exception as e:
                    print(f"Error loading {self.model_hand_path}: {e}")
            else:
                print(f"Warning: {self.model_hand_path} not found.")
        except Exception as e:
            print(f"Error loading packages or models: {e}")
        finally:
            self.loading = False
            print("Background model loading finished.")

    def preprocess(self, image):
        """Tiền xử lý ảnh vùng ROI từ webcam.
        - Chuyển màu sang RGB.
        - Resize về 224x224 (kích thước MobileNetV2 mặc định).
        - Giữ nguyên ảnh ở thang [0, 255] (KHÔNG tự normalize về [-1,1] ở đây).
          Model đã có sẵn lớp preprocess_input (mobilenet_v2.preprocess_input) ngay
          bên trong kiến trúc (xem build_mobilenetv2 ở Bước 3) để tự scale đúng.
          Nếu normalize thủ công ở đây nữa, ảnh sẽ bị preprocess 2 lần liên tiếp
          -> gần như toàn bộ giá trị pixel dồn về -1, model sẽ dự đoán sai/ngẫu nhiên.
        - Thêm chiều batch (batch dimension).
        """
        image_resized = cv2.resize(image, (224, 224))
        image_rgb = cv2.cvtColor(image_resized, cv2.COLOR_BGR2RGB)
        image_float = image_rgb.astype(np.float32)
        image_batch = np.expand_dims(image_float, axis=0)
        return image_batch

    def predict(self, image, mode="ASL"):
        """Dự đoán nhãn từ ảnh vùng ROI đầu vào."""
        if self.loading:
            return "Đang tải model...", 0.0

        model = self.model_asl if mode == "ASL" else self.model_hand
        labels = self.asl_labels if mode == "ASL" else self.hand_labels

        if model is None:
            return "Model not loaded", 0.0

        try:
            input_data = self.preprocess(image)
            preds = model.predict(input_data, verbose=0)
            class_idx = np.argmax(preds[0])
            confidence = float(preds[0][class_idx])

            label = labels[class_idx] if class_idx < len(labels) else f"Unknown ({class_idx})"
            return label, confidence
        except Exception as e:
            print(f"Error during prediction: {e}")
            return "Error", 0.0