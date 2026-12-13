# Registro de uso de IA

En esta etapa se utilizó Codex para diseñar e implementar verificadores locales, pruebas y esta documentación. La revisión humana, los acuerdos entre equipos y la aceptación del cambio están pendientes. Las verificaciones ejecutadas y sus limitaciones se informan en la entrega; la referencia estructurada figura en `ai_usage.json`.

También se utilizó Codex para preparar el workflow de CI y su documentación. La ejecución en GitHub, la revisión humana y la aceptación siguen pendientes hasta contar con evidencia real.

La primera ejecución del PR #2 completó estáticos y resumen; el job ROS omitió compilación y pruebas por no haber paquetes. Codex preparó correcciones de la puerta de pruebas ROS y una propuesta de integración posterior; su revisión humana y evidencia de ejecución actualizada quedan pendientes.

La segunda ejecución del PR demostró el fallo y la corrección en el paquete temporal de CI; la validación ROS del robot y la revisión humana siguen pendientes.

Codex asistió en la estructura documental de los subsistemas y el entorno de referencia; los requisitos fueron suministrados por el responsable y la revisión humana está pendiente.

Codex asistió en la corrección del estado de CI del README principal solicitada por el responsable; la revisión humana está pendiente.

Codex asistió en la política de sincronización y verificaciones Git; revisión humana y adopción pendientes.

Codex asistió en la clasificación de rutas y el procedimiento de sincronización solicitado; revisión humana pendiente.

Codex asistió en los cambios de nomenclatura, CI, verificador de contexto Git, pruebas y documentación de PhysalisHarvest. El responsable definió los requisitos y conserva la revisión e integración. Los resultados se registran en el PR de migración.

Registro de integración del 19 de noviembre de 2026. ChatGPT asistió en la preparación de `AGENTS.md`, `CONTRIBUTING.md` y `README.md` v2. El responsable seleccionó y copió las versiones al clon local. Codex auditó su coherencia, comprobó la integridad y la sintaxis Mermaid, preparó correcciones mínimas y ejecutó los verificadores y las pruebas unitarias para el PR documental. La revisión y la fusión corresponden al responsable.

Registro I07B del 11 de diciembre de 2026. Codex preparó la alineación de CI, gobernanza, verificador Git, pruebas y documentación tras el renombrado de `feat/vision` a `vision_arm`. El responsable definió el alcance y autorizó el PR. La revisión e integración corresponden al equipo. El PR registra los comandos y resultados de verificación.

Registro del 11 de diciembre de 2026. Codex contrastó el anteproyecto V3 con el repositorio y preparó la documentación de alcance, arquitectura, hoja de ruta, protocolo experimental y estado de visión. El responsable proporcionó el alcance y autorizó el PR. La interpretación de pasajes discrepantes y la revisión académica y técnica quedan a cargo del equipo. Los resultados de verificación se registran en el PR.

Registro del 11 de diciembre de 2026. A solicitud del responsable, Codex corrigió el protocolo experimental del PR #20 para precisar el ajuste durante el piloto, el cierre de parámetros y criterios, y la evaluación final independiente. La revisión académica corresponde al equipo. La verificación comprende el diff, la coherencia del protocolo y la validez del registro JSON.

Registro del 13 de diciembre de 2026. A solicitud del responsable, Codex preparó en `scripts/astra-pro/` los comandos y el visor local de prueba RGB y Depth. La superposición es aproximada y los originales quedan fuera del repositorio. Se verificaron la igualdad de las dos copias, la sintaxis Bash y una ejecución breve con la cámara real.

Registro del 13 de diciembre de 2026. Codex incorporó una calibración guiada RGB–Depth y adaptó el visor local para reproyectar Depth con el ajuste DLT del antecedente autorizado. Se verificaron sintaxis, intrínsecos con el sensor y ajuste en una prueba sintética. La calibración física queda pendiente de las cuatro poses de la caja.

Registro del 13 de diciembre de 2026. Codex recuperó la matriz DLT histórica y sus intrínsecos del banco anterior y configuró el visor para superponer Depth sobre RGB con espejo de ambas capas. La matriz queda fuera de Git. Se verificó el arranque con la Astra Pro y el guardado de una vista; el error de registro del montaje actual queda sin medir.

Registro del 13 de diciembre de 2026. Codex ajustó el visor para conservar la orientación RGB original y consultar Z axial en el píxel RGB mediante la proyección histórica. Se comprobó con una vista de la cámara real y se comparó su orientación con el JPEG original.

Registro del 13 de diciembre de 2026. Codex aplicó el espejo exclusivamente a la capa Depth después de la reproyección, a solicitud del responsable. Se comprobó la inversión con una matriz sintética asimétrica y la igualdad de ambas copias.

Registro del 13 de diciembre de 2026. Codex añadió al visor Astra Pro un panel de opacidad, rango visible, paletas y cambio de vista. Se verificaron los controles con eventos sintéticos, la igualdad de ambas copias y el arranque con cámara real.

Registro del 13 de diciembre de 2026. Codex configuró la ejecución continua del visor Astra Pro con cierre por Esc o cierre de ventana. Se verificaron los dos flujos con la cámara real durante más de 30 segundos y se confirmó la igualdad de las dos copias.

Registro del 13 de diciembre de 2026. Codex adaptó la asociación calibrada del antecedente al visor, preservó el origen de Depth para obtener XYZ y añadió transporte ROS 2 local de diagnóstico. Se comprobó con escenas sintéticas, capturas almacenadas y un receptor ROS 2 independiente. Queda pendiente la prueba de esta versión con cámara.
