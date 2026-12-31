import cv2
import mediapipe as mp
import serial
import time

# CHANGE THIS TO YOUR ARDUINO COM PORT
arduino = serial.Serial("COM3", 9600, timeout=1)
time.sleep(2)

MODEL_PATH = "hand_landmarker.task"

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1
)

def count_fingers(hand, handedness):
    fingers = 0

    # Thumb
    thumb_tip = hand[4]
    thumb_ip = hand[3]

    if handedness == "Right":
        if thumb_tip.x < thumb_ip.x:
            fingers += 1
    else:
        if thumb_tip.x > thumb_ip.x:
            fingers += 1

    # Index, middle, ring and pinky
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]

    for tip, pip in zip(finger_tips, finger_pips):
        if hand[tip].y < hand[pip].y:
            fingers += 1

    return fingers


cap = cv2.VideoCapture(0)

with HandLandmarker.create_from_options(options) as detector:

    while cap.isOpened():

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = int(time.time() * 1000)

        results = detector.detect_for_video(
            mp_image, timestamp
        )

        count = 0

        if results.hand_landmarks:
            hand = results.hand_landmarks[0]
            handedness = results.handedness[0][0].category_name

            count = count_fingers(hand, handedness)

            # Draw hand landmarks
            for point in hand:
                x = int(point.x * frame.shape[1])
                y = int(point.y * frame.shape[0])
                cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)

        # Send finger count to Arduino
        arduino.write(f"{count}\n".encode())

        cv2.putText(
            frame,
            f"Fingers: {count}",
            (30, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 255, 0),
            3
        )

        cv2.imshow("Hand Controlled LEDs", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
arduino.close()
cv2.destroyAllWindows()
