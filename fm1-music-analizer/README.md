# FM1 MUSIC ANALIZER

Motor experimental para extraer eventos de nota de una grabación. La entrada actual usa WAV mono o estéreo, hasta 60 segundos y con tempo conocido. La salida es un CSV con altura MIDI, inicio y final. Este módulo es independiente de **FM1 ANALIZER**, que investiga protocolos y compatibilidad del sintetizador.

## Historial de compilaciones y ensayos

| Fecha UTC | Versión | Estado | Evidencia |
|---|---|---|---|
| 2026-12-02 | v2.77 | Candidata experimental; comparación v2.76, audio real y simulador FM1-GM | [Verificación independiente](docs/builds/v2.77-verificacion.md) |
| 2026-12-02 | v2.64 | Rescate aditivo experimental; 12 mezclas, 580 notas | [Ficha de la v2.64](docs/builds/v2.64.md) |
| 2026-12-02 | v2.63 multiumbral | Variante experimental; 12 mezclas, 577 notas | [Ficha multiumbral](docs/builds/v2.63-multiumbral.md) |
| 2026-12-02 | v2.63 | Experimental, validada localmente con audio sintético | [Ficha de la v2.63](docs/builds/v2.63.md) |

Para cada entrega o intento relevante, registrar fecha UTC, fuente de evidencia, cambios, artefactos, resultados, errores y próximo paso. Distinguir pruebas locales, CI, audio sintético y grabaciones reales. Conservar los intentos fallidos y no crear una versión de producto para un cambio solo documental.

## Validación externa

- [Prueba de diagnóstico con 17 grabaciones de bajo eléctrico](docs/builds/banco-externo-bajo-2026-12-02.md): no valida el motor para techno.

## Guion vigente: EXTERNAL INTELLIGENCE v1.0

La fase de investigación, comparación e integración externa queda incorporada al guion. Ver el [protocolo común, inventario de 12 fuentes y pruebas](docs/external-intelligence-v1.0.md). Se mantiene intacto el maestro y no se sustituye el motor propio sin una reserva independiente y pruebas de no regresión.

## Prioridad de desarrollo

1. Validar la transcripción con grabaciones electrónicas reales y anotaciones alineadas.
2. Identificar dónde se pierden notas y comprobar que las mejoras no introducen falsas detecciones.
3. Evaluar la integración con la interfaz y FM1 PRACTICE cuando la validación externa lo justifique.

Esta rama es documental. Los ZIP privados, las grabaciones, el código del motor y los enlaces privados no se publican aquí.

[FM1 DOCUMENTATION STANDARD v1.0](../FM1-DOCUMENTATION-STANDARD.md) · [Inventario del ecosistema](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/PROJECTS.json)
