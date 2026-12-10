
import cv2
import time
import threading
import urllib.request
import numpy as np
from pathlib import Path
from ultralytics import YOLO

# ==========================================
# AI HUMAN DETECTION - DUAL CAMERA SYSTEM
# PC WEBCAM + ESP32-CAM
# ==========================================

# ---------- CAMERA SETTINGS ----------

PC_CAMERA_INDEX = 0

# เปลี่ยนเป็น IP ที่ Arduino IDE แสดงใน Serial Monitor
ESP32_IP = "172.20.10.3"

ESP32_URL = f"http://{ESP32_IP}/stream"

# ---------- YOLO SETTINGS ----------

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "yolov8n.pt"

CONFIDENCE = 0.40
IMAGE_SIZE = 320

# ---------- DISPLAY SETTINGS ----------

CAM_WIDTH = 480
CAM_HEIGHT = 360

# ==========================================
# ESP32 CAMERA READER
# ==========================================

class ESP32Camera:

    def __init__(self, url):

        self.url = url
        self.frame = None
        self.lock = threading.Lock()
        self.running = True
        self.status = "CONNECTING"

        self.thread = threading.Thread(
            target=self.read_stream,
            daemon=True
        )

        self.thread.start()

    def read_stream(self):

        while self.running:

            try:

                print("[ESP32] Connecting:", self.url)

                request = urllib.request.Request(
                    self.url,
                    headers={"User-Agent": "Mozilla/5.0"}
                )

                with urllib.request.urlopen(
                    request,
                    timeout=8
                ) as response:

                    print("[ESP32] Connected!")
                    self.status = "CONNECTED"

                    buffer = bytearray()

                    while self.running:

                        chunk = response.read(1024)

                        if not chunk:
                            raise ConnectionError(
                                "Stream disconnected"
                            )

                        buffer.extend(chunk)

                        while True:

                            start = buffer.find(b"\xff\xd8")

                            if start == -1:

                                if len(buffer) > 1000000:
                                    buffer.clear()

                                break

                            end = buffer.find(
                                b"\xff\xd9",
                                start + 2
                            )

                            if end == -1:

                                if start > 0:
                                    del buffer[:start]

                                break

                            jpg = bytes(
                                buffer[start:end + 2]
                            )

                            del buffer[:end + 2]

                            image = cv2.imdecode(
                                np.frombuffer(
                                    jpg,
                                    dtype=np.uint8
                                ),
                                cv2.IMREAD_COLOR
                            )

                            if image is not None:

                                with self.lock:
                                    self.frame = image

            except Exception as error:

                self.status = "DISCONNECTED"

                print("[ESP32] Error:", error)

                time.sleep(2)

    def get_frame(self):

        with self.lock:

            if self.frame is None:
                return None

            return self.frame.copy()

    def stop(self):

        self.running = False


# ==========================================
# HUMAN DETECTION
# ==========================================

def detect_people(model, frame):

    results = model.predict(
        source=frame,
        classes=[0],
        conf=CONFIDENCE,
        imgsz=IMAGE_SIZE,
        device="cpu",
        verbose=False
    )

    result = results[0]

    output = frame.copy()
    people_count = 0

    for box in result.boxes:

        x1, y1, x2, y2 = map(
            int,
            box.xyxy[0].tolist()
        )

        confidence = float(box.conf[0])

        people_count += 1

        cv2.rectangle(
            output,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        label = f"PERSON {confidence * 100:.0f}%"

        cv2.putText(
            output,
            label,
            (x1, max(20, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 0),
            2
        )

    return output, people_count


# ==========================================
# DISPLAY PANEL
# ==========================================

def create_panel(frame, title, count, status):

    frame = cv2.resize(
        frame,
        (CAM_WIDTH, CAM_HEIGHT)
    )

    # Header
    cv2.rectangle(
        frame,
        (0, 0),
        (CAM_WIDTH, 75),
        (30, 30, 30),
        -1
    )

    cv2.putText(
        frame,
        title,
        (15, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"People detected: {count}",
        (15, 58),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        status,
        (CAM_WIDTH - 150, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (255, 255, 255),
        1
    )

    return frame


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print("=" * 50)
    print("       AI HUMAN DETECTION SYSTEM")
    print("             DUAL CAMERA")
    print("=" * 50)

    # Load YOLO
    print("\n[1] Loading YOLOv8n...")

    if not MODEL_PATH.exists():

        print("[ERROR] yolov8n.pt not found!")
        print("Expected location:", MODEL_PATH)
        return

    model = YOLO(str(MODEL_PATH))

    print("[OK] YOLO model loaded!")

    # Open PC webcam
    print("\n[2] Opening PC Webcam...")

    pc_camera = cv2.VideoCapture(
        PC_CAMERA_INDEX,
        cv2.CAP_DSHOW
    )

    if not pc_camera.isOpened():

        pc_camera.release()

        pc_camera = cv2.VideoCapture(
            PC_CAMERA_INDEX
        )

    if not pc_camera.isOpened():

        print("[ERROR] Cannot open PC Webcam!")
        return

    pc_camera.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        CAM_WIDTH
    )

    pc_camera.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        CAM_HEIGHT
    )

    print("[OK] PC Webcam connected!")

    # Open ESP32 stream reader
    print("\n[3] Connecting ESP32-CAM...")

    esp_camera = ESP32Camera(ESP32_URL)

    print("[OK] ESP32 reader started!")

    # Create window
    window_name = "AI HUMAN DETECTION - DUAL CAMERA"

    cv2.namedWindow(
        window_name,
        cv2.WINDOW_NORMAL
    )

    cv2.resizeWindow(
        window_name,
        CAM_WIDTH * 2,
        CAM_HEIGHT
    )

    # Variables
    pc_count = 0
    esp_count = 0

    pc_result = None
    esp_result = None

    last_detection = 0
    detection_interval = 0.25

    fps = 0
    fps_counter = 0
    fps_start = time.time()

    print("\nSYSTEM READY")
    print("Press Q to exit")
    print("=" * 50)

    try:

        while True:

            # Read PC webcam
            ret, pc_frame = pc_camera.read()

            if not ret:

                print("[ERROR] PC camera frame failed")
                break

            pc_frame = cv2.resize(
                pc_frame,
                (CAM_WIDTH, CAM_HEIGHT)
            )

            # Read ESP32 camera
            esp_frame = esp_camera.get_frame()

            if esp_frame is not None:

                esp_frame = cv2.resize(
                    esp_frame,
                    (CAM_WIDTH, CAM_HEIGHT)
                )

            # Run YOLO periodically to reduce CPU load
            current_time = time.time()

            if current_time - last_detection >= detection_interval:

                # PC detection
                pc_result, pc_count = detect_people(
                    model,
                    pc_frame
                )

                # ESP32 detection
                if esp_frame is not None:

                    esp_result, esp_count = detect_people(
                        model,
                        esp_frame
                    )

                else:

                    esp_result = None
                    esp_count = 0

                last_detection = current_time

            # Calculate FPS
            fps_counter += 1

            if current_time - fps_start >= 1:

                fps = fps_counter / (
                    current_time - fps_start
                )

                fps_counter = 0
                fps_start = current_time

            # PC panel
            if pc_result is None:
                pc_result = pc_frame.copy()

            left_panel = create_panel(
                pc_result,
                "PC WEBCAM",
                pc_count,
                "ONLINE"
            )

            # ESP32 panel
            if esp_frame is not None:

                if esp_result is None:
                    esp_result = esp_frame.copy()

                right_panel = create_panel(
                    esp_result,
                    "ESP32-CAM",
                    esp_count,
                    "ONLINE"
                )

            else:

                right_panel = np.zeros(
                    (CAM_HEIGHT, CAM_WIDTH, 3),
                    dtype=np.uint8
                )

                cv2.putText(
                    right_panel,
                    "ESP32-CAM",
                    (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

                cv2.putText(
                    right_panel,
                    esp_camera.status,
                    (15, 100),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2
                )

                cv2.putText(
                    right_panel,
                    ESP32_IP,
                    (15, 140),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    1
                )

            # Combine panels
            combined = cv2.hconcat(
                [left_panel, right_panel]
            )

            # Show FPS
            cv2.putText(
                combined,
                f"FPS: {fps:.1f}",
                (CAM_WIDTH * 2 - 140, CAM_HEIGHT - 15),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                window_name,
                combined
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q") or key == 27:
                break

    except KeyboardInterrupt:

        print("\nStopped by user.")

    except Exception as error:

        print("[ERROR]", error)

    finally:

        pc_camera.release()
        esp_camera.stop()

        cv2.destroyAllWindows()

        print("System closed.")


# ==========================================
# RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
