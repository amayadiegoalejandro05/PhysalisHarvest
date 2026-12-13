#!/usr/bin/env bash
set -euo pipefail
umask 077

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
local_root="$HOME/Documents/Codex/PhysalisHarvest-local"
sdk=${ASTRA_OPENNI_SDK:-"$local_root/orbbec-openni2-2.3.0.86-beta6"}
calibration=${ASTRA_CALIBRACION:-"$local_root/astra-pro-calibracion-640x480.json"}
seconds=${1:-}
if (( $# > 1 )) || [[ -n $seconds && ! $seconds =~ ^[1-9][0-9]?$ ]]; then
    echo "Uso: bash probar_camara.sh [segundos, 1–99]" >&2
    exit 2
fi
mode=depth-native
viewer_args=()
if [[ -s "$calibration" ]]; then
    mode=depth
    viewer_args=(--calibration "$calibration")
elif [[ -n ${ASTRA_CALIBRACION:-} ]]; then
    echo "No se encontró el JSON indicado: $calibration" >&2
    exit 1
fi
if [[ ! -f "$sdk/libOpenNI2.so" || ! -f "$sdk/Include/OpenNI.h" ]]; then
    echo "SDK ausente en $sdk. Indica su ubicación con ASTRA_OPENNI_SDK." >&2
    exit 1
fi

rgb=
for dev in /dev/video*; do
    [[ -c $dev ]] || continue
    props=$(udevadm info -q property -n "$dev")
    if grep -qx 'ID_VENDOR_ID=2bc5' <<<"$props" &&
       grep -qx 'ID_MODEL_ID=0501' <<<"$props" &&
       grep -q '^ID_V4L_CAPABILITIES=:capture:' <<<"$props"; then
        rgb=$dev
        break
    fi
done
if [[ -z $rgb ]]; then
    echo "Conecta la Astra Pro. No se detectó el nodo RGB USB 2bc5:0501." >&2
    exit 1
fi

mkdir -p "$local_root/capturas"
output=$(mktemp -d "$local_root/capturas/prueba-astra.XXXXXX")
build=$(mktemp -d)
cleanup() {
    [[ -z ${depth_pid:-} ]] || kill "$depth_pid" 2>/dev/null || true
    [[ -z ${rgb_pid:-} ]] || kill "$rgb_pid" 2>/dev/null || true
    [[ -z ${depth_pid:-} ]] || wait "$depth_pid" 2>/dev/null || true
    [[ -z ${rgb_pid:-} ]] || wait "$rgb_pid" 2>/dev/null || true
    rm -f -- "$build/openni_capture" "$build/uvc_capture"
    rmdir -- "$build"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
g++ -O2 -Wall -Wextra "$here/openni_capture.cpp" -I"$sdk/Include" -L"$sdk" \
    -Wl,-rpath,"$sdk" -lOpenNI2 -o "$build/openni_capture"
g++ -O2 -Wall -Wextra "$here/uvc_capture.cpp" -o "$build/uvc_capture"
frames=-1
if [[ -n $seconds ]]; then
    frames=$(((seconds + 2) * 30))
    viewer_args+=(--seconds "$seconds")
fi
"$build/openni_capture" "$mode" "$output" "$frames" >"$output/depth.log" 2>&1 &
depth_pid=$!
"$build/uvc_capture" "$rgb" "$output" "$frames" >"$output/rgb.log" 2>&1 &
rgb_pid=$!
printf 'Capturas y registros: %s\n' "$output"
for ((i=0; i<60; i++)); do
    if [[ -s "$output/.preview-rgb.jpg" && -s "$output/.preview-depth.u16le" ]]; then
        break
    fi
    kill -0 "$depth_pid" "$rgb_pid" 2>/dev/null || break
    sleep 0.1
done
if [[ ! -s "$output/.preview-rgb.jpg" || ! -s "$output/.preview-depth.u16le" ]]; then
    cat "$output/depth.log" "$output/rgb.log" >&2
    echo 'No arrancaron ambos flujos. Comprueba los permisos USB y cierra otros visores.' >&2
    exit 1
fi
python3 "$here/rgb_depth_view.py" "$output" --capture-pids "$depth_pid" "$rgb_pid" "${viewer_args[@]}"
