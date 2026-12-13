"""Anota cuatro poses de una caja y usa el ajuste DLT del antecedente."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np

from calibrar_con_caja import cargar_pose


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("session", type=Path)
    parser.add_argument("calibration", type=Path)
    args = parser.parse_args()
    root = args.session
    k = np.loadtxt(root / "intrinsecos-depth.txt")
    poses = []
    points = []
    frozen = None
    window = "Calibracion Astra Pro"

    def click(event, x, y, flags, userdata):
        if event != cv2.EVENT_LBUTTONDOWN or frozen is None or len(points) >= 8:
            return
        if (len(points) < 4 and x < 640) or (len(points) >= 4 and x >= 640):
            points.append((x, y))

    cv2.namedWindow(window)
    cv2.setMouseCallback(window, click)
    try:
        while len(poses) < 4:
            if frozen is None:
                rgb = cv2.imread(str(root / ".preview-rgb.jpg"))
                depth = np.fromfile(root / ".preview-depth.u16le", dtype="<u2").reshape(480, 640)
                if rgb is None:
                    time.sleep(0.05)
                    continue
            else:
                rgb, depth = frozen
            # Use a narrow preview band around the box for clearer edges.
            scaled = (np.clip(depth.astype(float), 500, 1800) - 500) * (255 / 1300)
            colored = cv2.applyColorMap(scaled.astype("uint8"), cv2.COLORMAP_TURBO)
            colored[depth == 0] = 0
            view = np.hstack((rgb, colored))
            for n, point in enumerate(points):
                cv2.circle(view, point, 4, (255, 255, 255), -1)
                cv2.putText(view, str(n % 4 + 1), (point[0] + 4, point[1]), 0, .5, (255, 255, 255), 1)
            stage = "validacion" if len(poses) == 3 else "ajuste"
            if frozen is None:
                hint = "Inmoviliza la caja y pulsa C para capturar"
            elif len(points) < 4:
                hint = "Marca esquinas RGB: sup. izq., sup. der., inf. der., inf. izq."
            elif len(points) < 8:
                hint = "Marca las mismas esquinas en Depth, en el mismo orden"
            else:
                hint = "Enter: aceptar pose | R: repetir"
            cv2.putText(view, f"Pose {len(poses) + 1}/4 ({stage}) | {hint}", (12, 25),
                        0, .58, (255, 255, 255), 2)
            cv2.imshow(window, view)
            key = cv2.waitKey(35) & 0xFF
            if key == 27 or cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                return 1
            if key == ord("c") and frozen is None:
                frozen = rgb.copy(), depth.copy()
            elif key == ord("r"):
                points.clear()
                frozen = None
            elif key in (10, 13) and len(points) == 8:
                corners = np.array(points[4:]) - (640, 0)
                center = corners.mean(axis=0)
                u, v = np.rint(center).astype(int)
                radius = int(np.min(np.linalg.norm(corners - center, axis=1)) / 5)
                if radius < 4:
                    print("Cara demasiado pequeña. Pulsa R y repite.", flush=True)
                    continue
                pose_dir = root / f"pose-{len(poses) + 1}"
                pose_dir.mkdir(exist_ok=True)
                cv2.imwrite(str(pose_dir / "rgb.png"), rgb)
                cv2.imwrite(str(pose_dir / "depth_mm.png"), depth)
                meta = {"registro_nativo_activado": False, "rgb_invertido_horizontalmente": False}
                (pose_dir / "captura.json").write_text(json.dumps(meta), encoding="utf-8")
                pose = {
                    "carpeta": pose_dir.name,
                    "roi_depth": [int(u-radius), int(v-radius), int(u+radius), int(v+radius)],
                    "esquinas_rgb": points[:4],
                    "esquinas_depth": corners.tolist(),
                    "validacion": len(poses) == 3,
                }
                try:
                    cargar_pose(root, pose, k)
                except ValueError as error:
                    print(f"{error}. Pulsa R y repite la pose.", flush=True)
                    continue
                poses.append(pose)
                points.clear()
                frozen = None
    finally:
        cv2.destroyAllWindows()

    annotations = root / "anotaciones.json"
    annotations.write_text(json.dumps({"intrinsecos_depth_fx_fy_cx_cy": k.tolist(),
                                       "poses": poses}, indent=2), encoding="utf-8")
    result = root / "calibracion.json"
    subprocess.run([sys.executable, str(Path(__file__).with_name("calibrar_con_caja.py")),
                    str(annotations), str(result)], check=True)
    data = json.loads(result.read_text(encoding="utf-8"))
    metrics = data["poses"][-1]
    print(f"Pose independiente: RMS {metrics['rmse_px']:.2f} px; crudo {metrics['rmse_crudo_px']:.2f} px")
    if metrics["rmse_px"] >= metrics["rmse_crudo_px"]:
        raise SystemExit("El ajuste no mejoró la pose independiente. Repite con poses más variadas.")
    data["intrinsecos_depth_fx_fy_cx_cy"] = k.tolist()
    partial = args.calibration.with_suffix(".tmp")
    partial.write_text(json.dumps(data, indent=2), encoding="utf-8")
    partial.replace(args.calibration)
    print(f"Calibración guardada en {args.calibration}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
