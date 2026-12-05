# SYN-SE1-ADMISSION-290 / SYN-SE1-PITCH-291

**Fase 16D · 5 de diciembre de 2026 UTC.** Admisión de una fuente analógica externa sin depender del TD‑3‑MO del usuario. **FAIL** para asumir PCM16 en el conjunto y **FAIL** para usar las etiquetas de tecla sin un testigo acústico cualificado. Aprendizaje y selección **BLOCKED**. Estos ensayos no evalúan ni modifican transcriptores.

## Fuente y alcance

[WaivOps SYN-SE1 v1.0, Patchbanks y WaivOps](https://doi.org/10.5281/zenodo.13993751), CC BY 4.0 según el depósito. El conjunto reúne muestras aisladas de Studio Electronics SE1 con nombre de tecla y preset. Son muestras de una cadena, no tomas independientes de varios productores. No contiene en las etiquetas un reloj de disparo o de Note Off; no convertir posición del fichero ni cola en referencia de comando.

- JSON original SHA-256 `6cab4ea7a6e0798dc1d6c3cd799d58479de550efd2ba1bc8c86dafeabcaf4e16`.
- Archivo de audio original SHA-256 `a6879c92a15817887ca7733bf9738c75a19e047e8f732fa4b1d736700be74f89`. Ambos MD5 coinciden con el depósito.
- [Evidencia 290](SYN-SE1-GEOMETRY-EVIDENCE-290.json), SHA-256 `65955d90926b42c65f3327b2346a3d82beb25d6a548a4ccc48ab0b12607a6e86`.
- [Evidencia 291](SYN-SE1-PITCH-EVIDENCE-291.json), SHA-256 `c34da7c95b3bd242cc057a1c5a6fb14fb47e7b0546fd9328e4d347e15f9bdf67`.

## 290 · Identidad y geometría nativa

Cruce por basename con el JSON: 1.000/1.000 entradas únicas, 40 presets. Abrir dos veces cada WAV con Python `wave` y contrastar tramas, frecuencia, canales, profundidad y bytes PCM. Ninguna lectura no válida y ningún desacuerdo de geometría o PCM entre lecturas. El depósito los describe como 16 bit; se observaron **992 PCM16 y 8 PCM24**, todos estéreo, 44.100 Hz. La primera ejecución del piloto que suponía 16 bit se detuvo por el control de geometría; no mezclar sus ensayos ni convertir los ocho WAV para hacer pasar el control. Coste del censo: 1,018 s y 88.932 KiB de RSS en x86-64, Python 3.12.16; no es una medición en Raspberry.

## 291 · Testigo estacionario y criterio congelado

Hipótesis: la etiqueta nominal puede corroborarse en suficientes muestras como testigo limitado de altura, no como etiqueta integral de nota. Se conservaron los dos paneles definidos antes de puntuar: orden lexicográfico por basename, índices `25*j` y `25*j+(j mod 25)` para `j=0..39`; hay dos casos comunes. Se deshace el sesgo del primer panel con un segundo panel, sin sustituir el primero. Para conservar todos los originales, se lee PCM16 firmado little-endian o PCM24 con extensión de signo `(u xor 0x800000)-0x800000`, dividiendo por `2^(bits-1)` solo al calcular.

Para cada WAV, centro en la mitad de sus tramas, ventanas Hann de 64 y 160 ms en L, R y media L+R. FFT 65.536, máximo entre 25 y 500 Hz; abstención si RMS <0,0001 FS en alguna ventana o si los seis máximos no coinciden con la tecla nominal en ±50 cents (A4=440 Hz). No se rastrea el f0 ni se cambia la etiqueta. Control negativo con etiqueta +5 semitonos. Admisión de este testigo: ≥30/40 por panel y cero controles desplazados corroborados. El algoritmo y la tolerancia se mantuvieron; se añadió decodificación nativa de 24 bit tras la auditoría de geometría y antes de puntuar este corte.

| Panel | Filas | Corroboradas | Alguna ventana bajo el umbral RMS | Referencia desplazada corroborada |
|---|---:|---:|---:|---:|
| Paso 25 | 40 | 5 | 26 | 0 |
| Paso 25 + índice rotatorio | 40 | 8 | 16 | 0 |

78 muestras distintas; no sumar como 80 casos independientes. Un máximo fuera de tolerancia puede ser un parcial dominante, un cambio de altura u otra discrepancia; no es un falso positivo musical. Un centro de muestra bajo el umbral tampoco refuta el ataque. Coste: 1,765 s y 106.912 KiB RSS (x86-64, Python 3.12.16, NumPy 2.3.5). No se ejecutó Basic Pitch o Dettato; no hay TP/FP/FN de eventos, F1 ni afirmación de precisión musical o de independencia frente al entrenamiento stock.

## Transferencia y límites

- **Reproducir:** validar siempre profundidad, frecuencia, canales y tamaño de bloque PCM frente a fuentes externas; el campo editorial no sustituye al encabezado y la decodificación. Mantener el PCM nativo. Los SHA del manifiesto, protocolo y controladores internos constan en la evidencia agregada. Se documenta el método sin subir muestras ni archivos de origen.
- **No incorporar:** usar etiqueta de tecla como verdad de ataque, final o fuente; contar presets o versiones de la muestra como grupos independientes; completar el corpus mediante pseudorreferencias. No adaptar este criterio sobre el mismo resultado para aprobarlo.
- **Bloqueado:** sigue faltando un banco de producciones con audio y referencia sincronizados, negativos válidos y separación por productor y cadena. Sin entrenamiento, pesos, ni cambios de producción. Rollback: no aplica; no cambia ninguna salida. `confidence:null` / `BLOCKED_FOR_SELECTION`.
