# Hoja de ruta de visión y decisión

## Inicio inmediato · Orbbec Astra Pro en Ubuntu nativo

1. Conectar la cámara al equipo de visión y registrar detección USB con `lsusb` y nodos con `ls /dev/video*`, si están disponibles. Identificar modelo, interfaces, permisos y versiones de las herramientas ya presentes. Guardar el diagnóstico sin números de serie ni datos personales.
2. Verificar por separado color y profundidad con las herramientas disponibles. Si falta soporte, registrar el síntoma y contrastar la variante del dispositivo con la documentación del fabricante y el antecedente RGB-D antes de elegir SDK, controlador o reglas de acceso.
3. Capturar pares RGB-D de un blanco identificable. Registrar modo efectivo, timestamps, intrínsecos, distorsión, escala de profundidad y relación RGB–profundidad. Verificar correspondencia temporal y espacial a distintas distancias, distinguiendo muestras válidas y fallos. El V3 propone montaje fijo eye-to-hand y un intervalo inicial de 0,7–1,1 m sujeto al piloto.
4. Conservar comandos, versiones, configuración, capturas y resultados del diagnóstico con identificación del equipo y del bloque, en almacenamiento autorizado. La salida de este primer bloque es evidencia reproducible de adquisición básica o un bloqueo concreto. Verificar alineación y escalas antes de usar los datos para localización.

## Secuencia de desarrollo

| Etapa | Siguiente trabajo y condición de salida |
|---|---|
| OE1 · RGB-D y localización | Recuperar detector y configuración previa, unir RGB y profundidad y verificar calibraciones y marcos con puntos independientes. Salida: caracterización reproducible del error 3D y fallos. |
| OE2 · Accesibilidad | Acordar modelo, geometría, límites y estado inicial con brazo; construir la referencia separada y ejecutar las dos estrategias. Salida: resultados por escena y motivos de rechazo. |
| OE3 · Planificación y ROS 2 | Comparar alternativas de planificador, documentar restricciones y revisar el contrato con productores y consumidores. Salida: trayectorias verificadas y evidencia de receptor y simulación. |
| OE4 · Evaluación física | Acordar disponibilidad del brazo o banco alternativo y preparar piloto, seguridad, referencia y protocolo. Salida: ensayos supervisados con errores, tiempos y fallos trazables, dentro de las capacidades del montaje. |

## Recuperación de antecedentes

- **YOLO11n:** localizar pesos entrenados para el cáliz, dataset, particiones, configuración, versiones y campañas por semilla. Registrar origen, permisos y checksum antes de reutilizar; conservar la campaña de detección 2D separada de los resultados RGB-D.
- **RGB-D y calibración:** revisar el antecedente enlazado en la [política general](../../AGENTS.md), sus configuraciones y evidencias. Reproducir adquisición, registro, escala y calibración cámara–base en el montaje nativo actual antes de adoptar resultados.
- **Gazebo y ROS 2:** inventariar mundos, modelos, launch, configuraciones, emisores y receptores existentes que se puedan localizar. Registrar origen, versión, dependencias y evidencia. Reproducirlos aisladamente y proponer cualquier incorporación mediante PR. Un ejemplo de transporte solo acredita su propia prueba.

Las aportaciones previas se recuperan mediante revisión de procedencia y compatibilidad. La publicación de datos, pesos y registros queda sujeta a los permisos y al almacenamiento acordado.
