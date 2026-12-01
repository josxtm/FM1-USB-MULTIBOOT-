# Arquitectura de investigación y alternativas

## Conectividad nativa

| Línea | Evidencia registrada el 29-11-2026 | Límite |
|---|---|---|
| AC791N/WL82 y SDK JieLi | Documentación del fabricante sobre Wi-Fi/Bluetooth y modos de red. | Capacidad del SoC no demuestra driver activo en un firmware determinado. |
| INTREPID 1.0 | Autor documenta conexión Wi-Fi y configuración en dispositivo o vía USB. | Mecanismo interno no publicado en fuentes consultadas; no se ha instalado. |
| RemoteFM1 0.4.0 | Paquete Wi-Fi separado; código y documentación de panel remoto; build/simulador según autor. | Build de prueba, sin BLE ni USB audio según registro; validación física pendiente en esa fuente. |
| fm1-base, biblioteca JieLi | Código de Wi-Fi y lwIP; opciones Wi-Fi y BLE excluyentes según configuración documentada. | No prueba cada firmware o versión. |
| fm1-base, pilas propias | Código para coexistencia BLE/Wi-Fi y red propia; UDP/AP documentados, sin TCP/DNS en revisión consultada. | Ensayo externo reportado de Optimist original, no certificación general. |
| Provisión por BLE GATT | Demo genérico de SDK. | No confirma implementación ni activación del FM-1 instalado. |
| m-bootloader | Especificación de arranque, recuperación y carga USB. | No documenta servicio Wi-Fi residente; no modificarlo. |
| Persistencia de credenciales | Almacenamiento propio de determinadas aplicaciones entre reinicios. | No hay contrato universal acreditado entre firmwares. |

Fuente canónica: [lote v0.1.0](../batches/2026-11-29-connectivity-wifi-v0.1.0.json), con referencias primarias y límites por registro. No se han vuelto a consultar sitios externos en esta normalización; las descripciones son históricas.

## Investigación complementaria

[PR #52](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/52) conserva cinco observaciones del BSP Felucca fijadas a una revisión: calibración RF dependiente de unidad, restricciones DMA, mapa de RAM de ejemplo, coordinación CPU1/CPU0 y riesgos XIP durante operaciones RF. Son observaciones de código, no instrucciones para intervención ni demostración de ejecución universal. No tratar esta PR como lote integrado ni modificarla desde documentación.

## Alternativa externa no invasiva

Una Raspberry Pi o un puente externo con Wi-Fi podría separar el transporte de la radio del FM-1. La viabilidad depende del protocolo expuesto por el firmware y del host externo; no demuestra Wi-Fi nativo, ni acceso a LCD o compatibilidad universal. La captura óptica es otra hipótesis de visualización, con latencia y calidad pendientes de caracterizar. No se ha implementado ni medido ninguna de estas alternativas en esta auditoría. Zero W mantiene su proyecto independiente.

```mermaid
flowchart LR
  S[Fuentes técnicas] --> W[FM1 WIFI: investigación]
  W --> B[Base central: lote]
  B --> A[ANALIZER: compatibilidad]
  A --> C[SCREEN: consumo validado]
```

El flujo representa responsabilidades, no tráfico observado. [Operación](OPERATION.md) · [Límites](KNOWN_ISSUES.md).
