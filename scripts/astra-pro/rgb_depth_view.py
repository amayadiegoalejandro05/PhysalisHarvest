import argparse
import json
import os
import time
from pathlib import Path
import cv2
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--seconds", type=float)
parser.add_argument("--capture-pids", nargs=2, type=int, default=())
parser.add_argument("--calibration", type=Path)
args = parser.parse_args()
if args.calibration:
    cal = json.loads(args.calibration.read_text(encoding="utf-8"))
    matrix = np.asarray(cal["proyeccion_depth_a_rgb"], dtype=float)
    intrinsics = cal.get("intrinsecos_depth_fx_fy_cx_cy")
    if intrinsics is None:
        intrinsics = np.loadtxt(args.output / "intrinsecos-depth.txt")
    fx, fy, cx, cy = intrinsics
    if matrix.shape != (3, 4) or not np.isfinite(matrix).all() or min(fx, fy) <= 0:
        raise ValueError("Calibración inválida")
    ygrid, xgrid = np.indices((480, 640), dtype=np.float32)
    rays = np.stack(((xgrid - cx) / fx, (ygrid - cy) / fy, np.ones_like(xgrid)), axis=-1)
    projection_rays = rays @ matrix[:, :3].astype(np.float32).T



def project_depth(depth):
    valid = depth > 0
    z = depth[valid]
    homogeneous = projection_rays[valid] * (z[:, None] * 0.001)
    homogeneous += matrix[:, 3].astype(np.float32)
    forward = homogeneous[:, 2] > 1e-6
    homogeneous = homogeneous[forward]
    uv = np.rint(homogeneous[:, :2] / homogeneous[:, 2:3]).astype(np.int32)
    inside = ((uv >= (0, 0)) & (uv < (640, 480))).all(axis=1)
    uv = uv[inside]
    image = np.full(480 * 640, 65536, dtype=np.int32)
    np.minimum.at(image, uv[:, 1] * 640 + uv[:, 0], z[forward][inside])
    image[image == 65536] = 0
    return image.reshape(480, 640)


WIDTH, HEIGHT, PANEL_WIDTH = 640, 480, 280
LIMIT_MM, STEP_MM = 8000, 50
PALETTES = (
    ("Turbo", cv2.COLORMAP_TURBO),
    ("Viridis", cv2.COLORMAP_VIRIDIS),
    ("Ocean", cv2.COLORMAP_OCEAN),
    ("Gris", None),
)
TRACKS = {"opacity": 130, "near": 194, "far": 258}
TRACK_LEFT, TRACK_RIGHT = 24, 255
TITLE = "Astra Pro"
TEXT = (239, 237, 229)
MUTED = (190, 174, 155)
ACCENT = (209, 216, 106)


def text(image, label, x, y, size=.46, color=TEXT):
    cv2.putText(image, label, (x, y), cv2.FONT_HERSHEY_SIMPLEX, size, color, 1, cv2.LINE_AA)


class Panel:
    def __init__(self):
        self.reset()
        self.overlay = True
        self.preview_width = WIDTH
        self.cursor = None
        self.dragging = None

    def reset(self):
        self.opacity = 45
        self.near = 0
        self.far = 3000
        self.palette = 0

    def colors(self, intensity):
        _, palette = PALETTES[self.palette]
        if palette is None:
            return cv2.cvtColor(intensity, cv2.COLOR_GRAY2BGR)
        return cv2.applyColorMap(intensity, palette)

    def adjust(self, name, x):
        ratio = np.clip((x - TRACK_LEFT) / (TRACK_RIGHT - TRACK_LEFT), 0, 1)
        if name == "opacity":
            self.opacity = round(ratio * 100)
        else:
            value = round(ratio * LIMIT_MM / STEP_MM) * STEP_MM
            if name == "near":
                self.near = min(value, self.far - STEP_MM)
            else:
                self.far = max(value, self.near + STEP_MM)

    def mouse(self, event, x, y, flags, userdata):
        self.cursor = (x, y) if x < WIDTH and y < HEIGHT else None
        local = x - self.preview_width
        if event == cv2.EVENT_LBUTTONUP:
            self.dragging = None
        if event == cv2.EVENT_LBUTTONDOWN and TRACK_LEFT - 8 <= local <= TRACK_RIGHT + 8:
            for name, row in TRACKS.items():
                if abs(y - row) <= 12:
                    self.dragging = name
                    self.adjust(name, local)
                    return
            if 299 <= y <= 331:
                self.palette = (self.palette + 1) % len(PALETTES)
            elif 388 <= y <= 422:
                self.overlay = not self.overlay
            elif 431 <= y <= 460:
                self.reset()
        if event == cv2.EVENT_MOUSEMOVE and flags & cv2.EVENT_FLAG_LBUTTON and self.dragging:
            self.adjust(self.dragging, local)

    def render(self, mode):
        image = np.full((HEIGHT, PANEL_WIDTH, 3), (39, 33, 27), dtype=np.uint8)
        text(image, "Astra Pro", 24, 34, .83)
        text(image, mode, 24, 59, .41, MUTED)
        for key, label, suffix, limit in (
            ("opacity", "Opacidad", "%", 100),
            ("near", "Distancia minima", " mm", LIMIT_MM),
            ("far", "Distancia maxima", " mm", LIMIT_MM),
        ):
            row = TRACKS[key]
            value = getattr(self, key)
            text(image, f"{label}  {value}{suffix}", 24, row - 17)
            cv2.line(image, (TRACK_LEFT, row), (TRACK_RIGHT, row), (105, 88, 73), 3, cv2.LINE_AA)
            knob = round(TRACK_LEFT + value * (TRACK_RIGHT - TRACK_LEFT) / limit)
            cv2.line(image, (TRACK_LEFT, row), (knob, row), ACCENT, 3, cv2.LINE_AA)
            cv2.circle(image, (knob, row), 7, ACCENT, -1, cv2.LINE_AA)
        cv2.rectangle(image, (24, 299), (255, 331), (60, 50, 39), -1)
        text(image, f"Paleta: {PALETTES[self.palette][0]}  >", 34, 320)
        gradient = np.tile(np.linspace(0, 255, 232, dtype=np.uint8), (10, 1))
        image[342:352, 24:256] = self.colors(gradient)
        text(image, str(self.near), 24, 370, .4, MUTED)
        text(image, f"{self.far} mm", 188, 370, .4, MUTED)
        cv2.rectangle(image, (24, 388), (255, 422), (60, 50, 39), -1)
        text(image, "Vista: " + ("Superpuesta" if self.overlay else "Lado a lado") + "  >", 34, 410)
        cv2.rectangle(image, (24, 431), (255, 460), (60, 50, 39), -1)
        text(image, "Restablecer ajustes", 34, 451)
        return image


panel = Panel()
end = None if args.seconds is None else time.monotonic() + args.seconds
shown = 0
mode = "DLT historico" if args.calibration else "Registro nativo sin validar"
cv2.namedWindow(TITLE)
cv2.setMouseCallback(TITLE, panel.mouse)
try:
    while end is None or time.monotonic() < end:
        try:
            for pid in args.capture_pids:
                os.kill(pid, 0)
        except ProcessLookupError:
            raise SystemExit("Se detuvo un flujo. Consulta rgb.log y depth.log en la carpeta de capturas.")
        try:
            payload = (args.output / ".preview-rgb.jpg").read_bytes()
            rgb = cv2.imdecode(np.frombuffer(payload, dtype=np.uint8), cv2.IMREAD_COLOR)
            depth = np.fromfile(args.output / ".preview-depth.u16le", dtype="<u2")
        except FileNotFoundError:
            time.sleep(.05)
            continue
        if rgb is None or rgb.shape[:2] != (HEIGHT, WIDTH) or depth.size != WIDTH * HEIGHT:
            time.sleep(.05)
            continue
        depth = depth.reshape(HEIGHT, WIDTH)
        if args.calibration:
            depth = project_depth(depth)
        depth = cv2.flip(depth, 1)
        visible = (depth > 0) & (depth >= panel.near) & (depth <= panel.far)
        scale = 255 / (panel.far - panel.near)
        intensity = ((np.clip(depth, panel.near, panel.far) - panel.near) * scale).astype(np.uint8)
        view = panel.colors(intensity)
        view[~visible] = 0
        if panel.overlay:
            preview = rgb.copy()
            alpha = panel.opacity / 100
            preview[visible] = cv2.addWeighted(rgb, 1 - alpha, view, alpha, 0)[visible]
        else:
            preview = np.hstack((rgb, view))
            text(preview, "RGB", 14, 25, .6)
            text(preview, "Depth", WIDTH + 14, 25, .6)
        if panel.cursor is not None:
            x, y = panel.cursor
            z = int(depth[y, x])
            reading = f"Z axial: {z} mm" if z else "Sin profundidad en este pixel"
            cv2.drawMarker(preview, (x, y), (255, 255, 255), cv2.MARKER_CROSS, 13, 1)
            cv2.rectangle(preview, (8, 448), (305, 477), (24, 20, 18), -1)
            text(preview, reading, 16, 468)
        panel.preview_width = preview.shape[1]
        mosaic = np.hstack((preview, panel.render(mode)))
        cv2.imshow(TITLE, mosaic)
        shown += 1
        if shown == 20:
            cv2.imwrite(str(args.output / "vista-inicial.png"), mosaic)
        key = cv2.waitKey(40) & 0xFF
        if key in (ord("o"), ord("O")):
            panel.overlay = not panel.overlay
        elif key in (ord("s"), ord("S")):
            cv2.imwrite(str(args.output / f"vista-{shown}.png"), mosaic)
        elif key == 27 or cv2.getWindowProperty(TITLE, cv2.WND_PROP_VISIBLE) < 1:
            break
finally:
    cv2.destroyAllWindows()
    print(f"OpenCV {cv2.__version__}: {shown} iteraciones de vista previa", flush=True)
