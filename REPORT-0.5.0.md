# FM1-FLOW-LAB-005 · ADAPTIVE DSP SCHEDULER · 0.5.0
Fecha UTC 2026-12-31. Base 8fb289ff3e1b0006b0f6fb51ad75b5c0b536ecfe, rama lab/fm1-flow-lab-005. [Directiva](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8265995851), [QA física 0.4.1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8265599452).
**GO_EXPERIMENTAL_PARTIAL**: implementación, exactitud numérica, controles de persistencia, compilación y APK acreditadas. **NO-GO** para declarar 16/2 sin vacíos, p99 objetivo o tiempo real en tablet hasta repetir únicamente campaña focalizada. No SEQTIK, merge, WAV, hardware conectado desde nube, permisos nuevos ni costes.

## Estado y alcance
Se recuperó expediente 0.4.1 exacto (SHA256 d2237ca904df1d23bb21f21068ce6aa2128e8e303637aded6decee87bbeeb8e2; 114/114 hashes), 111/111 blobs de fuente coinciden con Git, dos APK históricos siguen en árbol base, no se replican en ZIP. FMX 629783 B SHA b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb; WASM SHA 5fb02aebb600edcc319d58e76e01e8c1115271831ea8e149a2e5ef081060be05; AOT ARM64 original 64276 B SHA 4134df0ffa347221c7d731f4956f21b0ea599791d8945b4889e4388e69e8505c recuperado y regenerado idéntico; host AOT 74264 B SHA 089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf. WAMR 2.4.1 b124f70345d712bead5c0c2393acb2dc583511de/Oboe 1.9.3 b15f5e39c01a7ada306d959e5129620b145fb8b4/Wasmi 0.47.2; mismos fuentes Rust, rack.hpp, FIFO, ABI, Cargo.lock, pines y licencias. No distribuir FMX/AOT ni sonidos. Se reconstruyó wrapper ARM64 con toolchain fijado (NDK r27c, Rust 1.90.0, SDK35, ECJ 3.39); no se cambian DSP ni sus pesos, no se incorpora motor externo. La biblioteca ARM64 cambió necesariamente por scheduler/JNI, no se presenta como byte idéntica a 0.4.1. 

### Base física comunicada y auditada
T60 Pro Android16, 8 CPU visibles, AAudio 48 kHz, bloque 256, búfer 480, campaña 245 s/ensayo, pausa 30 s; 15/15 clasificados, 10 completos (1 degradado), 5 overload, 0 errores nativos, 0 XRuns no equivale a ausencia de pérdidas (3980 huecos/893440 tramas globales). 8/1 media 4167 µs, p99 4700, 1 tarde y cero vacíos; 8/2 3238 µs, p99 4500, 180 tarde y cero vacíos; 16/2 5006 µs, p99 5800, 3415/45990 tardíos, 10 vacíos y 1504 tramas perdidas; 16/1,16/4,32/2 overload. Estado térmico 0, batería 24→28 °C. Objetivos 16/2: media ≤4267 µs (reducción ~14,8% vs tablet 0.4.1), p99 cota ≤5333 µs, 0 vacíos/tramas perdidas/XRuns. No se repiten 15 pruebas acreditadas; el dato físico se toma de auditoría, no se afirma nueva ejecución ni custodia del ZIP original del propietario.

## Arquitectura
* Perfil 0 REFERENCIA: partición contigua, todos los workers dedicados y productor espera; comportamiento funcional de 0.4.1, ahora instrumentado. Perfil 1 OPTIMIZADO: productor participa en render (N lanes = productor + N−1 workers), distribución equilibrada en franjas intercaladas, cada hilo crea/usa/destruye su Rack y exec_env WAMR o Wasmi. Lote inmutable, salida por pista independiente, orden de eventos por pista conservado y reducción original determinista por índice; gain/limitador no alterados. Con dos lanes solo notificación a un worker y espera final si falta trabajo. Baseline 1 trabajador conserva ruta serial. No se mueve instancia ni exec_env entre hilos; no se realiza work stealing.
* Perfil 2 AFINIDAD: únicamente workers dedicados, selección de CPUs permitidas por sched_getaffinity, orden según capacidad y frecuencia máxima observables (si N/D, ID estable). No se presume big/LITTLE. Sin root, no se eleva prioridad ni se fija productor/callback; se reserva margen de al menos una CPU; worker comprueba máscara efectiva, errno y rollback de fallo; su salida libera afinidad. Si ninguna afinidad se admite, perfil efectivo 1. No garantiza que scheduler no use misma CPU para productor/callback; se mide CPU inicial/última. CPU permitida y máscara low64, estado topología conocido, frecuencia/capacidad de CPU inicial y nice efectivos; N/D si no disponible.
* AUTO workers: 1 en ≤4 pistas, 2 en ≥8 según CPU, opción explícita 1/2/4/8. Al iniciar una nueva sesión, utiliza la mejor media de candidatos locales de mismo modelo, CPU, pines, carga y perfil con ≥60 s objetivo, target completo y métrica limpia (cero gaps/missing/XRuns, p99 ≤5333, media ≤4267, workers admitidos), no aplica datos de otro equipo. Candidato heurístico, no certificación física; sin migrar durante un bloque ni aumentar voces. Si no hay evidencia, fallback por carga. AUTO benchmark permite pares explícitos; default cinco: 8/1 ópt, 8/2 ópt, 16/1 ópt, 16/2 ópt, 16/2 afinidad. Opcional referencia, optimizado, afinidad, A/B de mismos pares, 16/4 y 32/2 exploratorio y matriz histórica completa explícita. No repetir 15 por defecto.
* No se duerme/suspende process() por ausencia de gates/salida cero, no se modifican LFO, fases, efectos, colas ni mezcla. Sigue la optimización anterior: omitir solo suma host de bloque exactamente cero sin gates. Se mantienen los 16 gates objetivo por instancia, no contador real de voces.
* Telemetría preasignada: 19 métricas anteriores intactas por posición, 18 campos globales de perfil y 22 por cada una de hasta ocho lanes (213 total); medias, máximos, p99 de eventos, render, wake, job, despacho, barrera (espera del productor tras propia parte), mezcla; histograma cota de 100 µs, agregación ns. Publicación de perfil atómica por secuencia cada 64 bloques y final, puede estar hasta 64 bloques por detrás en checkpoints. No I/O, allocation, locks ni cambios en callback Oboe; éste sigue consumiendo FIFO y anulando solo salida final en TEST SILENCIOSO. El tiempo de barrera de referencia incluye render ajeno; no es todo overhead puro.
* AUTO BENCHMARK conserva checkpoint 5 s, fsync/rename, STOP, reanudar, errores y parciales, térmica/batería/latencia, watchdog y exportación local. CSV conserva nombres previos y añade campos de perfil/lane, JSON incluye configuración persistida, HTML muestra perfil, p99, barrera y criterio objetivo. COMPLETE significa target alcanzado; campo rt_assessment distingue TARGET_CLEAN (criterio objetivo), TARGET_DEGRADED, TARGET_NOT_MEASURED y NOT_COMPLETE. No supone validación acústica. Configuración anterior sin campos nuevos se lee con matriz histórica/ref por defecto. Identidad nueva independiente lab50; historial anterior 0.4.1 sigue en su instalación y su ZIP exportado, no se migra sandbox.

## Verificaciones
RED de contrato C++ scheduler y JNI Java focus ausentes en base. GREEN: 4 grupos planificador (18 pares compatibles × tres perfiles, ownership, CPU, histograma), 47/47 JVM regresión journal + 14/14 nuevas pruebas focalizadas/telemetría/selección adaptativa/RT, parser MIDI PASS. 5 comparaciones A/B contra Rack stock y referencia: cuatro WAMR (8/2, 16/2 opt, 16/2 afinidad, 16/4 opt) y Wasmi 2/2; 512000 valores de control en memoria, máximo error 0, energía no nula y 80 bloques de colas conservados por caso. Incluye notas simultáneas, release/retrigger, cambios de parámetros, eventos por pista, rechazo inválido, cola de 1024 + overflow + recuperación, aislamiento 16, prueba FIFO mute final con iguales frames/gaps. Sin WAV. No repetir bancos históricos completos.

### Resultados host focalizados
Los datos son Linux x86_64 compartido, sin reloj Oboe/temperatura real. No extrapolar al T60. Todas las filas usan mismo FMX y AOT host fijados. Presupuesto 5333,33 µs. Bancos reproducibles de 500 bloques y 16/2 1000 bloques con taskset CPU0–3, cálculos en memoria. Métricas de lane agregan calentamiento de 24 bloques; totales externos excluyen calentamiento.

#### Matriz variante, 500 bloques (32/2 100)

| Pistas | Workers | Perfil | Medición | Bloques | Media µs | p99 µs | Tardíos | Barrera media µs | Agregación ns |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 2 | 0 | 1 | 500 | 1820.59 | 6115.75 | 11 | 1781 | 378 |
| 8 | 2 | 1 | 1 | 500 | 1441.95 | 4679.64 | 3 | 171 | 158 |
| 16 | 2 | 0 | 1 | 500 | 3718.83 | 23558.13 | 54 | 3700 | 348 |
| 16 | 2 | 1 | 1 | 500 | 3639.73 | 14064.47 | 62 | 630 | 691 |
| 16 | 2 | 2 | 1 | 500 | 4279.48 | 13004.40 | 111 | 721 | 780 |
| 16 | 2 | 1 | 0 | 500 | 5759.49 | 22927.53 | 194 | -1 | -1 |
| 16 | 2 | 1 | 1 | 500 | 4589.30 | 14565.68 | 124 | 773 | 3588 |
| 16 | 4 | 1 | 1 | 500 | 3534.08 | 10134.56 | 57 | 1255 | 704 |
| 32 | 2 | 1 | 1 | 100 | 8020.03 | 15654.83 | 92 | 823 | 1680 |

#### 16/2 focalizada, 1000 bloques, mismo cpuset 0–3

| Pistas | Workers | Perfil | Medición | Bloques | Media µs | p99 µs | Tardíos | Barrera media µs | Agregación ns |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | 2 | 0 | 1 | 1000 | 3894.95 | 13569.79 | 125 | 3834 | 456 |
| 16 | 2 | 1 | 1 | 1000 | 3256.07 | 13016.66 | 91 | 560 | 565 |
| 16 | 2 | 1 | 0 | 1000 | 3479.39 | 8298.44 | 55 | -1 | -1 |
| 16 | 2 | 1 | 1 | 1000 | 3279.00 | 10933.04 | 62 | 300 | 371 |
| 16 | 2 | 2 | 1 | 1000 | 3737.60 | 11593.48 | 146 | 1103 | 533 |
| 16 | 2 | 0 | 1 | 1000 | 3184.11 | 6961.62 | 38 | 3104 | 400 |

Banco de 1000: promedio de dos referencias 3539,53 µs, dos optimizados instrumentados 3267,54 µs (−7,7%); espera del productor 3469→430 µs (−87,6%). Tardíos agregados 163/2000 vs 153/2000. Afinidad en host funcionó (worker CPU0, errno0), pero media 3737,60 µs y 146 tardíos/1000; no imponer. En banco 500, 16/2 optimizado 3639,73 vs referencia 3718,83 µs (−2,1%), p99 altos; 8/2 mejora media 1820,59→1441,95 y 11→3 tardíos. Variabilidad entre corridas elevada; el host no demuestra objetivo físico −14,8% ni p99 ≤5333 µs. Agregación medida ~0,37–0,57 µs en focalizada; el A/B instrumentado vs desactivado se solapa con ruido de scheduling y no permite cuantificar overhead total aislado con precisión. No medir falsa latencia ni XRuns fuera de Oboe.

## APK, admisión y protocolo de tablet
FM1-FLOW-LAB-005-0.5.0-arm64.apk: 2.548.286 B, SHA256 0fcf8cf9868a740bc439a1038f0d295b23ec2627bc726f84fb63f4031f27a1be. DEX dd6e7079374fe6cac079b49ad5c1b3665f20b16ed9fdf086fa52f11d51983688; nueva libflow.so 665d8143f889c96327de68f17db5d8c3763c5105ac0f69d3fa079476250502e9. Certificado experimental a87395cb4d9b914339582f445c525dec2cffa8c18433d718096d213b1810298f, v2/v3, 8 CRC, ARM64 PT_LOAD/ZIP 16 KiB, min26/target35, package org.fm1.flowlab.lab50 versionCode6, sin permisos ni claves. DEX playNative descriptor (J[B[BIZIZI)I coincide con JNI nueva; pines y 6 símbolos presentes. Sin emulador Android operativo, no se acredita ejecución en tablet.

1. Instalar junto a 0.4.1; importar mismos FMX/AOT. Usar misma ruta AAudio, temperatura y búfer. INICIAR TODAS: configuración focalizada default (5 pruebas con ocho CPU). Primero 10 s para verificar telemetría y persistencia si necesario, luego 245 s para comparar con 0.4.1. Pausa 30 s, térmico 3, batería 40 °C como físico previo. No activar matriz completa. Mantener primer plano.
2. Exportar ZIP CSV/JSON/HTML. Evaluar exclusivamente 16/2 optimizado y 16/2 afinidad: media ≤4267, p99 ≤5333, cero gaps/frames/XRuns observables, misma carga/tiempo; revisar 8/1/8/2 y 16/1. Si afinidad falla o degrada elegir perfil no fijado. Opcional A/B y 16/4 si evidencia lo justifica; 32/2 solo exploratorio. No confundir TARGET_CLEAN con aceptación acústica ni capacidad universal. Mantener 0.4.1 intacta.
3. Dictamen: GO a prueba experimental; NO-GO a certificar 16/2 (o 32) sin vacíos hasta físico. No ampliar polifonía ni modificar SEQTIK.
