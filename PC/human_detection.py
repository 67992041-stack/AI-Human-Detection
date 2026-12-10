
import cv2
import time
from ultralytics import YOLO

# ==========================================
# AI HUMAN DETECTION
# PC WEBCAM ONLY
# ==========================================

CAMERA_INDEX = 0
MODEL_PATH = "yolov8n.pt"
CONFIDENCE = 0.40
IMAGE_SIZE = 320

def main():

    print("=" * 45)
    print("       AI HUMAN DETECTION")
    print("          PC WEBCAM")
    print("=" * 45)

    # 1. Load YOLO model
    print("\nLoading YOLOv8n model...")

    try:
        model = YOLO(MODEL_PATH)
        print("YOLO model loaded successfully!")

    except Exception as error:
        print("Model error:", error)
        return

    # 2. Open PC camera
    print("\nOpening PC Webcam...")

    camera = cv2.VideoCapture(
        CAMERA_INDEX,
        cv2.CAP_DSHOW
    )

    if not camera.isOpened():
        print("DirectShow failed. Trying default camera backend...")
        camera.release()
        camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():
        print("ERROR: Cannot open PC Webcam!")
        return

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    # Request MJPG if supported by the camera
    camera.set(
        cv2.CAP_PROP_FOURCC,
        cv2.VideoWriter_fourcc(*"MJPG")
    )

    print("PC Webcam connected!")

    # 3. Create display window
    window_name = "AI HUMAN DETECTION - PC CAMERA"

    cv2.namedWindow(
        window_name,
        cv2.WINDOW_NORMAL
    )

    cv2.resizeWindow(window_name, 800, 600)

    previous_time = time.time()
    fps = 0

    print("\nAI HUMAN DETECTION READY")
    print("Detecting: PERSON")
    print("Press Q to exit")

    try:

        while True:

            # Read camera frame
            ret, frame = camera.read()

            if not ret or frame is None:
                print("Cannot receive camera image!")
                break

            # Copy original image
            output = frame.copy()

            # Run YOLO on PC CPU
            results = model.predict(
                source=frame,
                classes=[0],
                conf=CONFIDENCE,
                imgsz=IMAGE_SIZE,
                device="cpu",
                verbose=False
            )

            # Count people
            person_count = 0

            # Draw bounding boxes
            for box in results[0].boxes:

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                confidence = float(box.conf[0])
                person_count += 1

                cv2.rectangle(
                    output,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2
                )

                label = f"PERSON {confidence * 100:.1f}%"

                cv2.putText(
                    output,
                    label,
                    (x1, max(25, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

            # Calculate FPS
            current_time = time.time()
            elapsed = current_time - previous_time

            if elapsed > 0:
                fps = 1.0 / elapsed

            previous_time = current_time

            # Information panel
            height, width = output.shape[:2]

            cv2.rectangle(
                output,
                (0, 0),
                (width, 85),
                (30, 30, 30),
                -1
            )

            cv2.putText(
                output,
                "AI HUMAN DETECTION",
                (15, 32),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

            cv2.putText(
                output,
                f"People detected: {person_count}",
                (15, 68),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                output,
                f"FPS: {fps:.1f}",
                (width - 130, 68),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            # Show camera and AI result
            cv2.imshow(window_name, output)

            # Exit with Q or ESC
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q") or key == 27:
                break

    except KeyboardInterrupt:
        print("\nStopped by user.")

    except Exception as error:
        print("\nDetection error:", error)

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("AI Human Detection stopped.")

if __name__ == "__main__":
    main()
