# FM1 Artist Lab · BB-002 · Informe técnico para DOTJAV

**13 de diciembre de 2026 UTC · CODEXJAV · Revisión r1**

Adaptadores offline para leer y generar un subconjunto de proyectos y presets de Felucca, SLOOP y Hortator. Las pruebas usan exclusivamente datos sintéticos creados para verificar los adaptadores. La revisión de los seis MIDI y los perfiles JSON, la comprobación del SHA-256 del RC1 y la comparación musical quedan pendientes del archivo original. La evidencia de esta entrega es de software local.

## Formatos comprobados

| Destino | Proyecto / patrón | Presets y límites |
| --- | --- | --- |
| Felucca | FUN10, 3.840 bytes, con cuatro pistas, hash FNV-1a, pasos, motion y locks. El adaptador escribe el registro binario y lee también el objeto de trabajo de un `felucca-backup` validado por el lector original. | `felucca-library` v1. La frase de usuario admite hasta 16 pasos monofónicos, tie y ratchet. El proyecto completo tiene campos que la frase de usuario omite, entre ellos NUDGE y locks. |
| SLOOP | `.sloopsong` v1. Contenedor JSON con CRC-32 por objeto, bucle FUN6 de 3.816 bytes, secciones A–D y orden opcionales. El adaptador genera e inspecciona el bucle y comprueba su FNV-1a con el importador nativo. | También usa `felucca-library` v1. El identificador compartido convive con motores y parámetros propios. El perfil de 16 pasos de SLOOP conserva accent, slide y tie. Sus ratchets se guardan en el proyecto. El adaptador rechaza frases de biblioteca cuyos flags resultarían modificados. |
| Hortator | `hortator-project` v2 con FDRG de 3.840 bytes, banco LKB1 de 3.208 bytes y variaciones VAR1 opcionales. El adaptador comprueba tamaños, CRC-32, hash del registro y enlace al banco de locks. | `hortator-presets` v2, hasta 96 slots con modelo, ocho controles de voz y FX. El editor importa v1 con migración de 128 slots. El adaptador rechaza una migración con pérdida de slots. |

Fuentes fijadas: [Felucca, protocolo y formatos](https://github.com/hugelton/Felucca/blob/f5b8b5d84fa322ec662f8918d78701a7366345d9/web/EDITOR_PROTOCOL.md) · [SLOOP, código de proyecto](https://github.com/isod89/sloop-fm1/blob/bac9c05ea7627449405aa10e48da21d75b6c8c56/firmware/src/project.c) · [SLOOP, editor y biblioteca](https://github.com/isod89/sloop-fm1/blob/bac9c05ea7627449405aa10e48da21d75b6c8c56/web/editor.html) · [Hortator, protocolo y formatos](https://github.com/DeadActive/hortator/blob/44c9ad4aa57bebf63f412bd552e57143c30b4065/web/EDITOR_PROTOCOL.md).

## Diferencias de representación

- **Canales y percusión.** Felucca asigna por defecto las pistas a CH1–4, con asignación configurable al usar MIDI IN TRACK. Su grid DRUM de ocho carriles incluye 56. SLOOP tiene tres pistas de síntesis y una de percusión de 16 carriles, con canales predeterminados 1, 2, 3 y 10. Su mapa canónico incluye 49. Hortator tiene ocho pistas; en ROUT NOTE, CH10 y la nota asignada al modelo seleccionan el golpe. Su kit documentado incluye 45 y 49. Los adaptadores usan notas canónicas para los grids y rechazan las que queden fuera. [Felucca MIDI IN](https://github.com/hugelton/Felucca/blob/f5b8b5d84fa322ec662f8918d78701a7366345d9/web/EDITOR_PROTOCOL.md) · [SLOOP, mapa de carriles](https://github.com/isod89/sloop-fm1/blob/bac9c05ea7627449405aa10e48da21d75b6c8c56/firmware/src/drums.c) · [Hortator, MIDI](https://github.com/DeadActive/hortator/blob/44c9ad4aa57bebf63f412bd552e57143c30b4065/docs/manual/10-midi.md)
- **Microtiming.** Felucca guarda −8…+7 en dieciseisavos de paso y reproduce el desplazamiento con QUANTIZE OFF. SLOOP guarda −32…+31 en sesentaicuatroavos de paso. Hortator usa −50…+50 en centésimas de paso. Las pruebas comprueban la representación exacta en cada unidad y el rechazo de valores fuera de rango.
- **Locks.** Felucca comparte 128 entradas de motion y locks entre sus pistas. SLOOP guarda hasta 24 locks por pista. Hortator lleva los locks y motion en un banco enlazado al proyecto. El subconjunto común del adaptador usa LEVEL. Se probó la conservación del valor y de la posición, sin medir la respuesta sonora.
- **Reloj.** Felucca guarda la fuente INT/USB/TRS en el proyecto. En SLOOP, SYNC de entrada y CLOCK OUT viven en ajustes del equipo; el campo histórico `G_CLOCK` del proyecto controla CLICK en la revisión fijada. El adaptador exige `clock: null` para SLOOP. Hortator guarda CLK y SYNC; las pruebas consultan los campos serializados. Jitter, deriva y propagación física de Start/Stop quedan pendientes. [Felucca, MIDI clock](https://github.com/hugelton/Felucca/blob/f5b8b5d84fa322ec662f8918d78701a7366345d9/web/EDITOR_PROTOCOL.md) · [SLOOP, asignación de parámetros](https://github.com/isod89/sloop-fm1/blob/bac9c05ea7627449405aa10e48da21d75b6c8c56/firmware/src/params.c) · [Hortator, MIDI](https://github.com/DeadActive/hortator/blob/44c9ad4aa57bebf63f412bd552e57143c30b4065/docs/manual/10-midi.md)

## Pruebas y reproducción

| Prueba | Resultado |
| --- | --- |
| BB-002, `python3 -m unittest -v` | 14/14 PASS. Tres ciclos plan → proyecto → plan → proyecto con igualdad de bytes al volver a escribir el fixture. Cobertura adicional de bibliotecas, corrupción CRC/FNV, objetos duplicados, cruces de formato, acentos, locks y entradas fuera de rango. |
| Felucca y SLOOP, `tests/project_test.c` de cada fuente fijada | PASS en Linux x86-64, compilados como ejecutables de host con los encabezados generados y la biblioteca matemática. |
| Hortator, `node web/editor/test_editor.mjs` | 234/234 PASS. La primera ejecución falló en la generación de tablas con `cc -O0` por ensamblado `csync/ssync` ajeno a x86-64. La repetición con un envoltorio temporal que añade `-O1` al compilador de host eliminó ese código sin uso y permitió comprobar los datos del editor. |

El paquete privado contiene el README con las instrucciones de checkout de fuentes fijadas. Ejecutar `bash build-host.sh "$BB002_SOURCES" "$BB002_BUILD"` y después `python3 -m unittest -v`, con ambas variables exportadas. El código utiliza los serializadores de host de Felucca/SLOOP y los códecs de editor de Hortator. Las pruebas se ejecutaron con GCC 14, Node 24 y Python 3.

El adaptador genera una sola rejilla de semicorcheas con longitud común y presets base. La inspección proyecta eventos, nudges, acentos y locks LEVEL. Quedan fuera de esa proyección las variaciones, los arreglos, la duración de notas y otros parámetros creativos. Conservar el original para editar proyectos existentes. Las diferencias de mapa, precisión temporal y reloj documentadas sirven para diseñar la comparación posterior, que requiere el RC1 original.

## Coordinación y archivo

Base arquitectónica de MWAVE-FM1 fijada en el commit `775e552231ed0f671506ba7d144c0c70d26069f7`. Este informe es el punto de consulta para DOTJAV en la rama de investigación solicitada. El código y las pruebas se conservan en el canal privado de entrega. SEQTIK, MUSIC THEORY, los firmwares y las pruebas físicas quedaron fuera del alcance correctivo.

MWAVE-FM1 v1.4 · **VALIDATED_SINGLE**. Réplica Dropbox **HASH_VERIFIED** por relectura de bytes, igualdad de tamaño y SHA-256 e integridad ZIP. Biblioteca central **BLOCKED_ACCESS** en este entorno. Segunda copia **PENDING_REPLICA**. Las referencias privadas y el comprobante se registran fuera del repositorio. [Directiva MWAVE-FM1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/775e552231ed0f671506ba7d144c0c70d26069f7/FM1-CENTRAL-ARCHIVE.md)
