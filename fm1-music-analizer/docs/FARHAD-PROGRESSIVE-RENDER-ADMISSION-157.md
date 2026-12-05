# FARHAD-PROGRESSIVE-RENDER-ADMISSION-157: nuevo banco de notas de 24 ticks

**Fase 14 · PASS de render para TripleOscillator; mezcla y otra voz BLOCKED.** Nueva procedencia: [progressive house drop, de farhad](https://lmms.io/lsp/24637), licencia Creative Commons (by) indicada sin versión. Es un proyecto de producción electrónica, no una grabación comercial ni una prueba del FM-1. No se distribuye el proyecto, muestras, WAV ni eventos.

## Preparación congelada

- Original MMPZ SHA-256 38b8f30873d9f9a8cd8d17087dbd5c08a1c94a02fb5b60f6392c2c3f090ced3a. Metadatos de origen LMMS 1.3.0-alpha.1.943+c62b42a para Windows, XML31. Prueba en [AppImage oficial LMMS 1.3.0-alpha.2](https://github.com/LMMS/lmms/releases/tag/v1.3.0-alpha.2), commit 4e677cb, SHA-256 7580e832b9a10041ef632ebf2d70d588f41c31be8c6c80d1f9a96d1c0871298b, Linux. No se equiparan ambas cadenas.
- F renderiza el MMPZ sin cambios. T aísla la pista activa 0, TripleOscillator con su EQ; Z aísla la activa 5, BrightLead/ZynAddSubFx con su EQ. Índices base cero. Descomprimir zlib después del prefijo de cuatro bytes, conservar parámetros y clips de la pista elegida, dejando en el contenedor solo esa pista; los 128 objetos de nota siguen ordenados y sin cambios en ambos subproyectos. No hay arp ni generador de acordes en las dos pistas seleccionadas. No se conocen aún alturas acústicas ni límites audibles. Longitud programada: 24 ticks por nota, 128 BPM, 48 ticks por negra, nominal 234,375 ms; solapamiento entre comandos en cada pista: cero.
- Dos procesos por caso con HOME vacío distinto, Qt offscreen, SDL dummy. Ejecutar squashfs-root/AppRun render <proyecto> -a -s 44100 -f wav -o <archivo.wav>. Comparar bytes de RIFF data y forma, no cambiar WAV originales ni normalizar. Se admite solo audio estéreo f32 finito, no vacío, sin errores de dependencia, PCM idéntico y pico ≤1 FS. Los avisos de prueba de backend ldd/lsmod no son del proyecto.

| Brazo | Frames por render | Máximo cambio entre renders | Estado |
|---|---:|---:|---|
| F, original completo | 1.405.440 | 1,340852 FS | **BLOCKED**: PCM distinto, >1 FS y aviso XML |
| T, TripleOscillator aislado | 1.405.440 | 0 FS | **PASS de render**: pico 0,498901 FS |
| Z, BrightLead aislado | 1.405.440 | 0 FS | **BLOCKED de procedencia**: dos avisos Zyn de XML vacío por ejecución |

Z puede repetir un sonido sustituto o parcialmente cargado: no se acredita la identidad de la voz a partir de dos PCM iguales. F no se escoge retrospectivamente ni se declara clipeado solo por superar 1 FS en un WAV de coma flotante. T conserva el EQ original y queda como candidato de fuente aislada, no como réplica de toda la producción. Ningún motor de transcripción se ha ejecutado y no se usó el resultado para ajustar puertas. Métricas musicales y calibración SKIPPED; confidence:null y BLOCKED_FOR_SELECTION.

[Manifiesto de admisión con planes, WAV/PCM y SHA-256](FARHAD-PROGRESSIVE-RENDER-ADMISSION-EVIDENCE-157.json) · SHA-256 ea934921d75b278b20ac1894b83830822df59d62679f3dcd73a1e0f38acb016a.
