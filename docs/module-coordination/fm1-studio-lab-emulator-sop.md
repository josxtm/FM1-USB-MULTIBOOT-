# FM1 STUDIO LAB — SOP-EMU-LCD-001 v1.0
Fecha: 2026-12-23. Estado: propuesta documental para integración; método de referencia ensayado con Felucca 1.8.4 / fm1-live 0.6.0. No constituye certificación universal ni autorización de ejecución adicional.

## 1. Objeto y límites
Obtener imágenes auténticas del LCD de un firmware compatible con EMULATOR LAB, reproducir acciones musicales y proporcionar evidencias a los módulos autorizados. Reutilizar el motor existente; no SYNOPTIK, cámaras, hardware, flasheo físico, ni otro emulador. No modificar firmware original. Una instancia expone una superficie LCD de 240 × 240; no confundir dos instancias con dos pantallas de un dispositivo. No activar agentes pausados ni alterar permisos, cadencias o canales de órdenes.

## 2. Admisión de firmware y preparación
1. Identificar firmware, versión, perfil de máquina, motor y revisión del controlador. Consultar el índice privado y las directivas de almacén.
2. Recuperar originales autorizados; comprobar tamaño, SHA-256 y formato antes de usar. Conservar originales inmutables y trabajar en directorios separados por ensayo. Rechazar discrepancias (INTEGRITY_CONFLICT).
3. Utilizar exclusivamente un entorno de ejecución autorizado con aislamiento comprobado por el responsable. Sin acceso a dispositivos físicos ni red externa. Aplicar límites de recursos, tiempo y almacenamiento; detener si los controles no se pueden acreditar. No sustituir el aislamiento por el simple uso del modo offline.
4. Registrar estado inicial: arranque limpio o copia de Flash virtual, preset, pista, proyecto, tempo, modo, fecha UTC, versiones y hashes. No mezclar estados entre pruebas salvo dependencia declarada.

## 3. Captura y navegación
Preferir el modo de captura offline del controlador nativo ya existente para recorridos deterministas; usar RPC autorizado para exploración interactiva cuando proceda. No asumir que todos los firmwares implementan las mismas vistas o asignaciones.
- Arrancar y esperar una pantalla estable. Registrar una captura inicial y su procedencia.
- Preparar guion de acciones musicales con control lógico, tipo de gesto, duración o sentido, estado previo, resultado esperado y criterio de éxito. Verificar las asignaciones de controles contra la revisión real del panel/controlador antes de traducirlas a eventos.
- Ejecutar cada recorrido de forma acotada; registrar entrada, salida, log y fotogramas. Si fallan sesiones simultáneas, usar sesiones secuenciales autorizadas; no relajar controles.
- Seleccionar captura posterior a la transición y, cuando sea útil, captura previa. Para menús de pulsación prolongada conservar evidencia durante la pulsación; para avisos transitorios conservar el fotograma exacto.
- En la referencia Felucca, repetir el botón de menú permite pasar de página; SELECT puede cambiar tempo en vez de página. Verificar de nuevo para otro firmware.
- Para operaciones con estado (guardar, cargar, canción, transporte), registrar precondiciones y confirmación gráfica; no ejecutar herramientas destructivas sin autorización. Para persistencia comparar sesiones independientes con una copia de Flash virtual; para resultados sonoros usar comparación controlada de audio con una sola variable, sin inferir sonido a partir del LCD.

## 4. Procesamiento de imagen
La referencia offline produjo PPM P6 RGB de 240 × 240 y fotogramas nominales cada 16 ms; RPC expone RGBA. Validar cabecera, tamaño, resolución y longitud de cada buffer. Convertir a PNG sin pérdidas y comprobar igualdad de píxeles decodificados (RGB o RGBA según origen). No retocar ni reconstruir LCD. Mantener la resolución original; el escalado visual solo afecta presentación. Calcular SHA-256 de originales y PNG. Deduplicar por píxeles, no por nombre; conservar todas las acciones y transiciones aunque compartan imagen. Verificar visualmente etiquetas, páginas, avisos y parámetros. El tiempo nominal de fotograma no demuestra por sí mismo el instante exacto del evento.
Si una captura es negra, incompleta, repetida sin explicación o ilegible, marcarla como no concluyente y revisar el ensayo; no sustituir por una imagen inventada.

## 5. Contrato de evidencia
Por ensayo: run_id, firmware/version/hash, engine/version/hash, revisión controlador, perfil, estado inicial, guion, duración, código de salida, hash de log, comprobación de aislamiento, número de fotogramas, cobertura, limitaciones y estado de aceptación.
Por paso: step_id, run_id, acción lógica, precondición, resultado esperado y observado, índice de fotograma, tiempo nominal, hash de fuente, hash PNG, tamaño y resolución, estado (OBSERVED / FUNCTIONALLY_VERIFIED / NOT_VERIFIED / BLOCKED / NOT_APPLICABLE). Conservar las transiciones repetidas; integridad de recibo no acredita por sí sola ejecución. Separar evidencia sintética, observación gráfica y verificación funcional. No declarar cobertura exhaustiva sin inventario y verificación de todas las rutas pertinentes.

## 6. Entrega y QA
Generar tutorial HTML autónomo con PNG incrustados, índice interno, explicaciones en español, manifiesto integrado y limitaciones. Entregar un ZIP versionado con exactamente un HTML; sin recursos remotos ni dependencias. Validar ZIP, parseo HTML, navegación interna, igualdad de hashes de todas las imágenes y ausencia de referencias externas. Probar apertura real en plataformas objetivo antes de declararlas compatibles. Conservar las evidencias privadas autorizadas según política.
Puertas independientes: identidad de entradas; ejecución y procedencia; integridad gráfica; resultado funcional; cobertura declarada; aceptación HTML; archivo. No usar PASS global si quedan criterios bloqueados.

## 7. Almacén
Aplicar [FM1-CENTRAL-ARCHIVE v1.4](../../FM1-CENTRAL-ARCHIVE.md) y [STORAGE-NOTICE-002](fm1-storage-native-notice-002.md). Recuperar antes de solicitar otra subida. Registrar versión, tamaño, SHA-256 y aprobación; preservar originales y no sobrescribir. Biblioteca + Dropbox constituyen la puerta formal; Drive es transporte operativo y copia adicional autorizada. Verificar nombre, tamaño, privacidad y huellas; distinguir metadatos de relectura binaria. Registrar VALIDATED_DUAL / VALIDATED_SINGLE / NOT_VALIDATED según evidencia, y bloqueos para conciliación existente. No publicar archivos privados ni referencias de almacenamiento en GitHub.

## 8. Referencias y límites de implementación
- Rama histórica [feat/fm1-tutorial-studio](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/feat/fm1-tutorial-studio/fm1-practice/knowledge-base/emulator/headless): tutorial_studio.py (RPC) y tutorial_shot.py (importador offline).
- El importador actual fija explícitamente identidad Felucca, motor, duración y secuencia; no es un importador universal. El RPC inicial limita duración de pulsaciones y genera HTML con PNG externos. No cambiar esas restricciones para admitir otro firmware: requiere perfil aprobado, revisión y pruebas propias.
- Referencia histórica R7: 74 imágenes reportadas verificadas; menús, presets, persistencia, SONG y efecto de LOCK CUT ensayados. El procedimiento real incluyó conversión y composición local; no equivale a validación automatizada extremo a extremo del código de la rama. No se han reejecutado ensayos ni recuperado bytes R7 en esta publicación documental.
- Pendientes del módulo: segunda familia de firmware, integración automatizada, pruebas reales de navegador Android/ordenador, relectura binaria de copias y Biblioteca canónica.
## 9. Adopción por otros módulos
FIRMWARE LAB, QA, PRACTICE, AUTO PATCH y demás consumidores autorizados pueden citar este SOP para documentar rutas musicales y capturas. Cada uno registra revisión, perfil, alcance, evidencia y bloqueos en su ejecución ordinaria. La disponibilidad documental no acredita adopción ni habilita acceso a hardware. No crear servicio, agente ni permisos nuevos.
