# Transferencia privada de STAB-277-EMPTY-MASK

Este paquete no incluye maestro, inventario privado, motor, datos musicales ni parche ejecutable. La corrección aislada en `stability.py` expresa el contrato, no modifica v2.77. Una integración real sigue BLOCKED hasta obtener el código del motor y comprobar su contexto.

## Entradas que debe aportar el responsable del maestro

1. `FM1_MUSIC_INTELLIGENCE_v2.77_EXPERIMENTAL.zip`, 35.774.747 bytes, SHA-256 `1822767dcca512bde189b880ec78634f40265135751b583ab94462a820f74cf0`.
2. Inventario privado validado y lista JSON de rutas exactas; herramientas no publican su contenido.
3. Código autorizado que contiene `harmonic275.resolve` y ubicación exacta de la operación afectada.
4. 89 entradas y resultados congelados, controles de silencio, graves, percusión y polifonía, más el ejecutor privado; conservar las reservas sin ajuste.
5. Revisión de Dot sobre el parche específico y pruebas independientes de WAV→CSV, identidad de notas y ausencia de regresiones.

## Procedimiento privado

- Trabajar offline en una copia aislada; guardar el original en modo solo lectura. Verificar tamaño, SHA y CRC completo antes de inspeccionar. Ejecutar `python private_integrator.py MASTER.zip --inventory RUTAS.json`; requiere lista exacta y rechaza miembros inesperados. No extraer rutas inseguras.
- Revisar la línea real y transferir únicamente la lógica documentada por Dot: seleccionar pesos estrictamente > 0,05; si la selección está vacía abstenerse en esa etapa, sin reemplazar el máximo por cero; en caso contrario conservar el cálculo original. No cambiar umbrales, otras rutas ni salida CSV.
- Aplicar el cambio únicamente en una copia con un parche contextual que se haya revisado contra los hashes reales de entrada; aquí no se suministra un parche textual porque el código original no está disponible. Conservar manifest de rutas, hashes anteriores y posteriores y todo contenido sin modificar.
- Ejecutar batería desde el audio, comparar cada archivo e identidad de nota con el maestro, verificar WAV→CSV completo, reproducibilidad y CI; registrar PASS/FAIL/SKIPPED sin modificar la reserva ni inferir Note Off de fin audible. Si falta cualquier prueba o falla una comparación, NO promover candidata.
- Si todas las puertas se cumplen y se autoriza el lanzamiento, generar nueva versión con nombre distinto y sin sobrescribir; registrar huella, evidencias y rollback verificable. El original intacto es el punto de rollback.

El constructor de ensayo de `private_integrator.py` rechaza el maestro real y solo permite un componente sintético identificado. No crea una v2.78.
