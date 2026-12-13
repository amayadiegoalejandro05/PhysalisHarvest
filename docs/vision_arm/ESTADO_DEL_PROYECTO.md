# Estado de visión y decisión

Corte documental: 11 de diciembre de 2026.

| Componente | Estado y evidencia disponible |
|---|---|
| YOLO11n para el cáliz | Antecedente reportado en el V3. Pendiente identificar el artefacto reproducible, verificar permisos, recuperar configuración y registrar evidencia en el entorno actual. |
| Orbbec Astra Pro, registro y localización 3D | `PENDIENTE` de configurar y comprobar en Ubuntu nativo. El antecedente RGB-D externo sirve para orientar la reproducción. |
| Modelo y estado del manipulador | `PENDIENTE` de acordar modelo, geometría, límites, estado inicial, montaje y disponibilidad. |
| Accesibilidad, selección y planificación | `PROYECTADO`. El protocolo vincula el trabajo con OE2 y OE3. |
| ROS 2, receptor y Gazebo | `PROYECTADO` para la cadena V3. Las guías existentes son propuestas. El árbol de referencia de este cambio contiene reservas documentales de ROS 2. |
| Validación física | `PENDIENTE`. Faltan referencia independiente, caracterización piloto, disponibilidad del banco y procedimiento supervisado. |
| Supervisión frontend/backend | `PROYECTADO` como extensión del macroproyecto. |

El primer paso técnico está en el [diagnóstico de la Astra Pro](ROADMAP.md#inicio-inmediato--orbbec-astra-pro-en-ubuntu-nativo). La [matriz](ALCANCE_Y_REQUISITOS.md) y el [protocolo](PROTOCOLO_EXPERIMENTAL.md) distinguen los resultados por obtener de la evidencia previa. Quedan por acordar el método de planificación y representación espacial, las interfaces ROS 2, el diseño final del piloto, las tolerancias y las muestras. La discrepancia interna del V3 y la ausencia del Anexo A en la copia consultada deben revisarse con la dirección académica.

## Diagnóstico XYZ y ROS 2 en Ubuntu nativo

El paquete local `robot_vision_xyz` ofrece una consulta de XYZ óptico Depth y transporte de diagnóstico con `PointStamped`. El visor conserva RGB original y controles y refleja únicamente la capa Depth reproyectada. Guarda la procedencia del píxel para calcular XYZ en metros con la profundidad original. El tópico `/vision_diagnostico/xyz` es de prueba y no cambia las interfaces compartidas ni habilita actuación.

El modo cámara compara los tiempos del host al guardar las vistas de ambos flujos. Estos tiempos son de entrega y no prueban sincronía de exposición. El modo reproducción elige el par con menor desfase registrado y usa un reloj nuevo conservando ese desfase. El modo sintético usa una escena fija de geometría conocida. El `frame_id` distingue las tres fuentes y no declara una TF publicada. Las ventanas de 75 ms de diferencia y 350 ms de vigencia son valores de diagnóstico configurables, no tolerancias experimentales. Queda pendiente la prueba de esta versión con cámara real.
