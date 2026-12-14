# TD-3-MO EMULATOR LAB · v0.1.0-RC1

**RC1 validada en Linux dentro del alcance virtual.** [Instalación y validación completa](docs/LINUX-RC1.md) · [Validación final TD3-CJ-003](evidence/TD3-CJ-003/README.md) · [Estado de integración](INTEGRATION-STATUS.md).

Banco independiente y sin interfaz gráfica para estudiar el comportamiento analógico y digital del Behringer TD-3-MO. El motor original **Acid-303** genera audio offline desde Python. La equivalencia física con un TD-3-MO sigue pendiente. Sin acceso a hardware, firmware, ROM, GUI ni SDK de Akai.

[Escuchar el WAV sintético](evidence/TD3-CJ-001/audio.wav) · [Mediciones y límites de TD3-CJ-001](evidence/TD3-CJ-001/README.md) · [Historial](HISTORY.md)

## Compilar y ejecutar Acid-303

Desde `td3-mo-emulator/` con Python 3.12+, Git, un compilador C++17, sh, grep y sha256sum. Probado en Linux x86-64. La primera compilación descarga [Acid-303 de sd88me](https://github.com/sd88me/mpc-vst-acid303/tree/a4b6d227000abaac707228fcf0f5f448b2519a92). También se puede proporcionar un checkout local limpio en esa revisión. El build comprueba los nueve blobs del [manifiesto](tools/acid303-manifest.json) antes de invocar el compilador.

```sh
sh tools/build_acid303.sh third_party/acid303 output/build
(cd output/build && sha256sum -c SHA256SUMS)
python3 -m td3mo.run fixtures/native.json output/session --backend native --executable output/build/native_voice
python3 -m tools.qa_acid303 output/build/native_voice > output/qa.json
```

La sesión requiere un directorio nuevo. Los resultados son `audio.wav` (PCM16 mono), `trace.json` (MIDI y sincronización lógicos) y `report.json` (controles, picos, recortes y SHA-256). Usa solo un ejecutable de confianza. El puente exige una ruta explícita y falla si el motor falla. La etiqueta `external_native_unverified` indica que la CLI admite programas externos y no autentica por sí sola el origen de un binario. Para esta compilación se puede cotejar el SHA-256 de `executable_sha256` con [el registro del build](evidence/TD3-CJ-001/build.sha256).

Para la validación completa, ejecutar desde una copia nueva el comando siguiente, que incluye compilación, recuperación de las dos dependencias de prueba y ejecución de 132 pruebas en cada modo de Python, más las comprobaciones de pista y del escenario universal.

```sh
sh tools/validate_rc.sh output/rc1-final
```

El script configura las tres dependencias. Al ejecutar unittest manualmente sin `TD3MO_NATIVE` se omiten once pruebas. Sin las fuentes de LINK y FM1 Emulator Lab se pierde también cobertura de interoperabilidad y del escenario universal. El análisis adicional genera medidas, incluidos 120 segundos a ajustes extremos. Ante niveles altos, la opción nativa `--prevent-clipping` atenúa la toma completa antes de convertirla a PCM16. La conversión predeterminada mantiene el audio anterior y avisa si recorta. Véanse [pruebas y criterios](evidence/TD3-CJ-001/README.md).

## Patrones y diagnóstico

La sesión acepta `steps` normalizados o `pattern_message_hex` (trama SysEx completa de 123 bytes), exactamente uno de los dos. Con SysEx, `triplet` viene del patrón. El banco de 64 posiciones es sintético. Se conservan el códec MIT de TD-3 Commander y su [licencia](td3mo/vendor/LICENSE-TD3-COMMANDER.txt). El reloj MIDI usa 24 PPQ, Sync lógico admite 2/24/48 PPQ y el tono se expresa en octavas. No se envían mensajes físicos ni voltajes.

```sh
python3 -m td3mo capabilities
python3 -m td3mo.run fixtures/diagnostic.json output/reference --backend reference
```

La referencia aproximada se mantiene para diagnósticos independientes. El [patrón nativo](fixtures/native.json) conserva las notas, tiempos y repeticiones de [diagnostic.json](fixtures/diagnostic.json) y expresa el nivel del suboscilador con la clave nativa `subOsc`.

## Documentación y licencia

[Guion](ROADMAP.md) · [Arquitectura](ARCHITECTURE.md) · [Auditoría y atribuciones AGPL-3.0](UPSTREAM-AUDIT.md) · [Incidencias](KNOWN_ISSUES.md) · [Fuentes](SOURCES.json).

Acid-303 utiliza la voz TB-303 de Lemus modificada por sd88me. Las fuentes y los ejecutables de terceros se quedan en el entorno de compilación. No hay integración automática con FM1 ni destino CHO habilitado. Alta documental propuesta en [PR #244](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/244). Se aplica el [estándar documental](../FM1-DOCUMENTATION-STANDARD.md).

## TD3-DJ-001 · Interoperabilidad diagnóstica
[Auditoría, comandos y pines](docs/TD3-DJ-001.md) · [Matriz de panel y puertos](docs/TD3-DJ-001-MATRIX.md) · [Protocolo físico futuro](docs/TD3-DJ-001-CALIBRATION.md). La CLI `td3mo.interop` verifica una sesión existente, no ejecuta el motor ni envía datos. No hay perfil TD-3-MO admitido por FM1 Emulator Lab v1.

## TD3-DIR-001 · Núcleo digital
[Memoria persistente, comandos virtuales y recepción MIDI](DIGITAL-DIR-001.md). Consultar [estado de consolidación](INTEGRATION-STATUS.md) antes de utilizar el conjunto.

### Verificación de sesión nativa (TD3-INT-002)
```sh
python -m td3mo.interop output/session fixtures/native.json --expected-report-sha256 <PIN_INFORME> --expected-executable-sha256 <PIN_EJECUTABLE>
```
Los dos pines deben provenir de una fuente independiente y confiable, no calcularse de un recibo no confiable para darlo por bueno. El verificador revisa artefactos y metadatos, no ejecuta ni autentica el binario ni verifica bytes F32 ausentes. No cambia la elegibilidad del contrato FM1 v1. La [relectura del recibo nativo](evidence/TD3-CJ-002/README.md) incluye ambos pines y puede repetirse sin compilar.

## TD3-DJ-002 · Propuesta universal offline
[Contrato, escenario, pruebas y límites](docs/TD3-DJ-002.md) · [Puertos lógicos y calibración futura](docs/TD3-DJ-002-PHYSICAL.md). Perfil TD-3-MO separado. El escenario conserva FM1 v1 intacto, usa sumideros simulados y no activa consumidores ni destinos CHO.

## TD3-DIR-002/003 · Secuenciador, panel y audio experimental
[Track y transporte](DIGITAL-DIR-002.md) · [Panel y audio](DIGITAL-DIR-003.md). Los nuevos modelos son experimentales, con recibo separado de la sesión nativa histórica. Consultar [puerta de RC1 consolidada](RC1-CONSOLIDATION.md) antes de utilizar el conjunto.

## TD3-RC1-INT-004 · Banco persistente y panel
[Edición, lectura SysEx y prueba reproducible](docs/TD3-RC1-INT-004.md). BankPanel conserva el snapshot virtual, sin hardware. La [pista nativa con banco](evidence/TD3-CJ-003/track-native/acceptance.json) pasó en Python normal y optimizado.

## Publicación y mantenimiento FM1
[Acta RC1 y catálogo de capacidades](RC1-ACCEPTANCE.md) · [guion vigente](ROADMAP.md) · [aviso transversal y alta #244](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/244). Rama canónica feat/td3-mo-rc1-consolidated; revisión funcional verificada por CODEXJOS 39652299480b777ae4f434782d6b01502ee2d37d. Aplican [AGENTS.md](../AGENTS.md), [FM1 DOCUMENTATION STANDARD](../FM1-DOCUMENTATION-STANDARD.md) y [archivo central privado v1.4](../FM1-CENTRAL-ARCHIVE.md). Los responsables revisan esta fuente en sus ciclos autorizados. No se crea nueva automatización ni se habilita AUTO-RESOLVED. Publicación de fuente/documentación no equivale a acuse de consumidor, instalación o respaldo privado; estado de archivo de esta publicación pendiente de comprobación.
