# PITCH-PRIOR-RESIDUAL-NMF-216 · separación local condicionada por altura

Auditoría 024 · 05/12/2026. **FAIL como testigo independiente de reataque o fuente**. No se toca el audio de entrada, la transcripción stock ni los engines. `confidence:null` / `BLOCKED_FOR_SELECTION`.

**Hipótesis.** En el audio original, un diccionario no negativo que favorece el patrón armónico de la altura propuesta puede extraer una contribución más limpia que la mezcla. Distinto de cancelar el golpe por repetición o barrido. Su posible valor se mide conservando la nota real y rechazando atribución de resonancias, ecos y modulación, no únicamente mejorando el SNR.

**Protocolo previo.** Mono 22.050 Hz. STFT Hann de 512 muestras, salto 128, FFT 2.048. Tres bases h1–h4 con pesos fijos [1,.12,.02,0], [1,.65,.38,.20] y [.3,1,.6,.35]; perfil gaussiano σ=1,4·22.050/512 Hz. Nuisance: bases triangulares separadas 220 Hz, semiancho 220 Hz, más una base plana. Normalizar columnas por norma L2, activar a 10⁻⁴ y aplicar 65 actualizaciones multiplicativas euclídeas. Construir máscara Wiener de potencia 2, aplicar la fase de la mezcla y hacer iSTFT. Entrada solo original y altura propuesta (p64); nunca se usan stems en el ajuste. Salida: señal local estimada, sin decidir notas. Desarrollo: el WAV exacto 213 y 120 controles procedurales (20 por grupo, seed 216135). El ataque/gate del banco se usa solo para puntuar. Aceptación previa: conservar ataques y no producir testigo espurio en los negativos; reserva por productor solo después de pasar esa puerta. Plan SHA `e0ccbcecb917ac148dc5397fa02331b831e07cc97e6f66a3ac51a74179faba6b`, controlador local SHA `97560744310eb8168f56205200051cd8aca45a4f63707e22f0d83a2da117db1d`.

| Control | Resultado mediano en la ventana candidata |
|---|---|
| Pulso limpio | Conserva 99,98 % de proyección de la nota |
| Pulso + bombo sin resonancia compartida | Conserva 96,92 %; error RMS 0,08201 → 0,00397 FS |
| Solo ese bombo | RMS de salida estimada 1,22×10⁻⁹ FS |
| Bombo con resonancia a la altura candidata | Queda 0,02388 FS sin nota objetivo |
| Solo eco filtrado en amplitud del pulso | Queda 0,02275 FS sin ataque directo objetivo |
| Nota sostenida con AM, sin nuevo ataque | Queda 0,03426 FS |

En las cuatro regiones de señal directa del control de Codex, conserva entre 97,22 % y 99,09 % de proyección, pero **introduce señal** en los huecos PCM originalmente nulos: 0,00164–0,00200 FS RMS en las ventanas tras la salida del gate. Es un artefacto de reconstrucción, no una cola acústica real. En los negativos, la separación reduce interferencia fuera de banda pero **no** discrimina la causa de la energía a la altura objetivo. No usar la pista estimada como testigo de una nueva nota ni de su final. Coste del lote ~2,91 s, RSS 135,4 MiB (Python 3.12.16; NumPy 2.2.6; SciPy 1.17.0; BLAS 1 hilo), sin inferir notas, por lo que TP/FP/FN de eventos e identidades no medidos. Rollback: descartar la copia estimada. No abrir reserva musical si no se introduce una observación que pueda separar los negativos.

[Resultados agregados](PITCH-PRIOR-RESIDUAL-NMF-EVIDENCE-216.json), SHA-256 `b66e7f888be5c59ba65091142656a3664d73c3160e16e15e143837f5c9fe7f17`.
