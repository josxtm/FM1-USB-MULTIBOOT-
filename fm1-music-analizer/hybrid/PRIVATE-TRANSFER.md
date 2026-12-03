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

## Traspaso de ingeniería de fase 6 — no incorporado al maestro

Los componentes y pruebas siguientes fueron incorporados en el commit `22c0f07`; documentación de transferencia actualizada después de ese commit.

- **BP-GLOBAL-ACT-EXPERIMENTAL:** `activation_inference.py` SHA-256 `63cc023d0ce64554d3e09b974ea95bc3ebcd7441d416009ad56de442822d2cc7`; depende de `hybrid.py`, Basic Pitch 0.4.0, librosa, NumPy y ONNX Runtime. Entrada: WAV local y ruta de modelo local con SHA-256 comprobado; salida: eventos y metadatos de ventanas. Datos de voz y música no incluidos. Las activaciones temporales se eliminan al terminar; el audio y el decodificador siguen usando memoria global.
- **BP-REUSE:** `adapters.py` SHA-256 `2a04fbef888d25d32bc89498db06ae05ce8ac08f88886f80f20587c6f74162f2`. Una instancia carga el modelo una vez y devuelve el mismo contrato de eventos; no se garantiza seguridad de hilos.
- **CALIBRATION-PROVENANCE-GATE:** `calibration_gate.py` SHA-256 `f79e12b5876592a0856b03a54d7074576ecd7ea5bbe1e155504521cf2ca314a4`. Comprueba hashes y versiones, devuelve solo integridad, no habilita selección y no verifica independencia científica.
- Prueba pesada: establecer `FM1_BP_MODEL` y `FM1_BP_WAV` y ejecutar `python -m unittest discover -s fm1-music-analizer/hybrid/tests_heavy -v`; el modelo debe ser el ONNX 0.4.0 de SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`. Ver instalación aislada en `RUN-ONNX.md`; compatibilidad real solo Linux x86/Python 3.12 en casos del QA. Rollback: no activar la ruta experimental y conservar la versión anterior del adaptador. No aplicar cambios al maestro sin evaluación y autorización de ChatGPT.

## Traspaso de ingeniería de fase 7 — experimental, no integrar por defecto

Componente introducido en el commit `5e77ee2`.

- **BP-STREAM-NATIVE-22050:** `activation_inference.py` SHA-256 `c0d05fcd3bb21d04e0d515c7e7ca1c87c38bb54c73e2a7f36a4a0ced0064f3a9`; requiere `hybrid.py`, Basic Pitch 0.4.0, NumPy, librosa, soundfile y ONNX Runtime. Entrada: WAV local mono/estéreo 22.050 Hz, ruta de modelo local y SHA del modelo; salida: eventos y metadatos de rejilla. Invocar `transcribe_global(wav, model, sha, audio_mode='stream-native')`. Otras tasas se rechazan; el modo `whole` conserva el comportamiento anterior con remuestreo de librosa. Sin acceso a Internet durante la inferencia por diseño, pero aislamiento de red de sistema no certificado.
- `benchmark_activation.py` SHA-256 `617cf6da60a24a7ce08a6da2b9a82130277c65afd607dbb90180b8eb3f39faf8`; Linux: `python benchmark_activation.py WAV --model MODELO --sha256 HASH --mode stream-native`. Prueba pesada: `FM1_BP_MODEL=MODELO FM1_BP_WAV=WAV python -m unittest discover -s fm1-music-analizer/hybrid/tests_heavy -v`. Modelo probado SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`.
- Compatibilidad ensayada: Linux x86/Python 3.12; aún sin validación en Android, otros formatos, tasas o arquitecturas. Fallos antes de completar no producen exportación final; las activaciones están en un directorio temporal. La decodificación global no es memoria acotada. Integrar solo tras reserva independiente y revisión; rollback: usar `audio_mode='whole'` o la versión previa. No se prepara ni aplica parche al maestro privado.

### Solicitud de evidencia pendiente para Dot

Para FMP2 y VELOCITY-SHAPE se necesitan una especificación binaria versionada con orden de bytes, cabeceras, límites, compresión y forma de integridad; vectores sintéticos redistribuibles válidos e inválidos y sus salidas esperadas; y versiones/licencias de codificador y reproductor. Para BP-ONSET-OWNER se necesita el contrato y trazabilidad de picos descartados, propietario de máscara y vectores con reataques genuinos. Esta solicitud queda registrada aquí para el traspaso; no se ha enviado un mensaje externo ni se ha supuesto que los datos ya estén disponibles.
