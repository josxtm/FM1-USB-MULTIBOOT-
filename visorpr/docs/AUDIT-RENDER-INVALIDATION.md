# VP-051 — auditoría de invalidación y captura
Base a1851252, CI release-test 46857964250 observado in_progress; conclusión pendiente. Revisión estática, no perfil de ejecución.

## Hallazgos
- FeedbackPanel.kt: la capa de fondo se graba únicamente con allowMedia && visible && !minimized. Cuando el panel está cerrado, el camino normal ejecuta drawContent(). No atribuir el tiempo de arrastre sin panel a una captura continua ni retirar la cámara por ese supuesto. Queda por medir el coste con panel desplegado.
- Fm1RelationsView.kt: el Canvas base calcula un mapa de rectángulos por repintado y recorre todas las aristas, aunque EdgeGeometryCache reutiliza los segmentos sin cambios. El Canvas de pulso ya es independiente. El mapa dragging es un SnapshotStateMap compartido por los nodos: cada actualización puede invalidar lectores ajenos al nodo movido; verificar con trazas antes de cuantificar.
- RelationPositions.kt: persistencia Room se solicita al terminar el gesto, no en cada delta. Canal de escrituras sin límite: considerar acotación/coalescencia por clave únicamente tras garantizar que no se pierda la última posición y que exista aviso si falla el guardado.
- Los 110 samples debug del CI 46850590726 son referencia del emulador, no de hardware de usuario. 109 superan presupuesto de 60 Hz. No usar estos datos como FPS.

## Próximo lote condicionado
1. Obtener y comparar evidencias release antes de cambiar renderizado.
2. Desacoplar estado temporal de arrastre por nodo con claves estables; conservar posición normalizada, cancelación y persistencia al finalizar. Revisar cambios de viewport/revisión durante gesto.
3. Probar identidad estable de nodos, arrastre sin afectar terceros, restauración de posición, selección y pulsos. Mantener semántica y estilo.
4. Si las trazas lo justifican, cachear rectángulos por nodo y separar dibujo estático de conexiones incidentes durante arrastre, sin alterar los enlaces declarados. Comparar antes/después en misma variante y configuración; no inventar mejora de FPS.
5. Validar captura con panel desplegado y cerrado por separado, sin datos sensibles. Mantener ventana no modal y exclusión del panel de la imagen.
No se cambia código durante CI activo; no se genera APK, no se modifica Agenda ni otros módulos. Firma persistente, App A/B, pruebas físicas y cobertura de grafos grandes siguen pendientes.
