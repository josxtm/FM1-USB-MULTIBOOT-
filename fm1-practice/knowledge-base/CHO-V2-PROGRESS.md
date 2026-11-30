# Progreso de CHO v2

## Fases 1 y 2 · referencia y correcciones

- Base `7dfa109ad9446af8f14e6da3583350f9d9947615`. Pasaron 9 pruebas existentes. Se generaron cinco lotes con 45 tutoriales, 45 fichas, 18 pistas, 66 conflictos y cero registros sin destino. ANALIZER tenía cero registros.
- SHA-256 de JSON normalizado mediante `json.dumps(sort_keys=True, ensure_ascii=False)`: global `fad1ac9882b0990e80dce3c0aaef5a893cdc18a63c560ca50290a4583a87296f`, PRACTICE y alias `64193fde3fead3dcf95c913b32c24e91b802453758acc5ec1bb594b9d7cf50ed`, ANALIZER `5c84b6ee8459ef585f2465faae89922ef117563f2d606ad7282477262cc96d01`.
- Reproducidos con entradas sintéticas: propagación de contenido conflictivo, `TypeError` en estados malformados y aceptación de confirmed sin evidencia, clase de evidencia arbitraria y módulo de dependencia desconocido. ZIP y artefacto declaran versiones distintas en YAML. El generador y el auditor tienen listas de destinos separadas. Rutas huérfanas y ciclos eran riesgos sin comprobación; los lotes de referencia no presentan esos casos.
- #39 y #41 fusionadas. #40 abierta al consultar, con rama y lote existentes. Main `ddeadd23b63ab60d9ec5eef43f54ed0d72a16556` aún declara Wi-Fi sin rama.
- Inicio de los registros técnicos y la validación común en `cho/registry.py`, `cho/router.py` y `cho/validator.py`. Se eligió fijar un SHA de main y consultar el lote Wi-Fi de #40 como referencia externa. Pendiente conectar los módulos con el generador y ejecutar las regresiones.

## Fases 3 y 4 · registro y contrato

- Registros técnico y modular, validador común y enrutamiento dinámico conectados a `build.py`. PRACTICE y ANALYZER siguen siendo los únicos destinos de shared. Se conservaron los cuatro nombres de índice y el tipo original de las secciones de entrada.
- Se regeneró la referencia. Las únicas diferencias de JSON son los metadatos de conflictos. Los cuatro índices conservan íntegramente los registros, procedencia y estados de la base.
- `cho/deduplicator.py` conserva todas las variantes y limita el enrutamiento de una identidad conflictiva a los destinos declarados por la variante seleccionada.

## Fases 5 y 6 · motor y coordinación

- `cho/dependencies.py` identifica referencias inexistentes, ciclos y bloqueos. Las relaciones de investigación y opcionales no bloquean la ejecución.
- `cho/coordinator.py` valida solicitudes, respuestas, tareas e historial de eventos. `sync_audit.py` compara todos los índices con los datos de entrada y genera informes deterministas.
- Se mantuvo el formato de conflictos del índice. El informe de conflictos conserva ambas variantes completas.

## Fases 7 y 8 · estado y caso Wi-Fi

- Se incorporaron una solicitud de SCREEN, una respuesta documental preparada por CHO, un evento documental de WIFI y una tarea de revisión. La solicitud sigue pendiente de revisión. Se mantienen USB como requisito de SCREEN y Wi-Fi como investigación.
- Se validó el lote fijado a la PR #40 sin copiarlo. El evento documentado y la respuesta hacen referencia al commit de la PR. El informe registra la prueba física externa limitada a Optimist, junto a evidencia documental, código e hipótesis.
- Construcción, auditoría y CRC del ZIP ejecutados localmente. Cero errores y tres avisos por conflictos históricos, cobertura de dependencias y candidato de rama Wi-Fi.

## Fases 9 y 10 · regresión y Actions

- `test_cho.py` ejecutó AT-01 a AT-24. Pasaron las 24 pruebas de aceptación y las 9 preexistentes.
- El workflow ahora valida inventario y coordinación, ejecuta las pruebas y publica los índices e informes. El nombre del contenedor de Actions coincide con el nombre base del ZIP.
- Las referencias a main y al lote externo se fijan por SHA. Las ramas públicas observadas se leen aparte y se contrastan con el inventario.

## Fase 11 · documentación y entrega

- README, contrato, arquitectura, guía de uso, migración, pruebas y changelog actualizados.
- La corrección de inventario se publicó en [PR #42](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/42). El trabajo de CHO se mantiene en una PR independiente hacia la rama de conocimiento.

- La [primera ejecución de CHO en Actions](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46227406308) validó los registros, pero la suite preexistente de emulación no pudo importar Playwright. El workflow instala ahora la misma versión que el workflow de emulación. La suite se mantiene completa.
- Se verificó el importador real de ANALYZER y se ajustó la visibilidad de conflictos por destino. La comparación de refs remotas confirmó que el trabajo añadió las dos ramas de PR, con todas las refs previas en sus commits originales.
