import argparse
import csv
import json
import os
import time
from pathlib import Path
import cv2
import numpy as np

try:
    from robot_vision_xyz.geometry import original_pixels, pair_is_valid, select_xyz
    from robot_vision_xyz.transport import PointPublisher
    import rclpy
except ImportError:
    PointPublisher = None

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--seconds", type=float)
parser.add_argument("--capture-pids", nargs=2, type=int, default=())
parser.add_argument("--calibration", type=Path)
parser.add_argument("--source", choices=("live", "replay", "synthetic"), default="live")
parser.add_argument("--skew-ms", type=int, default=75)
parser.add_argument("--age-ms", type=int, default=350)
args = parser.parse_args()
if args.skew_ms < 0 or args.age_ms <= 0:
    parser.error("Los límites temporales deben ser positivos")
if args.source == "synthetic" and PointPublisher is None:
    parser.error("Activa el entorno del paquete ROS 2 para el modo sintético")
if args.source == "synthetic":
    fx = fy = 600.
    cx, cy = 319.5, 239.5
    matrix = np.array([[fx, 0, cx, 0], [0, fy, cy, 0], [0, 0, 1, 0]])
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
        self.selection = None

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
        if event == cv2.EVENT_LBUTTONDOWN and self.cursor is not None:
            self.selection = self.cursor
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
node = None
if PointPublisher is not None:
    rclpy.init(args=[])
    node = PointPublisher()
frame = f"astra_{args.source}_depth_optical_frame"
last_result = ""
if args.source != "live":
    args.output.mkdir(parents=True, exist_ok=True)
if args.source == "replay":
    def sample_paths(kind, extension):
        with (args.output / f"{kind}.csv").open(newline="") as stream:
            stamps = {int(row["attempt"]): int(row["host_monotonic_ns"])
                      for row in csv.DictReader(stream) if row["host_monotonic_ns"]}
        return [(stamps[int(path.stem.split("-")[-1])], path)
                for path in args.output.glob(f"{kind}-*.{extension}")
                if int(path.stem.split("-")[-1]) in stamps]

    rgb_paths = sample_paths("rgb", "jpg")
    depth_paths = sample_paths("depth", "u16le")
    if not rgb_paths or not depth_paths:
        parser.error("La reproducción requiere originales y CSV de ambos flujos")
    rgb_record, depth_record = min(
        ((rgb_sample, depth_sample) for rgb_sample in rgb_paths for depth_sample in depth_paths),
        key=lambda pair: abs(pair[0][0] - pair[1][0]),
    )
    recorded_skew = rgb_record[0] - depth_record[0]
    print(f"Replay: {rgb_record[1].name}, {depth_record[1].name}; desfase {recorded_skew / 1e6:.2f} ms",
          flush=True)
    replay_rgb = cv2.imread(str(rgb_record[1]))
    replay_depth = np.fromfile(depth_record[1], dtype="<u2")
if args.source == "synthetic":
    pattern = np.zeros((HEIGHT, WIDTH), dtype=np.uint16)
    pattern[95:385, 100:400] = 850
    pattern[145:295, 410:575] = 1300
    synthetic_rgb = np.full((HEIGHT, WIDTH, 3), (95, 91, 75), np.uint8)
    cv2.rectangle(synthetic_rgb, (WIDTH-400, 95), (WIDTH-101, 384), (185, 190, 225), -1)
    cv2.rectangle(synthetic_rgb, (WIDTH-575, 145), (WIDTH-411, 294), (90, 190, 120), -1)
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
            if args.source == "synthetic":
                rgb, depth = synthetic_rgb, pattern
                rgb_stamp = depth_stamp = time.time_ns()
            elif args.source == "replay":
                rgb, depth = replay_rgb, replay_depth
                now = time.time_ns()
                rgb_stamp = now + min(recorded_skew, 0)
                depth_stamp = now - max(recorded_skew, 0)
            else:
                with (args.output / ".preview-rgb.jpg").open("rb") as stream:
                    rgb_stamp = os.fstat(stream.fileno()).st_mtime_ns
                    rgb = cv2.imdecode(np.frombuffer(stream.read(), np.uint8), cv2.IMREAD_COLOR)
                with (args.output / ".preview-depth.u16le").open("rb") as stream:
                    depth_stamp = os.fstat(stream.fileno()).st_mtime_ns
                    depth = np.fromfile(stream, dtype="<u2")
        except FileNotFoundError:
            time.sleep(.05)
            continue
        if rgb is None or rgb.shape[:2] != (HEIGHT, WIDTH) or depth.size != WIDTH * HEIGHT:
            time.sleep(.05)
            continue
        raw = depth.reshape(HEIGHT, WIDTH)
        source = None
        if node is not None and (args.calibration or args.source == "synthetic"):
            source = original_pixels(raw, matrix, (fx, fy, cx, cy), True)
            depth = np.zeros_like(raw)
            valid = source >= 0
            depth[valid] = raw.flat[source[valid]]
        else:
            depth = project_depth(raw) if args.calibration else raw
            depth = cv2.flip(depth, 1)
        if node is not None:
            rclpy.spin_once(node, timeout_sec=0)
        if panel.selection is not None:
            x, y = panel.selection
            panel.selection = None
            if source is None:
                last_result = "XYZ requiere ROS 2 y DLT"
            elif not pair_is_valid(rgb_stamp, depth_stamp, time.time_ns(),
                                   args.skew_ms * 10**6, args.age_ms * 10**6):
                last_result = "Par antiguo o fuera de ventana"
            else:
                selected = select_xyz(source, raw, (fx, fy, cx, cy), x, y)
                if selected is None:
                    last_result = "Pixel sin Depth valido"
                else:
                    xyz, pixel = selected
                    node.publish_xyz(xyz, frame, depth_stamp)
                    last_result = "XYZ: " + " / ".join(f"{v:.3f}" for v in xyz) + " m"
                    print(f"{args.source} RGB=({x},{y}) Depth={pixel} {last_result}", flush=True)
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
        sidebar = panel.render(mode)
        peers = node.output.get_subscription_count() if node is not None else 0
        status = f"ROS 2: {peers} receptor(es)" if node is not None else "ROS 2: inactivo"
        text(sidebar, f"{args.source} | {status}", 24, 78, .42, MUTED)
        if last_result:
            text(preview, last_result, 16, 420, .48)
        mosaic = np.hstack((preview, sidebar))
        cv2.imshow(TITLE, mosaic)
        shown += 1
        if shown == 20 and args.source == "live":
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
    if node is not None:
        node.destroy_node()
        rclpy.shutdown()
    print(f"OpenCV {cv2.__version__}: {shown} iteraciones de vista previa", flush=True)
