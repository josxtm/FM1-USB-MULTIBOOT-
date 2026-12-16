# Seguridad y límites operativos

- RX ONLY al iniciar y al perder una autorización; la escucha no equivale a compatibilidad acreditada.
- La única familia con ensayo activo documentado es Atlatl V1.2.5 USB, con identidad elegible, consentimiento y QueryGate. Ventana limitada, cancelación y recuperación acotada; seguir [especificaciones](docs/PROTOCOL_SPECIFICATIONS.md).
- No enviar operaciones de panel, comandos experimentales, cambios de firmware, Flash, bootloader o hardware. No extender autorización a otros firmwares por parentesco, descriptor o coincidencia de cabecera.
- El importador Python y el lector Android separan referencias de catálogo/perfiles operativos; `allowsTx=false` y `physicalVerified=false` exigidos. Un dato documental nunca acredita una prueba física ni concede TX.
- Capturas, ZIP y JSON se validan y limitan según código. No publicar diarios sensibles, claves ni secretos. La sincronización compartida es opcional; revisar su contrato antes de publicar evidencia.
- No marcar un hallazgo como verificado físicamente sin instrumento, firmware y sesión concretos. Ante una escritura de efecto incierto, verificar el estado antes de repetir.

[Prueba física](docs/TEST_REPORT.md) · [Arquitectura](ARCHITECTURE.md) · [AUTO-RESOLVED](docs/AUTO-RESOLVED.md).
