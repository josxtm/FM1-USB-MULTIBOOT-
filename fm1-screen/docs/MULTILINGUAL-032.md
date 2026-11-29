# FM1 SCREEN comp.032 — Multilingual Edition
Estado: diseño aprobado; implementación y validación pendientes.
Base estable: 732022d4d3471ae34211c284ec70a12d3c6aadc8.
## Contrato
Selector ES · UK/USA · DE · FR · 中文 · 日本語 · РУС inmediatamente a la derecha del indicador de conexión, con altura y tipografía coherentes con el chip existente. No rediseñar ni desplazar controles. En espacios estrechos permitir desplazamiento horizontal del selector sin solapar otros elementos.
Idiomas es, en, de, fr, zh-Hans, ja, ru. Español por defecto. Persistencia local; cambio reactivo sin recrear Activity ni desconectar MIDI. Usar recursos localizados y contexto de recursos por idioma; no modificar Locale global. Mantener textos de hardware, LCD, notas, identificadores y valores de protocolo intactos.
## Implementación
Inventariar textos visibles y accesibilidad de ajustes, diagnóstico, conexión, compatibilidad, capturas, errores y temas. Extraer a recursos Android con claves estables, plurales y argumentos posicionales. Revisar traducciones técnicas y evitar traducir datos de firmware. Mantener mensajes dinámicos como identificador y argumentos, no texto ya traducido. Usar fallback de fuentes para CJK y cirílico. No tocar ANALIZER.
## Validación
Comprobar cobertura de claves y argumentos, ausencia de traducciones vacías, pseudolocalización, siete idiomas en móvil/tablet horizontal/vertical, temas, cambio durante sesión LCD, persistencia tras reinicio, comparación de geometría con 031, pruebas JVM/lint y resistencia. No declarar revisión lingüística nativa ni prueba física sin evidencia. Incrementar fm1Build a 32 solo al implementar. No publicar release ni fusionar sin aprobación.
