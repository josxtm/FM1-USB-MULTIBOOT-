# CHOA/CHOCOR — reconciliación verificable de efectos publicados

Fecha: 2026-12-02 (UTC). Validación local sobre revisión documental
`bfc4ef76031fa719c6f8810004eb7e7c86aa1884` y estado de nodos
`d8cae0805e0c56fc4be5efe79b3f8a5d163f73e2` con las referencias del inventario
fijadas por el workflow. Sin escrituras de estado ni invocaciones a nodos.

## Evidencia

- 111 pruebas en la base y 116 tras añadir cinco pruebas de reconciliación.
  Incluyen recepción con resultado equivocado, ausencia de acuse o resultado,
  y exclusión de tareas reasignadas, bloqueadas por dependencias o ya cerradas.
- Índices construidos desde los lotes reales: 75 tutoriales en all, 67 en
  PRACTICE, 8 en ANALIZER. Auditoría completa: cero errores, dos avisos
  (66 conflictos pendientes de revisión y una dependencia de `display.screen`).
  Esta ejecución local no acredita recuperación de una baseline de Actions.
- Caso real SQ-80: la tarea `choa-d6005e406932fd7cbcb1483b` sigue pending;
  la orden está completed; PRACTICE recibió el mismo commit
  `bf0c044bd244de85cfa3c56e12b5344a43bb02b6` y blob
  `f6507202f60148b0b615e045328e414e30aa8aeb`. El observador produce exactamente
  una fila `review_task_closure` para Knowledge Radar. No acredita incorporación
  al maestro privado ni cierra la solicitud general del catálogo.
- `AR-CHECK-002` se observó completada en tres de sus cuatro destinos;
  el acuse pendiente se mantiene como tal. Ver el informe del observador para
  identificar el destinatario y su estado, sin enviar una orden adicional.

## Criterios de cierre del módulo

1. **Auditar con procedencia:** inventario completo reproducible; comparar
   baseline verificada y fallback sin ocultar avisos. Probar ambas vías en CI.
2. **Coordinar sin duplicar:** seguir finding → tarea → resultado → acuse;
   separar cierre concreto y solicitud amplia. Reconciliación aprobada por el
   responsable, sin cambiar permisos ni ejecutar el efecto por segunda vez.
3. **Acreditar operación ordinaria:** observar el flujo autorizado en turnos
   reales, con IDs únicos, bloqueos recuperables y otro caso real distinto de
   SQ-80. Si falta un acuse, conservarlo como pendiente; no simularlo.
4. **Dejar trazabilidad:** informe con SHA, evidencia y límites. No reactivar
   Agenda ni Wi-Fi ni crear otra automatización.
