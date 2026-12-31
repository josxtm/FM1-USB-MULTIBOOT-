# Incidencias · 0.1.0

- Resuelta en preparación Linux. Git devolvió “Failed to connect to proxy port 8080”. Lectura pública autorizada completada posteriormente. [Cargo rechazó 0.47.1](evidence/yanked.log) por retirada. Se fijó 0.47.2 según Cargo.lock de daw-ai. rustfmt ausente en perfil mínimo, instalado y formato comprobado.
- Abierta. Original ausente en workspace y búsquedas conectadas. Sin hash, metadatos, licencia del instrumento ni acreditación de su ABI o polifonía. Repetir con copia autorizada.
- Abierta. Solo objeto ARM64 y medición Linux. No se dispone de ejecución física acreditada. La prueba offline usa Cargo congelado y runtime sin imports de red. No se midió tráfico Android.

## 0.2.0 · 2026-12-31

- Resueltas la ausencia del original y la falta de enlace ARM64 de 0.1.0. Primera carga de laboratorio adelantada a la compilación de la biblioteca, “cannot open shared object file”. Se repitió tras compilar.
- Descarga inicial de JDK HTTP 403. Se usó Java 21 y ECJ. El error “LambdaMetafactory cannot be resolved” se corrigió añadiendo core-lambda-stubs.jar. Permanecen tres avisos de API obsoleta en Java para compatibilidad con Android 8.
- Cargo emitió “output filename collision” y E0277/E0308 al mezclar las pruebas con panic=abort global. Se limitó al comando de construcción nativa. Regresión posterior 7/7.
- Primer intento de trazado “PTRACE_TRACEME: Operation not permitted”. Repetición autorizada sobre el validador propio con cero llamadas de red.
- La comparación binaria de avisos detectó una línea vacía de diferencia en NOTICE.txt. El contenido coincide ignorando espacios finales.
- Abierto el rendimiento en tiempo real. En Linux el p99 a 16 voces excede el presupuesto. Sin teléfono, MIDI físico, perfil térmico ni latencia de extremo a extremo. Registro y seguimiento en REPORT.md.
- Custodia principal bloqueada por falta de interfaz de Biblioteca. La verificación del proveedor se distingue del SHA-256 calculado tras una descarga.
