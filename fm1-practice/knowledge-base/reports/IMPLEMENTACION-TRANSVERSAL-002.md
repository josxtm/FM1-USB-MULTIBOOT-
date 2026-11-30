# MWAVE-FM1 — implementación transversal, informe 002
Fecha: 2026-11-30. Fase CHOA (primer incremento, pendiente de CI).

## Cambios
- PR #75 del informe 001 fusionada en 74820af160ada46b568da385e3b49fc113d82248; CI 46528064377 y 46528064419 correctos.
- Nuevo cho/delta.py: comparación determinista de hallazgos completos por ID y huella SHA-256; distingue inventario inicial, nuevos, modificados, sin cambios y no observados. No considera automáticamente resuelto un hallazgo ausente.
- sync_audit.py conserva todas las comprobaciones y el handoff existente. Emite choa-findings-delta.json y .md; admite --previous-handoff para aportar una línea base completa y conserva sus referencias y hashes.
- test_cho_delta.py añade seis pruebas de aceptación. No afirmar que se ejecutaron hasta comprobar el CI.

## Uso
Desde el directorio de trabajo, con dist ya construido:
```sh
python3 fm1-practice/knowledge-base/sync_audit.py --out dist --previous-handoff /ruta/verificada/choa-chocor-handoff.json
```
Sin línea base, los hallazgos se etiquetan como inventario inicial, no como novedades. Los niveles high/review son prioridades de triaje por tipo, no clasificación exhaustiva del riesgo. El informe incremental no concede permisos de ejecución ni sustituye la auditoría completa.

## Pendientes
CI, comparar dos informes reales, recuperar automáticamente una línea base verificable de Actions con revisión fijada y medir reducción de revisión repetitiva. No se ha reducido el coste de las comprobaciones completas ni se ha automatizado el cierre de conflictos. AUTO-RESOLVED v1.2 sigue en validación operativa; no alterar el caso SQ-80 ni simular acuses. CHOCOR es la siguiente fase de mejora una vez validado este incremento. Agenda y nodos pausados intactos.
