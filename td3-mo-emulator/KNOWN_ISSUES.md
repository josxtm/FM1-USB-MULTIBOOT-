# Incidencias e historial de resolución
- TD3-001 resuelta en el alcance headless por [TD3-CJ-001](evidence/TD3-CJ-001/README.md). El bloqueo histórico de descarga se superó mediante Git HTTPS con acceso de red autorizado. Build nativo y render verificados en Linux x86-64.
- TD3-007 abierta. La salida F32LE puede exceder ±1 con ganancia elevada. A 48 kHz el patrón de estrés recortó 12 296 muestras con muffler 0, 8875 con 1 y 0 con 2. Revisar el pico antes de exportar y reducir volumen para conservar margen. Evaluar otras combinaciones por separado.
- TD3-002: equivalencia Devil Fish vs TD-3-MO no demostrada. F03/F07; impacto: fidelidad desconocida.
- TD3-003: protocolo exacto por firmware, secuenciador y USB sin validación. F04/F05.
- TD3-004: niveles eléctricos y temporización CV/Gate/Sync no caracterizados. F06/F07. No conectar hardware.
- TD3-005: licencias transitivas y revisiones de terceros no auditadas. F01; bloquea incorporación de código.
- TD3-006: integración universal FM1 y destino CHO no habilitados. F08; solo relaciones conceptuales.

## Antecedentes previos a TD3-CJ-001 · 2026-12-14
- TD3-001: referencia DSP operativa como diagnóstico; motor Acid-303 sigue bloqueado por DNS local (exit 128). Script x86 preparado. No sustituir por aproximación sin etiquetar.
- TD3-003: banco sintético y scheduler probados; firmware 2.0.1 externo documentado; codec MIT exacto y adaptador publicados, ejecución del adaptador pendiente. Track/song no documentado por SysEx. Triplet y gate ratio provisionales; mismo pitch con slide no equivale a dos notas MIDI superpuestas.
- TD3-004: segmentos gate lógicos disponibles, no voltajes, calibración ni puertos del SO.
- TD3-005: cinco pins y licencias iniciales, Open303 no verificada en raíz, dependencias transitivas pendientes. No binario AGPL distribuido.

- Native transfer: pinned source readable through GitHub connector, but local compiler cannot retrieve it (DNS; archive and raw access attempts also unavailable). Manifest and adapter ready; C++ stub only, not a real backend. Commander codec execution still pending. No new workflows created.

## Resolución parcial posterior
- TD3-003: cerrado únicamente el subbloqueo de ejecución del codec original, blob b7fce58fbe698b652bd13fb70d41883d8287ddb2; pruebas sintéticas PASS. Persisten hardware, USB y tracks. No confundir con certificación física.
- TD3-006: sesión offline integrada disponible; contrato del ecosistema FM1 no modificado ni integrado.
- TD3-001: intentos de descarga directa ZIP/raw continúan sin acceso; el transporte de archivos fuente como texto con comprobación de blob sí funcionó para el codec MIT. Motor Acid-303 pendiente de recuperación íntegra y build.

## TD3-DJ-001
- TD3-002/004: matriz contrastada con fuentes primarias; discrepancias de documentación en salida principal y alimentación retenidas. No calibración, MIDI físico, tensión, Track ni Poly Chain acreditados.
- TD3-006: proyección offline verificada; el planificador FM1 v1 rechaza TD-3-MO no registrado. LINK solo con motor puro; aplicación CONNECTION y transporte físico no ejecutados.

## TD3-INT-001
El verificador interop acepta únicamente el backend de referencia, no Acid-303. El contrato FM1 v1 no admite TD-3-MO. La compilación nativa está acreditada por el informe de CODEXJOS, pero no se ha repetido en el entorno del director (DNS). Falta regresión conjunta y calibración física. Recepción MIDI, persistencia y reloj se prueban como modelos separados; no se acredita transporte físico ni ejecución del firmware.

## TD3-INT-002
- Resuelto en alcance de recibos sintéticos: interop admite metadatos y WAV de sesión nativa mediante pin explícito del ejecutable e informe. Falta prueba con recibo completo real del motor, no se verifican bytes F32 o binario mediante este adaptador.
- TD3-006 sigue abierta: perfil TD-3-MO no registrado en FM1 v1. No habilitar destinos ni cambiar consumidor.

## TD3-CJ-002 · v0.1.0-RC1

- TD3-007 mitigada en exportación. La opción nativa `--prevent-clipping` evita los recortes de conversión observados en el [ensayo de 120 segundos](evidence/TD3-CJ-002/README.md). La salida predeterminada conserva el recorte anterior con aviso. Puede persistir saturación propia del circuito.
- Se cerró la prueba pendiente de recibo nativo real. Persisten los límites de verificación sin F32 original y TD3-006 sobre admisión a FM1 v1. El modo estricto depende de reproducir el SHA del ejecutable histórico.
- Corregidos casos observados en la base. Una velocidad MIDI de 110,5 y Sync de 24,0 PPQ producían sesiones rechazadas por interop. El verificador admitía una primera nota en la muestra −1. Ahora se rechazan estos valores, las claves JSON repetidas, tamaños de petición por encima de 64 KiB y discrepancias de frecuencia. [Regresiones](tests/test_rc.py).

## TD3-DJ-002 · Límites del escenario universal
Los dos roles FM1 son planes con sumideros virtuales, no motores ejecutados. CONNECTION y TD-3 PRACTICE tienen datos diagnósticos, no integración validada. Los puertos de filtro no están implementados por el adaptador, y la prueba lógica no sustituye calibración física. [Seguimiento y criterios](docs/TD3-DJ-002.md).

## TD3-RC1-INT-003
Track y panel son modelos experimentales: panel y banco persistente no están enlazados, el audio de pista nativo requiere ensayo Acid-303, y el envoltorio universal todavía no ejecuta tres motores. La consolidación de fuentes no certifica el conjunto. Puerta de 122 tests, normal y -O, sin omisiones, más prueba de pista nativa. No modificar main, consumidores ni destinos CHO.

## TD3-RC1-INT-004
Resuelta la lectura y edición bidireccional de patrones en el banco sintético por BankPanel; no se persiste Track Mode ni se acredita paridad física. Pista de referencia con banco validada; pista nativa y regresión completa de 132 pendientes. Sin alta FM1 v1 ni transporte físico.

## TD3-CJ-003 · 2026-12-14

Resueltas las once omisiones de INT-005 y la validación de la pista nativa con banco. [Resultados](evidence/TD3-CJ-003/README.md). TD3-007 sigue siendo relevante con ganancia extrema. La pista de aceptación no recortó. La opción de protección de la sesión no se aplica al exportador de pistas. Persisten los límites físicos y del contrato FM1 v1.

## Seguimiento de publicación RC1 — 2026-12-15
- Validación virtual completa acreditada por CJ-003 y auditoría del director. El DNS del entorno director impidió repetir el build; no se oculta el bloqueo histórico. En otro entorno repetir la guía Linux con pines y fuentes exactas.
- TD3-006: contrato FM1 v1 no admite TD-3-MO; no existe servicio compartido ni ejecución desde todos los hilos. Adopción por consumidores no acreditada. Responsable: Emulator/QA y director, fase independiente.
- TD3-007: atenuación opcional de sesión comprobada; pistas nativas pueden recortar a niveles extremos, sin protección equivalente. No afirmar ausencia general de saturación.
- Calibración física, entradas Filter In/FM y voltajes CV/Gate/Sync, USB de SO, gestos y formato Track originales pendientes; no enviar comandos físicos.
- Archivo privado de esta publicación: pendiente de comprobación, no certificar cierre de almacenamiento hasta evidencia de copias autorizadas según v1.4.
