# TECTONIC-HISTORICAL-RECLIP-223: reproducir el recorte exacto, no un render nuevo

**PASS técnico de identidad local. No resuelve el render histórico desde cero.** La copia del render histórico *resuelto* permite regenerar el recorte del banco 70 byte a byte. El WAV del render nativo distinto no se admite por cercanía de nombre ni tamaño.

| Elemento | SHA-256 |
|---|---|
| Render completo resuelto, entrada histórica | `4966d7cead5ded924658827f686258b2693b763757ce54df651f04ccfc1e8bea` |
| WAV recortado y WAV histórico (coincidencia exacta) | `61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8` |
| PCM float32 estéreo, little endian | `63d197a8f2e6b09ffc6bcb32dcf0e927447e40ca2dbd613843db5a0d70739bd1` |
| Referencias congeladas | `84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386` |
| Render completo nativo no admitido (222) | `43eb9c440ca074da5e350e2d45e14b290009ba7a4b3b4e25335981d4ef89870c` |
| PCM del mismo recorte de ese render nativo | `00328197635119070c4cbd5a8f5f32f2e29e00bcfdd29f27ab9b93b70abd579c` |

Con SciPy 1.17.0: leer PCM estéreo float32 a 44.100 Hz, conservar exactamente las tramas inicial 604.800 incluida y final 1.209.600 excluida, escribir 604.800 tramas sin saturar, normalizar o remuestrear. Hay picos >1 FS en la señal original que se mantienen. El contrato de [realización 208](realizations/TECTONIC-FARBRO-FROZEN-70.json) se ejecutó con `realization.py` de la PR #119 en `fd27757`, SHA de módulo `8b09a9f98e31bb103ca64f21dbb8aa77257af0f4f3bd4769cfbb77dcd2bb181d`: PASS contra proyecto, referencias y WAV recortado correctos. Rechaza el negativo por discrepancia de contenido. Se conserva la etiqueta `new_render` del manifiesto histórico; al no aportar un segundo manifiesto independiente, el verificador devuelve `verified_pcm_relation:unverified`, sin negar la comparación directa de bytes entre WAV locales. Identidad de archivo no autentica procedencia.

La [receta de render y licencia de Farbro](LMMS-RENDER-REPRODUCTION.md) sigue vigente. 190 comandos congelados (174 puntuables con las guardas históricas); no se recontaron métricas musicales. Un nuevo render solo se admite como PCM exacto si coincide el hash del bloque, independientemente de sus chunks RIFF. No se publica ninguno de los WAV, muestras o proyectos. El ensayo 221 aplicado ahora al PCM correcto da razón estéreo 0,135–0,138 pero residual 0,234–0,235; **se abstiene**. No prueba ausencia de dos fuentes, solo falta de admisión por la regla propuesta.

[Evidencia 223](TECTONIC-RECLIP-EVIDENCE-223.json), SHA-256 `48b83eb3519ec4debbc16343511247eb1e9e405e61e07eaee3c5165ffee6d289`. Tiempo 1,19 s, máximo 183 MiB incluyendo verificación y análisis. Rollback: eliminar el recorte derivado, conservar los artefactos históricos y no alterar las referencias.
