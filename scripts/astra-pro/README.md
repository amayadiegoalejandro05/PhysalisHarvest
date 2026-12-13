# Visor Orbbec Astra Pro en Ubuntu

Ejecuta `bash probar_camara.sh`. El visor sigue abierto hasta que cierres la ventana o pulses **Esc**. Para una prueba breve, puedes indicar la duración con `bash probar_camara.sh 10`. El visor conserva la orientación original del RGB y reproyecta Depth sobre su plano de imagen y aplica el espejo horizontal únicamente a la capa Depth. El espejo cambia la correspondencia espacial de la proyección histórica. Pasa el cursor sobre el RGB para ver Z axial en milímetros o el aviso de ausencia de profundidad. El panel lateral ajusta la opacidad de la superposición, el intervalo visible en milímetros y la paleta. Arrastra los deslizadores y pulsa la fila de paleta para cambiar de colores. Pulsa **Restablecer ajustes** para volver al 45 % y al rango de 0 a 3000 mm. **O** alterna entre superposición y vista lado a lado, **S** guarda una vista y **Esc** sale.

El visor carga la calibración histórica DLT y los intrínsecos recuperados del antecedente. El archivo local compartido es `~/Documents/Codex/PhysalisHarvest-local/astra-pro-calibracion-640x480.json`. Puedes seleccionar otro archivo con `ASTRA_CALIBRACION`. Si falta la matriz, el visor usa el registro nativo de OpenNI2 y lo etiqueta como sin validar. Las capturas y la calibración quedan fuera de Git.

La matriz conserva la verificación histórica del antecedente. El error de registro sobre este montaje de Ubuntu queda sin medir.

## Diagnóstico XYZ sin cámara

Desde la raíz del clon:

```bash
source /opt/ros/jazzy/setup.bash
colcon build --base-paths ros2_ws/src --packages-select robot_vision_xyz
source install/setup.bash
python3 scripts/astra-pro/rgb_depth_view.py /tmp/astra-sintetico --source synthetic
```

En otra terminal con el mismo entorno, ejecuta `ros2 run robot_vision_xyz xyz_receiver`. Haz clic en el RGB para publicar XYZ en metros, si la muestra es válida y vigente. El panel muestra los receptores detectados. En modo cámara, inicia el comando habitual desde una terminal con el entorno del paquete cargado.

Para reproducir capturas, usa la carpeta de una sesión con originales y CSV de ambos flujos:

```bash
python3 scripts/astra-pro/rgb_depth_view.py RUTA_DE_SESION --source replay \
  --calibration ~/Documents/Codex/PhysalisHarvest-local/astra-pro-calibracion-640x480.json
```
