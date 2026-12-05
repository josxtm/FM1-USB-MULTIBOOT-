# Basic Pitch: contexto PCM frente al descarte de notas cortas · cortes 186–188

5 de diciembre de 2026 UTC. Fase 14. Desarrollo sobre los tres casos ya conocidos de [Bass House Template](BASSHOUSE-SHORT-CAUSAL-176-178.md), no reserva independiente. Se intervino en la señal suministrada al modelo, no se trasplantaron activaciones. El motor y los parámetros de producción no cambian. `confidence:null` / `BLOCKED_FOR_SELECTION`.

**Reproducción.** Proyecto público [Bass House Template](https://lmms.io/lsp/17600), o/_T_R_O_N_, CC BY sin versión precisada en la ficha. Reusar el render y los contrastes 176–177, no redistribuirlos. Stereo promediado y SciPy polifásico 44,1→22,05 kHz. Basic Pitch Python 0.4.0 (Apache-2.0), ONNX Runtime 1.20.1 CPU, numba 0.61.2, NumPy 2.2.6, SciPy 1.17.0; dos hilos intra y uno inter. Modelo SHA-256 `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`; decodificador `9c813509acf57ed9b902d2b9fcd9f8118b2c5ffe568a06df9cfa60f5c5ee2572`. Verificar PCM y salidas contra 177. Mantener ventanas, tamaño, solape, umbrales de ataque 0,5 y cuadros 0,3, duración mínima 11 frames; registrar en el chequeo de duración tanto cuadros originales como tras consumo. Comprobar paridad con y sin trazas. Evaluar objetivos por altura corroborada para el control y comienzo en ±50 ms del comando, no como prueba de nota completa; el intervalo B−D es soporte operativo, no Note Off ni final audible.

## 186–187 · Atenuar por delante y por detrás

**Hipótesis.** Ganancia contextual puede modificar la duración neuronal aunque la señal local quede intacta. En PCM modelo sin recortar, aplicar rampas coseno de 40 ms a 0 y a 0,25 de ganancia. 186: empieza a 0/40/160/320 ms después del final diferencial B−D y conserva el prefijo bit a bit. 187: termina a 0/40/160/320 ms antes del inicio diferencial, conserva el sufijo bit a bit. Las omisiones D reciben las mismas rampas para 0/40 ms. Coordenadas para diagnóstico causal, no entradas disponibles para un rescate en producción.

**Resultado.** Por sentido: 24 intervenciones A y 12 omisiones. Los 72 contrastes no emitieron ninguno de los tres objetivos en ±50 ms. En 186, las duraciones primarias no enmascaradas se mantuvieron en 10/4/1 frames en todas las variantes. En 187, se mantuvieron salvo por el tercer objetivo: los dos brazos inmediatos al inicio elevaron 1→3 frames, insuficientes para emitir. Las activaciones sí variaron en regiones cuyo PCM quedó intacto: cambio absoluto máximo en la columna de altura objetivo de 0,0303 (prefijo conservado, 186) y 0,0937 (sufijo conservado, 187), agrupado por la región conservada, no necesariamente en el cuadro del ataque. Otros eventos cambiaron; el manifiesto registra diferencias de tuplas, no falsos positivos musicales. **PASS diagnóstico causal, FAIL como rescate**. No normalizar ni atenuar la mezcla como corrector.

## 188 · Separar la primera diferencia de la nota siguiente

**Hipótesis.** En 177 retirar comandos siguientes modifica los últimos milisegundos del soporte B−D de la nota objetivo. La diferencia durante ese tramo y la de después tienen efectos distintos. Comparar señal A original, B sin comandos posteriores, D con el objetivo omitido. En los tres PCM de modelo no hay diferencia A/B antes del final de comando; el primer cambio >1e−5 FS aparece a +90,90 a +93,80 ms de los ataques, todavía **dentro** del testigo B−D (≈+123,55 a +123,92 ms).

**Algoritmo de diagnóstico.** Usar A + w(B−A); `w=1` hasta seis milisegundos antes del final operativo B−D y cae con coseno a cero al alcanzarlo. Probar la parte temprana, el complemento tardío `1−w` y la perturbación temprana de signo opuesto `−w`. Verificar que la parte no modificada es bit a bit igual; no suponer que B−A es un stem lineal ni que se puede obtener de una mezcla desconocida.

| Caso | Original A | Temprana | Tardía | Temprana opuesta | B completo |
|---|---:|---:|---:|---:|---:|
| 11 | 10 | **13 (emite)** | 9 | 5 | 19 (emite) |
| 15 | 4 | 7 | 4 | 2 | 16 (emite) |
| 17 | 1 | 1 | 1 | 1 | 9 |

Recuento de frames primarios **antes** de máscaras. En estas pruebas coincide con el consumido para los objetivos. En 11, la intervención temprana hace suficiente la activación sin tocar el audio desde el final del testigo en adelante; el evento aún acaba 39,819 ms después del testigo y cambian otras filas (+3/−2 tuplas exactas, incluidas las de este evento). En 15 y 17, aislar una parte no reproduce el efecto de B completo. D no genera ninguno de los tres candidatos objetivo. **PASS de causalidad acotada; BLOCKED como rescate**: la sustracción usa un render contrafactual, no el audio intacto, y no acredita identidades ni sensibilidad en otros productores. Abstenerse de una recomendación automática: no se dispone de aislamiento fiable de esa diferencia en mezclas desconocidas y no hay reserva.

[Manifiesto sanitizado](BP-CONTEXT-PCM-EVIDENCE-186-188.json), SHA-256 `fe120ad7f5d02121266bad7f90e1fc35f69204ace094175b58f224f1a9cdd480`. Planes congelados 186 `68f5b30a8fcf3822af67b21c5c34137cbf8f1f2361559675c730d169f9ba409a`, 187 `fcba1a311e571dd2fcd47ef7913491b83327dba23e0b64c5cabf3416f2c3c22f`, 188 `37795785d00eebeda345261352dafdc190ca2b983875c6f08cf8a0cc64018d25`. Tiempo de lote 2,74/2,81/1,33 s, RSS máximo 234 MiB; no es coste de producto. No se publica PCM, MIDI, pesos, ni código privado. No se modifica la rama de Codex ni el maestro.
