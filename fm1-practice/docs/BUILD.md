# Producción y empaquetado privado

## Entradas verificadas
- Maestro privado más reciente autorizado, con SHA-256 y estructura comprobada. No usar RC17 si no se ha reconciliado con RC37.
- Índice PRACTICE de una revisión fijada de la base central, con auditoría y huella verificadas. No usar el índice global o ANALIZER.
- Directorio de salida nuevo; nunca sobrescribir una edición.

## Generación del índice
Desde la raíz del repositorio, con Python 3, en una copia de revisión fijada:
```sh
python3 fm1-practice/knowledge-base/build.py --out dist --version VERSION_KB
```
Consultar el informe de conflictos y el artefacto CI correspondiente. Los índices y huellas generados no son archivos maestros de producto.

## Integración en entorno privado
```sh
python3 fm1-practice/knowledge-base/integrate_unico.py \
  --master /ruta/privada/maestro.zip \
  --index dist/practice-index.json \
  --out /ruta/privada/salida \
  --version VERSION_NUEVA --skip-unchanged --single-html
```
Los marcadores VERSION_KB/VERSION_NUEVA y rutas deben sustituirse por valores reales verificados. Si existen varias ediciones internas, seleccionar --entry exacto; si procede, --manual. No forzar una selección ambigua. El integrador añade contenido y enlaces, no certifica fusión pedagógica completa. Con --single-html, el informe queda fuera del ZIP; conservarlo privado.

Si la huella no cambia, registrar no-op sin generar otra edición por el mismo índice. Verificar CRC, inventario de exactamente un HTML, nombre/versión, SHA-256, sintaxis, navegación, audio y pruebas visuales antes de entrega. Registrar resultados y conservar maestro anterior.

[Pruebas](TESTING.md) · [Registro](releases/README.md) · [PR #79](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/79).
