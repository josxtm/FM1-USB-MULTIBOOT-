# Incidencias abiertas
- TD3-001: motor DSP no integrado. F01/F02; impacto: no render WAV. Sin evidencia de compilación.
- TD3-002: equivalencia Devil Fish vs TD-3-MO no demostrada. F03/F07; impacto: fidelidad desconocida.
- TD3-003: protocolo exacto por firmware, secuenciador y USB sin validación. F04/F05.
- TD3-004: niveles eléctricos y temporización CV/Gate/Sync no caracterizados. F06/F07. No conectar hardware.
- TD3-005: licencias transitivas y revisiones de terceros no auditadas. F01; bloquea incorporación de código.
- TD3-006: integración universal FM1 y destino CHO no habilitados. F08; solo relaciones conceptuales.

## Actualización 2026-12-14
- TD3-001: referencia DSP operativa como diagnóstico; motor Acid-303 sigue bloqueado por DNS local (exit 128). Script x86 preparado. No sustituir por aproximación sin etiquetar.
- TD3-003: banco sintético y scheduler probados; firmware 2.0.1 externo documentado; codec MIT exacto y adaptador publicados, ejecución del adaptador pendiente. Track/song no documentado por SysEx. Triplet y gate ratio provisionales; mismo pitch con slide no equivale a dos notas MIDI superpuestas.
- TD3-004: segmentos gate lógicos disponibles, no voltajes, calibración ni puertos del SO.
- TD3-005: cinco pins y licencias iniciales, Open303 no verificada en raíz, dependencias transitivas pendientes. No binario AGPL distribuido.

- Native transfer: pinned source readable through GitHub connector, but local compiler cannot retrieve it (DNS; archive and raw access attempts also unavailable). Manifest and adapter ready; C++ stub only, not a real backend. Commander codec execution still pending. No new workflows created.
