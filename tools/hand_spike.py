"""Standalone test: webcam + MediaPipe hand landmarks. Press q to quit."""
import time

import cv2
import mediapipe as mp

hands = mp.solutions.hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.5,
)
drawer = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Webcam failed to open")

frames, t0 = 0, time.time()
while True:
    ok, frame = cap.read()
    if not ok:
        print("Frame read failed")
        break
    frame = cv2.flip(frame, 1)                       # mirror view
    result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    detected = bool(result.multi_hand_landmarks)
    if detected:
        drawer.draw_landmarks(frame, result.multi_hand_landmarks[0],
                              mp.solutions.hands.HAND_CONNECTIONS)
    frames += 1
    fps = frames / (time.time() - t0)
    label = f"FPS {fps:.1f} | hand: {'YES' if detected else 'no'}"
    cv2.putText(frame, label, (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.9, (0, 255, 0), 2)
    cv2.imshow("hand spike", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()