# Arquitectura de visión y decisión

Estado `PROYECTADO`. La carpeta del subsistema sigue siendo una reserva documental.

```mermaid
flowchart LR
    D["Astra Pro y detector YOLO11n"] --> X["Localización 3D y escena"]
    X --> S["Accesibilidad y selección"]
    X --> P["Planificación de aproximación"]
    S --> P
    M["Modelo y estado del manipulador"] --> S
    M --> P
    P --> R["Intercambio ROS 2"]
    R --> T["Receptor de prueba y simulación"]
    R --> B["Equipo de brazo: aceptación y ejecución"]
    B --> E["Estados, resultados y fallos"]
```

- **Percepción.** Adquirir color y profundidad, comprobar correspondencia temporal, registro espacial e intrínsecos. Asociar detecciones YOLO11n con grupos de profundidad válida dentro de la caja. El V3 propone usar la mediana del grupo compatible con el cáliz y un píxel representativo. Documentar los rechazos por asociación incierta. XYZ representa un punto superficial.
- **Escena.** Transformar candidatos y obstáculos al marco acordado. Verificar por separado la transformación cámara–referencia y la calibración cámara–base. Representar objetivo, ocupación, espacio libre observado y regiones desconocidas. OctoMap es una opción que evaluar. Los márgenes deben reflejar incertidumbre espacial y resolución.
- **Accesibilidad y selección.** Usar el modelo acordado del brazo y efector, estado inicial, espacio alcanzable, orientaciones compatibles, soluciones articulares, límites y colisiones. Tratar conservadoramente las zonas desconocidas. Comparar contra menor distancia euclidiana al origen de la cámara sobre las mismas entradas.
- **Planificación.** Probar opciones de búsqueda y muestreo según compatibilidad y evidencia preliminar; el V3 menciona A*, D* Lite y MoveIt 2/OMPL. Verificar el recorrido completo, rechazar trayectorias incompletas o que crucen zonas desconocidas relevantes, y parametrizar la trayectoria válida según los límites de velocidad y aceleración acordados.
- **Comunicación.** La propuesta académica contempla tópicos para datos perceptuales y estado articular, tf2 para marcos y acciones para solicitar y seguir la ejecución. Trazar escena, objetivo, tiempo, marco, unidades, poses de preaproximación, trayectoria articular parametrizada y validez. El manipulador gestiona aceptación, rechazo, ejecución, cancelación, finalización y fallos. El [contrato compartido](../interfaces/contratos-ros2.md) actual describe una aproximación candidata. La propuesta de trayectoria articular del V3 deberá revisarse con productores, consumidores e integración junto con los tipos, nombres, QoS, vigencia y códigos. Recibir una propuesta, validarla en modelo y autorizar su ejecución son eventos distintos.

## Entornos de integración

| Entorno | Función y alcance |
|---|---|
| Receptor ROS 2 de prueba | Verificar productor, consumidor, tiempos, estados y fallos con salidas identificadas como prueba. |
| Gazebo y planificación con modelo | Ensayar escenas y trayectorias antes de la comprobación física. Mantener separadas las entradas perceptuales de la verdad del simulador. |
| Banco físico supervisado | Usar el manipulador del macroproyecto o el banco experimental simplificado previsto por el V3. Conservar el modelo y los límites del montaje ensayado. La operación de la base pertenece a locomoción. |
| Backend futuro de supervisión | Opción del macroproyecto para consultar registros y evidencias. Su interfaz y despliegue quedan pendientes. |
| Frontend futuro de supervisión | Opción para visualizar escenas, resultados y estados. El flujo de autorización de movimiento permanece en la integración con brazo. |

Frontend y backend son extensiones futuras de supervisión. Los objetivos académicos se evalúan con las evidencias de la [matriz de requisitos](ALCANCE_Y_REQUISITOS.md).
