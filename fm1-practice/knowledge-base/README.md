# Base de conocimiento FM1 PRACTICE
Rama de trabajo existente: `docs/fm1-practice`. No modificar main, firmware, bootloader, SCREEN ni ANALYZER. El repositorio es público: solo textos propios, enlaces públicos y código; no subir originales protegidos, datos privados ni credenciales.

## Punto de intercambio entre hilos
- `batches/`: aportaciones JSON inmutables, una por investigación. El lote semilla incluye 31 tutoriales condensados, 44 fichas y 15 pistas documentales del módulo 0.3.0.
- `build.py`: valida, consolida e imprime un ZIP con HTML independiente offline y JSON para importar en el maestro.
- `import_zip.py`: recupera fielmente los datos originales de un ZIP local autorizado; valida antes de escribir. No sube imágenes ni ZIP de terceros.
- `CONTRACT.md`: formato y reglas de evidencia.
- El maestro de la Biblia permanece privado/local (véase manifiesto 1.0.0-FINAL); el módulo no sustituye sus contenidos.

## Flujo para RADAR y Biblia
Radar: leer este directorio y los lotes existentes, buscar novedades, producir un lote nuevo con fecha e identificador único, validar, crear PR a docs/fm1-practice. No sobrescribir datos previos. Para un resultado sin acceso a GitHub, entregar lote JSON versionado, sin afirmar publicación.
Biblia/Codex: leer la rama docs/fm1-practice, ejecutar build.py, importar knowledge-index.json agrupando por firmware y objetivo, conservar capítulos previos y citar fuentes. Resolver conflictos explícitamente. Mantener manuales, tutoriales y vídeos separados. No presentar como integración realizada hasta validar el HTML maestro.
Firmware Radar: aportar catálogo y versiones como lote de catálogo (sin sustituir manuales). Distinguir descargas, instalaciones y votos; no inventar datos.
GitHub Actions: workflow de comprobación y empaquetado, artefacto ZIP versionado; no publicar como release ni fusionar a main automáticamente.

## Comandos (desde raíz)
```sh
python3 fm1-practice/knowledge-base/build.py --out dist --version 0.1.0
python3 fm1-practice/knowledge-base/import_zip.py /ruta/FM1-PRACTICE-MANUALES-v0.3.0.zip --date 2026-11-29 --id manuales-original-v0.3.0
python3 fm1-practice/knowledge-base/build.py --out dist --version 0.1.1
```
La semilla es una adaptación condensada, no una copia exacta; importar el original permite conservar todos sus campos, sin eliminar la semilla histórica. Ninguna prueba física ni traducción íntegra queda certificada.