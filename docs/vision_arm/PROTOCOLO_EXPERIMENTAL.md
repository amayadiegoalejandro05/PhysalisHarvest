# Protocolo experimental de visión y decisión

Estado `PROYECTADO`. El [alcance y requisitos](ALCANCE_Y_REQUISITOS.md) vincula este protocolo con los cuatro objetivos. Los parámetros que el V3 remite al piloto se cerrarán antes de la evaluación definitiva.

## Escenas, comparaciones y referencia

- Separar las escenas de desarrollo, piloto y evaluación final sin compartir configuraciones dependientes.
- **Desarrollo:** usar sus escenas para implementar y ajustar los módulos.
- **Piloto:** caracterizar las condiciones, ajustar los parámetros, incluidos los umbrales, establecer los criterios de aceptación y determinar el tamaño muestral. Al finalizar el piloto, congelar los algoritmos, los parámetros y los criterios.
- **Evaluación final:** usar escenas independientes de las de desarrollo y piloto. Aplicar los algoritmos, parámetros y criterios congelados sin reajustes durante la evaluación ni a partir de sus resultados.
- Usar la escena independiente como unidad principal. Identificar agrupaciones por planta o configuración compartida y utilizar una escena por grupo dependiente en el contraste principal. Los frutos de una escena son unidades observables y las capturas repetidas son repeticiones técnicas.
- Registrar iluminación, distancia, oclusión, agrupamiento, obstáculos y restricciones de aproximación. Ensayar inicialmente condiciones nominales y luego representativas, con plantas reales cuando sea viable. Controlar los factores por bloque y documentar variaciones.
- Para OE1, medir independientemente puntos físicamente identificables. Verificar que la estimación corresponde al mismo punto de referencia en un marco común. En frutos, calcular error absoluto solo cuando esa correspondencia se pueda confirmar. Medir repetibilidad, resolución e incertidumbre del procedimiento.
- Para OE2, medir posiciones y dimensiones de frutos y obstáculos y reconstruir una escena de referencia independiente de la profundidad evaluada. Clasificar factibilidad con un procedimiento separado y antes de conocer las selecciones. Una búsqueda infructuosa, por sí sola, no clasifica un objetivo como imposible. Registrar indeterminados por separado.
- Comparar ambas estrategias sobre las mismas detecciones, XYZ válidos, representación espacial y estado inicial. El contraste principal incluye escenas con referencias concluyentes y al menos un candidato detectado, localizado y factible. Seleccionar un candidato inviable o rechazar la escena cuando haya una alternativa factible cuenta como fallo. Reportar por separado los rechazos correctos en escenas sin opciones y conservar todos los fallos del sistema para OE4.

## Análisis

| Objetivo | Cálculo y resultados |
|---|---|
| OE1 | Errores absolutos por eje y norma euclidiana estimación–referencia, profundidad válida y tiempo de localización. |
| OE2 | Proporción por estrategia de escenas elegibles con selección factible. McNemar exacta unilateral, significancia del 5 %. Diferencia pareada absoluta de proporciones, en puntos porcentuales, con IC del 95 % por el método de Newcombe. El V3 fija potencia objetivo del 80 % y diferencia mínima inicial de interés de 10 puntos porcentuales. Estimar discordancia y sensibilidad con el piloto antes de fijar el tamaño muestral. |
| OE3 | Soluciones cinemáticas válidas sobre candidatos comprobados, planes válidos sobre intentos, restricciones, colisiones, longitud, separación mínima, tiempo de planificación y aceptación de solicitudes ROS 2. |
| OE4 | Éxitos físicos sobre aproximaciones iniciadas y éxitos integrales sobre escenas válidas asignadas a la evaluación física. Error de objetivo: distancia entre posición comandada y referencia. Error de ejecución: distancia entre posición alcanzada y comandada. Error final: distancia entre posición alcanzada y referencia. Registrar desviación angular cuando corresponda, latencias parciales y total, tiempo de ejecución y fallos. |

Reportar numeradores y denominadores, marcar denominador cero como no calculable y describir medidas de dispersión e intervalos compatibles con los datos. Justificar por separado la muestra física a partir de la precisión requerida y los recursos. Presentar resultados adversos y rechazos correctos. Justificar toda exclusión por causa externa y toda desviación del protocolo.

## Ensayo físico y registros

- Seleccionar previamente escenas representativas. Cuando el montaje y la seguridad lo permitan, ejecutar ambas estrategias con el mismo planificador y condiciones iniciales, controlar el orden y restablecer la escena. Registrar los intentos que no se ejecuten y el motivo.
- La región objetivo se deriva de la referencia del fruto y la geometría del efector. Medir independientemente la posición alcanzada del punto de referencia del efector, sin usar profundidad RGB-D ni estimación del controlador como patrón. El éxito requiere completar la aproximación dentro de las tolerancias acordadas de posición y, cuando corresponda, orientación, sin colisiones no permitidas. Las tolerancias dependen de las dimensiones del fruto, la región efectiva de captura y la incertidumbre. Fijarlas antes de los ensayos definitivos.
- Antes de cada bloque, verificar captura y alineación, parámetros, transformaciones y referencias, y repetir la comprobación cámara–base después de cambios de montaje. Antes de cualquier actuación, revisar con el equipo responsable el montaje, estado inicial, vigencia de datos, límites, revisión previa en simulación, área de operación, supervisión y parada independiente conforme al procedimiento institucional. Interrumpir y registrar pérdidas de comunicación, movimientos inesperados, desviaciones relevantes y riesgos de colisión.
- Vincular por identificador de escena y objetivo las capturas, detecciones, XYZ, referencia, alternativas, selección, trayectoria, estados, marcas temporales y medición del efector. Registrar versiones y configuración de sensor, detector, marcos, modelo y planificador. Identificar la primera etapa que impidió terminar y conservar datos originales conforme a la política de acceso.
