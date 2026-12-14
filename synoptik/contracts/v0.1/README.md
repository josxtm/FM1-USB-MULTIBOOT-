# SYNOPTIK — contrato común v0.1 (propuesta F01/F02)
Dirección técnica. Base 6cd2c69320d11b3d811178d13891521a0ef3cec4. Kotlin/JVM puro, sin dependencias Android/OpenCV. Revisar por CODEXJAV/CODEXJOS y DOTJOS antes de congelar. No es APK ni detector.
 
## Integración
- Coordenadas normalizadas del fotograma ya orientado y sin espejo; esquinas físicas TL/TR/BR/BL en sentido horario con y hacia abajo. Orientación incierta requiere confirmación. Validación de convexidad básica, no sustituye filtros de detección.
- sourceId + sessionId + sequence identifican cada cuadro. Nueva sesión al reconectar o cambiar fuente. Adaptador rechaza secuencias atrasadas/duplicadas; gestionar por sesión y panel. No reciclar identidad silenciosamente.
- hostTimeNs y nowNs comparten reloj monotónico del host. HOST_RECEIPT solo mide edad desde recepción, no latencia óptica; distinguir captura calibrada. No renovar timestamp al repintar. Recalcular presentación aun sin nuevos cuadros.
- presentation es política sin estado: ocultar píxeles si perdidos/caducos/identidad ambigua; 500 ms umbral inicial configurable. REPLAY y SYNTHETIC nunca LIVE. DEGRADED puede mostrar píxeles actuales con aviso. Indicador LIVE significa fuente actual aceptada, no latencia certificada. Rechazar vídeo repetido en transporte si puede detectarse.
- Adaptadores entregan buffers con propiedad explícita y liberación; contrato de buffers, formatos, layout persistente y seguimiento temporal aún pendiente. No incluir copia 4K por panel; cola latest-only.
- No transmite MIDI ni modifica instrumentos. Imágenes reales sin reconstrucción generativa.

## Prueba local reproducible
Desde esta carpeta:
```sh
kotlinc OpticalContract.kt ContractTest.kt -include-runtime -d contract-test.jar
java -jar contract-test.jar
```
Ejecución local real: Kotlin/JVM 1.9.0, JRE 21.0.12.1, 15/15 checks PASS. Casos: quad válido, cruzado, degenerado, NaN, USB actual, límite edad, timestamp futuro, ocultación, identidad ambigua, sin píxeles, nueva sesión, desconexión, replay no LIVE, escaneo inicial, pérdida panel A independiente B. No Android ni USB físico probado.
SHA-256 de archivos locales ensayados:
- OpticalContract.kt: 7560c087bb954b0fd267f024a3e2cfc576c1cc7b54a37ca3a38754cf1ff8a753
- ContractTest.kt: 9a5eb63d8f2cf53f4b9328f8fa1705f6837a1046ff9acd01384c2963ad0dfe33
