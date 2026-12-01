# Referencia gráfica de Agenda — F0

Estado 2026-12-01: **BLOQUEADA la aceptación visual**. No se ha recuperado el HTML/JS exacto de la última Agenda. Se identificó la publicación histórica https://fm1-module-dashboard.honedlapis5.chatgpt.site; el intento de recuperar su contenido falló. No hay fuente confirmada en dashboard/index.html ni dashboard/README.md de fm1-dashboard-status (404). No utilizar una recreación propia como referencia validada.

Requisitos preservados: menú lateral anclado fuera del área gráfica, sin aros ni zoom, encuadre inicial, nodos arrastrables, selección y posición guardada, trayectos de paquetes comprobables, máxima fluidez; ambos visores fieles al original, móvil y tablet. Recuperar fuente o capturas de la última versión autorizada, fijar versión y SHA, inventariar colores, tamaños, tipografía, disposición y gestos; comparar a igual orientación y resolución. No modificar Agenda.

Fuente de datos separada del diseño: fm1-dashboard-status:dashboard/data/god-mode-topology.json (blob 6db7a7ba56d05515296082aa6ed5d05afc328c5c, 16 nodos y 23 aristas declaradas). Estado de Agenda localizado en dashboard/data/status/agenda.json (blob 9707d48ad14093c9f2beb0ce6df74c6a73f40a37). AUTO-RESOLVED v1.3: docs/fm1-practice:fm1-practice/knowledge-base/AUTO-RESOLVED.md. Ninguna arista declarada acredita tráfico real.

## Referencia recuperada el 1 de diciembre de 2026

El Site privado «FM1 · Estado de módulos» tiene una versión 24 desplegada correctamente. Se inspeccionó su checkout exacto de solo lectura, commit `adc571e719b9038c0d4f2888d1967aa7dd295206`. El archivo `dist/index.html` tiene 161217 bytes y SHA-256 `47532c4a550897e05df98a0012f09949a1454c6c752e42b70dafd704167a3168`. Esto resuelve la falta de fuente descrita arriba. La aceptación visual en Android sigue pendiente. Los originales y datos del Site son privados.

En v24 el menú ancho ocupa una columna propia. En modo compacto la navegación se coloca por encima del contenido. La botonera del mapa y el lienzo ocupan celdas distintas. El modo oscuro usa fondo #0B1110, panel #141C1A, panel secundario #192421, borde #293833, texto #F1F6F3, acento #69D9B6 y marca lima #D9EE43. Los nodos son rectángulos redondeados y la selección refuerza el borde. La fuente web usa una pila de fuentes redondeadas con sustitución del sistema.

El primer traslado a Compose adopta esta paleta oscura y disposición para dos vistas. En horizontal de poca altura reserva una columna compacta; en móvil estrecho coloca la navegación arriba. El mapa acota los nodos al área útil. La tipografía Android, la equivalencia de ambas pantallas y el rendimiento en los dispositivos de referencia siguen pendientes de comparación.

También se inspeccionó la captura oficial de v24 de 1200 × 750. Se aprecia el menú oscuro, la marca y la selección lima sobre el fondo claro. El control de tema Android conserva la elección en el dispositivo. El modo oscuro es el inicial y el modo claro usa la paleta de v24 con texto de acento más oscuro para lectura.
