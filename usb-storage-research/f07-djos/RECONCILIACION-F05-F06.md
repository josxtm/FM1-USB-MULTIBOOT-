# F07 — Reconciliación normativa F05/F06

2026-12-20 · Complemento al CONTRACT.md fijado en 1d51fd5a5bf1b2c48a0b04b1d0fe931baacfa533. No altera esquemas ni ejemplos; prevalece sobre referencias provisionales y estados históricos de dependencias.

## Referencias definitivas
- F04 d479d6fd41491d1825805f7d0539bd056ea72f3a: CLOSED_SYNTHETIC, resolución #263 comentario 7890687500.
- F05 6ba3a771ec1cccafced837a8f4b4b0d182cd650a: 34/34 controles del productor; OLD 856014, NEW B36014, NOR sintética 1 MiB; UNKNOWN denegado. Supervisor confiable, RDID, perfil fijado, capacidad, BPB y SHA de A, autorización ligada a operación, plan, generación y destino. Seis operaciones admitidas, 25 rechazos sin mutación, tres controles de aislamiento. Backup/restore solo primera transacción A y destino vacío autorizado; no se añaden operaciones backup/restore al envelope v1.
- F06 2e614524ef87e8b5d5b3b04028709887453c0777: 19/19 modelo lógico; pendrive para datos, ESP32-S3 selector activo, m-card experimental, M-Flasher taller y M-Unbricker rescate. No acredita arranque pasivo, slots físicos, rollback durable ni compatibilidad universal. MULTIBOOT permanece pausado.

## Matriz de compatibilidad
| Área | Resolución |
|---|---|
| Identidad | Compatible con F05; proveedor verifica evidencia confiable, no declaraciones JSON. UNKNOWN sin operaciones. |
| RW A | F04 conserva dos transacciones; F05 acredita backup/restore de la primera únicamente. No extrapolar. |
| Recibos | CSW no es DURABLE; recuperación por status es requisito de interfaz, no API desplegada. |
| F06 | Modelo de actualización separado de MSC; no importar su selector atómico como garantía física. |
| Originales | ORIGINAL_FW_RESERVED sigue denegado; expediente FLUTTER separado, sin ejecutor acreditado. |
| Hardware | PHYSICAL_RESERVED denegado; F08 separado. |
| Consumidores | Solo candidatos documentales; sin ACK, activación ni cambios en dispatcher. |

GO documental para F07 reconciliada, condicionado a auditoría de integridad/custodia conjunta. NO-GO activación. No se repiten pruebas ni se modifica F04. Los 10 controles F07 son conformidad offline del productor, no prueba de backend. Este complemento es documental y no introduce nuevos requisitos de cierre.
