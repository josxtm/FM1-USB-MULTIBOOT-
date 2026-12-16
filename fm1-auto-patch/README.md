# FM1 AUTO PATCH
**Selecciona. Adapta. Protege. Instala. Toca.**

AP-MASTER-001 v1.0 · Infraestructura inicial · Android USB Host. Aplicación independiente para catálogo FWSC, adaptación LCD, copias, validación e instalación autorizada. Audio nativo en FM-1 hacia L6. Sin Raspberry, cámara, modificación física ni flasheo inalámbrico.

**Estado:** documentación inicial y contratos; no APK, conversor, transporte físico ni recuperación certificados. Escritura física NO-GO.

- [Guion maestro](MASTER.md)
- [Arquitectura y seguridad](ARCHITECTURE.md)
- [Fuentes candidatas](UPSTREAM.md)
- [Estado y ejecución](STATUS.md)
- [Reglas de admisión](core/gate.py)
- [Pruebas offline](tests/test_gate.py)

Desde este directorio: `python3 -m unittest discover -s tests -v`. Solo fixtures sintéticos; no USB ni acceso a red. Respetar AGENTS.md y FM1-DOCUMENTATION-STANDARD.md de la raíz. El código de producto permanece en esta rama. Sin fusiones automáticas.
