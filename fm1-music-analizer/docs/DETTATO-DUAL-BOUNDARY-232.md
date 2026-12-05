# DETTATO-DUAL-BOUNDARY-232: rescate por dos límites corroborados

> **Validación posterior: FAIL como selector.** [Settel 257](DUAL-BOUNDARY-ARCHIVED-257.md) añadió un falso positivo con eco tras todas las guardas. Se conserva el resultado de desarrollo y quedan bloqueadas la selección y la activación.


**PASS en desarrollo, BLOCKED para selección y despliegue.** En el recorte exacto de [Tectonic 230](TECTONIC-COMMON-230.md), ocho identidades completas correctas reaparecen sin falsas adiciones en el ámbito puntuado ni pérdida de aciertos previos. La prueba no cambia la salida stock ni usa referencias durante la propuesta. No equivale a certificar reconocimiento de instrumentos, final audible ni generalización.

## Hipótesis y protocolo

Cuando REPAIR elimina una identidad por puntuación, un segundo decodificador puede coincidir con la altura, inicio y fin RAW bajo tolerancias estrechas. Acuerdo entre modelos sobre el mismo PCM es evidencia complementaria, **no independencia acústica ni probabilidad**. Un ataque falso, eco o interferencia común puede producir exactamente el mismo patrón de acuerdo. Solo modo diagnóstico.

Entrada: WAV verificado, duración, trazas RAW→tokens→REPAIR con enlaces íntegros, GROUPED válido y Basic Pitch stock del mismo WAV. Cada candidato transporta token y causa exacta de descarte, ambos eventos fuente, tiempos stock (sin redondeo durante la decisión) y SHA de realización. No atribuir programa GM desde el candidato ni generar una sustitución de varias notas.

```text
E = RAW con token descartado por puntuación, no por veto de ventana
para cada candidato de E con intervalo íntegro dentro del WAV:
    pedir una única nota BP de igual altura
      con |Δinicio| ≤ 25 ms y |Δfinal| ≤ 50 ms
    exigir que la nota BP solo corrobore un candidato válido de E
    abstenerse si alguna nota GROUPED de la misma altura
      comienza a ≤ 50 ms o se solapa más de 20 ms
    proponer alta de la geometría RAW original, no modificar GROUPED
si dos altas propuestas colisionan según esa misma guarda:
    abstenerse en ambas, sin desempate por referencia
```

Plan congelado `961bb57c3bfa0a17aa8bd61749b59ffe8ff061865966d27b6d66acda4dc8b068`, controlador `336f78d78f467c747a121bc6fa88f2479c5e86f1f7a9f6c4ab3a9019af2c11c4`. Sin cambio de umbral del reparador, sin unión automática ni confianza. Para transferir la hipótesis, usar las revisiones fijadas en 230, su verificador de realización y una revisión diagnóstica coherente con los testigos de 217; el cálculo no emite evidencia real desplegable. La aceptación predefinida en desarrollo exigió ≥1 completa recuperada, cero nuevas emisiones no emparejadas dentro del ámbito y cero identidades perdidas. Para adopción falta demostrar lo mismo fuera del banco de desarrollo, con más productores, fallos realmente recuperables y negativos difíciles.

## Resultados

- De **47** descartes por puntuación, 39 sin coincidencia BP de ambos límites con la regla fijada, ocho propuestas y ocho dentro de alcance. Cobertura de propuestas **17,02 %** entre candidatos a estudiar. Inicio y completa evolucionan por separado con los mismos recuentos en este banco: **144/16/30 → 152/16/22**, F1 **86,23 → 88,89 %**, precisión **90,00 → 90,48 %**, sensibilidad **82,76 → 87,36 %**. **+8/−0 identidades, +0 FP** en la referencia tonal parcial. Son 8 de las 21 completas adicionales del oráculo de 230, no una licencia para extenderlo a las otras. Se conservaron las reparaciones legítimas y el orden de salida previo.
- Pruebas posteriores sin cambiar parámetros, sobre archivos históricos de otras cadenas: tres brazos fijos Monodream, dos Paolo y la mezcla exacta Neon. **Cero propuestas** en los seis, incluidos los seis descartes por puntuación de Neon. Fueron controles fuera de desarrollo, no una reserva positiva nueva; ninguna evidencia de recuperación generalizable. Monodream D (bombo solo) se abstiene. No se convierte abstención en éxito musical.
- Controles duros pendientes: eco que engañe a ambos motores, continuidad modulada, percusión resonante, unísono con emisores diferentes y reataques con solapamiento real. QA estructural mínimo: colisión simétrica, candidato relinkado a otro token, inicio a ≤50 ms de otro evento de misma altura, solape >20 ms, veto de ventana, fin fuera del WAV, coincidencia no recíproca. Señal acústicamente indistinguible: abstención explícita.

[Evidencia sanitizada](DETTATO-DUAL-BOUNDARY-EVIDENCE-232.json) SHA-256 `1b49f21d4a7b68052b0b1f58c2955079e32040c0d158e39464e706bfcf6ecfbf`; controles 122/133 SHA `9f2a4d0fc6e77a18173fc9495a84956d8c68a1064304bcd04bb4fa87205360aa`; Neon SHA `698d8e67754f11dd87e14bce6366f22e9d77c7a8f3ad1d0685c1cb37d6dae66c`. Dependencias/recursos de inferencia en 230. El postproceso no se midió aisladamente; no atribuirle esas latencias. Mantener `confidence:null/BLOCKED_FOR_SELECTION`. Rollback: descartar la lista diagnóstica y devolver el baseline exactamente como se recibió. No se modifica la rama de Codex, la PR ni el maestro.


### Cierre de la fase 16B

**C · Rechazado como selector automático.** La [fase 16B](PHASE16B-SCIENCE-TRANSFER-INDEX.md#cierre-formal-dual-boundary-232) conserva el algoritmo y QA congelados, su resultado parcial de desarrollo y el negativo elegible de Settel. No recalibrar o retocar umbrales sobre 257–258. Un método nuevo exige evidencia adicional que permita distinguir una fuente o un evento, y validación independiente. No cambia ninguna salida stock.
