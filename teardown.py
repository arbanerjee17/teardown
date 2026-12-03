import os
import cv2
import numpy as np

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

def overlay(frame, img, x, y):
    h, w = img.shape[:2]
    fh, fw = frame.shape[:2]
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, fw), min(y + h, fh)
    if x1 <= x0 or y1 <= y0:
        return
    crop = img[y0 - y:y1 - y, x0 - x:x1 - x]
    a = crop[:, :, 3:4] / 255.0
    roi = frame[y0:y1, x0:x1]
    roi[:] = (crop[:, :, :3] * a + roi * (1 - a)).astype(np.uint8)

class Part:
    def __init__(self, name, info, img, direction):
        self.name, self.info, self.img = name, info, img
        self.dir = np.array(direction, dtype=float)
        self.drag = np.zeros(2)

    def pos(self, explode, center=(320, 240)):
        h, w = self.img.shape[:2]
        home = np.array([center[0] - w / 2, center[1] - h / 2])
        p = home + self.dir * explode * 150 + self.drag
        return int(p[0]), int(p[1])

    def hit(self, point, explode):
        x, y = self.pos(explode)
        lx, ly = point[0] - x, point[1] - y
        h, w = self.img.shape[:2]
        return 0 <= lx < w and 0 <= ly < h and self.img[ly, lx, 3] > 20

    def draw(self, frame, explode):
        x, y = self.pos(explode)
        overlay(frame, self.img, x, y)

def _placeholder(name, color):
    img = np.zeros((200, 200, 4), np.uint8)
    img[:, :, :3] = color
    img[:, :, 3] = 230
    cv2.rectangle(img, (0, 0), (199, 199), (255, 255, 255, 255), 2)
    cv2.putText(img, name[:10], (8, 100), cv2.FONT_HERSHEY_SIMPLEX,
                0.5, (255, 255, 255, 255), 1)
    return img

# Each gadget: folder name + parts listed BOTTOM layer first, TOP layer last
# (file name without .png, label, info text, explode direction (x, y))
GADGETS = {
    "phone": ("phone", 1.0, [
        ("screen",      "Display",     "Display: shows the image, with touch layer on top.", (1.2, 0)),
        ("motherboard", "Motherboard", "Main PCB: SoC, RAM, storage, modem.",                (0.4, 0)),
        ("battery",     "Battery",     "Li-ion battery: powers the phone.",                  (-0.4, 0)),
        ("back_cover",  "Back cover",  "Back cover: protects internals.",                    (-1.2, 0)),
    ]),
    "esp32": ("esp32", 0.8, [
        ("devkit_pcb",  "DevKit PCB",    "DevKit PCB: board that routes every GPIO to the pin headers.",        (0.0, 0.95)),
        ("power_usb",   "USB + Power",   "Micro-USB, CP2102 USB-UART bridge, 3.3V regulator, EN/BOOT buttons.", (-0.95, 0.35)),
        ("pin_headers", "Pin headers",   "2x19 headers: GPIO, ADC, touch, SPI, I2C, UART, 3V3, 5V, GND.",       (0.0, 0.45)),
        ("module_pcb",  "WROOM module",  "ESP32-WROOM-32 module PCB: flash, 40MHz crystal, antenna trace.",      (0.55, -0.05)),
        ("esp32_soc",   "ESP32 SoC",     "ESP32 SoC: dual-core Xtensa LX6 240MHz, Wi-Fi + Bluetooth radio.",    (0.15, -0.5)),
        ("shield_can",  "Shield can",    "Metal shield: blocks RF noise and protects the chip.",                (-0.35, -0.9)),
    ]),
}

def _find(folder, name):
    for base in (os.path.join(ASSETS, folder), ASSETS):   # also accepts files dropped straight in assets/
        path = os.path.join(base, name + ".png")
        if os.path.exists(path):
            return path
    return None

def load_gadget(key):
    folder, scale, spec = GADGETS[key]
    print(f"--- Loading {key} from {os.path.join(ASSETS, folder)}")
    parts = []
    for fname, label, info, d in spec:
        path = _find(folder, fname)
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED) if path else None
        if img is None:
            print(f"[MISSING] {fname}.png -> using placeholder")
            img = _placeholder(fname, (120, 120, 120))
        elif img.ndim < 3 or img.shape[2] != 4:
            print(f"[NO TRANSPARENCY] {fname}.png -> using placeholder")
            img = _placeholder(fname, (120, 120, 120))
        else:
            print(f"[OK] {fname}: {img.shape[1]}x{img.shape[0]}")
            if scale != 1.0:
                img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        parts.append(Part(label, info, img, d))
    return parts

def load_phone():
    return load_gadget("phone")
