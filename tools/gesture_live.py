"""Prints live gesture output for 30 seconds. Ctrl-C to stop early."""
import time

from murim.camera import GestureCamera

cam = GestureCamera()
cam.start()
try:
    end = time.time() + 30
    while time.time() < end:
        names = ",".join(sorted(a.name for a in cam.actions())) or "-"
        print(f"{cam.status:<10} fps={cam.fps:5.1f} hand={'Y' if cam.hand_seen else 'n'} "
              f"pose={cam.pose:<6} actions={names}")
        time.sleep(0.25)
finally:
    cam.stop()