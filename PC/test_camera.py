
import cv2

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Cannot open PC camera")
else:
    print("PC Camera Ready!")

    while True:
        ret, frame = camera.read()

        if not ret:
            print("Cannot receive frame")
            break

        cv2.imshow("PC Camera Test", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

camera.release()
cv2.destroyAllWindows()
