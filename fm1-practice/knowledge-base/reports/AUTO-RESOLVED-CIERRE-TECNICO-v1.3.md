# AUTO-RESOLVED v1.3 — cierre técnico y adopción individual
Fecha: 2026-12-01, Europe/Madrid.

## Evidencias del protocolo común
- PR #85 fusionada 1eedebf790f46fb41bc1f5db6d602d620581de78; 90 pruebas y verificación de órdenes/paquetes en run 46534341029.
- PR #86 fusionada a353c49f0f617c2b482a54ecae02a5c3427da917; 102 pruebas, sincronizador 46536562358, catálogo 46536562254 y Emulator QA 46536562245 satisfactorios.
- PR #87 fusionada aac65b722e381c70233f9094796a89e8ce42180c; 111 pruebas, sincronizador 46537568079 y catálogo 46537568048 satisfactorios. Log del job 142267454543: CHOA baseline verified a353c49f0f617c2b482a54ecae02a5c3427da917; auditoría 0 errores, 2 avisos. Recuperación automática real de línea base; escenarios de API/digest inválido cubiertos por pruebas. PR #83 cerrada por sustitución.
- SQ-80: resultado integrado en bf0c044bd244de85cfa3c56e12b5344a43bb02b6, blob f6507202f60148b0b615e045328e414e30aa8aeb. Cierre recuperado 680d1d9ffcc59f66d508948eced06306a381abef; recepción PRACTICE c6b9eab3ccf03f6288286d4ad94ef82198094def. Lectura posterior confirmó un cierre, una recepción, sin duplicados. Invocaciones manuales separadas, no ciclos ordinarios.

## Ensayo controlado real de conflicto de escritura
Rama aislada protocol/auto-resolved-cas-validation-v13, basada en aac65b722e381c70233f9094796a89e8ce42180c. Archivo fixture reports/fixtures/auto-resolved-cas-test.json, fuera de telemetría y de lotes. Se empleó la API real de GitHub de lectura y actualización por SHA, no un mock.
1. Creación de registro vacío: 1ce484b953af9835c7f34cd8c5ba9f2f5cbd0c7a.
2. Dos lecturas independientes: mismo blob 9cf7a4300ddbe1aeb7ffb436834796a201521552.
3. Escritor A añadió CAS-FIXTURE-A: 16c273e6a87188e384a803ea1d45019041114af5; blob 7f4f778e2c0288bc19abbd5af5ecee6cf20102e2.
4. Escritor B intentó actualizar usando SHA antiguo: GitHub respondió HTTP 409, no reemplazó el resultado de A.
5. B releyó el SHA nuevo, preservó A y añadió CAS-FIXTURE-B: 8fdd782bc4a6dfcd80df2d4019a4697e61f6ac0b; blob 2078a4d52ed7c2485349c703e63f64386e0ea258.
6. Relectura: dos IDs distintos, ambos registros conservados. La comprobación de ID existente indicó que no se requiere repetir la escritura.

Resultado: validado rechazo de escritura obsoleta y reconciliación por SHA e ID en API real con una intercalación controlada de dos escritores lógicos. No es una carrera espontánea de dos automatizaciones ni una garantía de ejecución exactamente una vez. No se toca la rama de estado ni se fusiona el fixture.

## Dictamen
Protocolo común v1.3 técnicamente apto para incorporación individual bajo autorización del usuario. Comunicación, recuperación y resolución local tienen código y pruebas integrados; la adaptación por nodo no exige un agente ni una capa adicional. Los nodos activos existentes tienen instrucciones v1.3 verificadas por lectura de sus tareas; las últimas ejecuciones ordinarias consultadas todavía son anteriores a la implantación. No certificar aún sus ciclos autónomos. No se localizaron ejecuciones CI por SHA de fusión en la consulta realizada; el CI de PR y la recuperación real están comprobados. Los dos avisos de auditoría no están cerrados.

A partir de esta entrega distinguir cierre técnico común de certificación individual. Incorporar solo nodos expresamente indicados por el usuario. La tarea transversal existente sigue comprobando ciclos ordinarios ya autorizados, sin extender alcance ni modificar visor. WIFI y SCREEN pausados, Manager/Zero W/Multiboot aplazados. Sin pruebas físicas ni cambios de hardware.
