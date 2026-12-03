import cv2
import numpy as np
from hand_tracker import HandTracker, dist
from gestures import is_pinch, is_fist, pinch_point
from teardown import load_gadget

GADGET_KEYS = {ord('1'): "phone", ord('2'): "esp32"}   # press 1 or 2 to switch gadget

cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)
tracker = HandTracker()

gname = "esp32"
parts = load_gadget(gname)

explode, shown = 0.0, 0.0
prev_spread = None
grabbed, gstart, dstart = None, None, None

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    hands = tracker.process(frame)

    # FIST = reset
    if any(is_fist(h) for h in hands):
        explode = 0.0
        for p in parts:
            p.drag[:] = 0
        grabbed = None

    pinching = [h for h in hands if is_pinch(h) and not is_fist(h)]

    if len(pinching) == 2:                     # two-hand pinch = explode
        grabbed = None
        spread = dist(pinch_point(pinching[0]), pinch_point(pinching[1]))
        if prev_spread is not None:
            explode = float(np.clip(explode + (spread - prev_spread) / 300, 0, 1))
        prev_spread = spread
    else:
        prev_spread = None
        if len(pinching) == 1:                 # one-hand pinch = grab part
            pp = pinch_point(pinching[0])
            if grabbed is None:
                for p in reversed(parts):      # top layer first
                    if p.hit(pp, shown):
                        grabbed, gstart, dstart = p, np.array(pp), p.drag.copy()
                        break
            else:
                grabbed.drag = dstart + (np.array(pp) - gstart)
        else:
            grabbed = None

    shown += (explode - shown) * 0.3           # smooth animation

    for p in parts:
        p.draw(frame, shown)

    # hover label (index fingertip, no pinch)
    if hands and not pinching:
        tip = hands[0][8]
        for p in reversed(parts):
            if p.hit(tip, shown):
                cv2.rectangle(frame, (0, 0), (640, 30), (0, 0, 0), -1)
                cv2.putText(frame, f"{p.name}: {p.info}", (10, 21),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
                break

    for h in pinching:
        cv2.circle(frame, pinch_point(h), 10, (0, 255, 0), -1)

    cv2.putText(frame, f"{gname}  explode: {shown:.2f}   [1] phone  [2] esp32  [Esc] quit",
                (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
    cv2.imshow("Teardown", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:
        break
    if key in GADGET_KEYS and GADGET_KEYS[key] != gname:
        gname = GADGET_KEYS[key]
        parts = load_gadget(gname)
        explode = shown = 0.0
        grabbed = None

cap.release()
cv2.destroyAllWindows()
