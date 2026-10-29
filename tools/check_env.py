"""Reports Python/OS/hardware and which game dependencies are importable."""
import importlib
import os
import platform
import sys


def try_import(name):
    try:
        mod = importlib.import_module(name)
        return f"OK  {getattr(mod, '__version__', 'version unknown')}"
    except Exception as exc:  # report any failure, not just ImportError
        return f"MISSING/FAILED ({type(exc).__name__}: {exc})"


def probe_webcams(max_index=3):
    try:
        import cv2
    except Exception:
        return "skipped (opencv not installed yet)"
    found = []
    for i in range(max_index):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ok, frame = cap.read()
            found.append(f"index {i}: opened, frame read={'yes' if ok else 'NO'}")
        cap.release()
    return "; ".join(found) if found else "no webcam opened on indices 0-2"


print("Python      :", sys.version.replace("\n", " "))
print("Executable  :", sys.executable)
print("OS          :", platform.platform())
print("Machine     :", platform.machine(), "| CPU cores:", os.cpu_count())
for pkg in ("pygame", "pytest", "cv2", "mediapipe", "numpy"):
    print(f"{pkg:<12}:", try_import(pkg))
print("Webcams     :", probe_webcams())