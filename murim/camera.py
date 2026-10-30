"""Webcam gesture source running in a background thread.

cv2 and mediapipe are imported inside the thread so this module (and its
tests) can be imported without them.
"""
import threading
import time

from .gestures import actions_from_landmarks, classify_pose


class LatestActions:
    """Thread-safe holder for the most recent action set, with staleness."""

    def __init__(self, stale_after=0.5, clock=time.monotonic):
        self._lock = threading.Lock()
        self._actions = set()
        self._stamp = None
        self.stale_after = stale_after
        self._clock = clock

    def set(self, actions):
        with self._lock:
            self._actions = set(actions)
            self._stamp = self._clock()

    def get(self) -> set:
        with self._lock:
            if self._stamp is None or self._clock() - self._stamp > self.stale_after:
                return set()
            return set(self._actions)


class GestureCamera:
    def __init__(self, index=0):
        self.index = index
        self.latest = LatestActions()
        self.status = "stopped"      # "starting", "running" or "failed: ..."
        self.fps = 0.0
        self.hand_seen = False
        self.pose = "-"
        self._stop = threading.Event()
        self._thread = None

    @property
    def ok(self) -> bool:
        return self.status == "running"

    def start(self):
        self.status = "starting"
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)
        if not self.status.startswith("failed"):
            self.status = "stopped"

    def actions(self) -> set:
        return self.latest.get()

    def _run(self):
        try:
            import cv2
            import mediapipe as mp

            hands = mp.solutions.hands.Hands(
                max_num_hands=1,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.5,
            )
            cap = cv2.VideoCapture(self.index)
            if not cap.isOpened():
                self.status = "failed: webcam did not open"
                return
            self.status = "running"
            frames, t0 = 0, time.monotonic()
            while not self._stop.is_set():
                ok, frame = cap.read()
                if not ok:
                    self.status = "failed: frame read failed"
                    break
                frame = cv2.flip(frame, 1)       # mirror: landmarks come out mirrored
                result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                if result.multi_hand_landmarks:
                    lm = [(p.x, p.y) for p in result.multi_hand_landmarks[0].landmark]
                    self.hand_seen = True
                    self.pose = classify_pose(lm)
                    self.latest.set(actions_from_landmarks(lm))
                else:
                    self.hand_seen = False
                    self.pose = "-"
                    self.latest.set(set())
                frames += 1
                self.fps = frames / (time.monotonic() - t0)
            cap.release()
            hands.close()
        except Exception as exc:  # report any failure so the game can fall back
            self.status = f"failed: {type(exc).__name__}: {exc}"