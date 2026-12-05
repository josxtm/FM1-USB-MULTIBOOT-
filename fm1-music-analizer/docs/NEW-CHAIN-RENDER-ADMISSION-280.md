# NEW-CHAIN-RENDER-ADMISSION-280 · Dos productores y dos cadenas nuevas

**Fase 16D · 5 de diciembre de 2026.** Un render pasa admisión temporal/técnica; el otro queda bloqueado. Todavía no son reserva musical ni un banco de entrenamiento. Sin selección automática. `confidence:null` / `BLOCKED_FOR_SELECTION`.

Fuentes: [catálogo de licencias de demos LMMS v1.2.2](https://github.com/LMMS/lmms/blob/v1.2.2/data/projects/demos/LICENSES.TXT), [Namitryus, K-Project](https://lmms.io/lsp/?action=show&file=1138) CC BY-NC, [Thaledric, Armageddon](https://lmms.io/lsp/?action=show&file=1947) CC BY-NC-SA según inventario de upstream; uso local no comercial, no se redistribuyen derivados. No asumir licencia del software para los proyectos.

**Protocolo previo** SHA-256 `19949bbbd6f7dc33730323f934d5a0a02be329dbace780469cb952d2235314b6`: catálogo local del AppImage LMMS 1.2.2. Pista absoluta 8 ZynAddSubFX de Namitryus y 12 VibedStrings de Thaledric. Retener primer patrón con notas no silenciado ordenado por tick, mover a tick 192, conservar cabecera e instrumento, quitar otras pistas/automatización y FX externos, usar master seco. AppRun con HOME nuevo, Qt offscreen, SDL dummy, dos renders por proyecto, 44,1 kHz f32 estéreo. Comparar hash y diferencia de PCM en las primeras 352.800 tramas sin rellenar. Cada patrón tenía 32 comandos antes del corte, no 32 notas comprobadas.

| Realización | Tramas de cada render | Prueba del PCM | Decisión |
|---|---:|---|---|
| Namitryus, ZynAddSubFX | 460.032 | 352.800 tramas idénticas, PCM SHA `bbe4d9ebd40228fe499ab2763f0ebafa79aca5436f9f91517c430c7025ed1998` | Admisión técnica, falta corroborar notas y soporte para evaluar. |
| Thaledric, VibedStrings | 334.080 | No alcanza geometría. Incluso en el intervalo común descriptivo: 218.534 tramas distintas; RMS diferencia 0,0110 FS. | Excluido; no rellenar, etiquetar ni entrenar. |

No se cambiaron umbrales, semillas ni se eligió el render favorable. Un resultado negativo de render no indica fallo musical de los motores. El proyecto congelado de Namitryus introduce un productor y una cadena fuera de los cuatro derivados del corte 278, pero no acredita todavía independencia del entrenamiento original de modelos externos, alcance de verdad ni generalización. Siguiente paso: corroborar soporte y altura y ejecutar stock solo tras congelar las referencias admisibles.

[Manifiesto y evidencia](NEW-CHAIN-RENDER-ADMISSION-EVIDENCE-280.json), SHA-256 `42b19938a4b6cd8abefc11502c63d7c12187e630f90d2667a0a79c305fc90272`. Audio, secuencias y proyectos quedan fuera del repositorio. Licencias y compatibilidad del laboratorio no son aval de una redistribución, Raspberry física o precisión del 95 %.
