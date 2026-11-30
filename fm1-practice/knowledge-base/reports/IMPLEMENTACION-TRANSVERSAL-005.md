# MWAVE-FM1 — implementación transversal, informe 005
Fecha: 2026-11-30.

## Base central
PR #78 fusionada en 96723ba2caa5c2289dc8e195cbcdde1047dcc733; CI 46529257252 y 46529257233 satisfactorios. El manifiesto de huellas sigue pendiente de adopción efectiva por los consumidores.

## PRACTICE: primer incremento
- integrate_unico.py incorpora una huella SHA-256 canónica del índice completo en el módulo generado, incluida la información de conflictos y metadatos.
- --skip-unchanged solo evita la regeneración si coinciden la huella, el contenido reconstruido y los enlaces activos. Las ediciones históricas sin huella requieren una primera integración. No certifica que un índice haya sido revisado.
- --single-html genera un ZIP de un único HTML; guarda el informe de integración JSON fuera del ZIP en la carpeta privada. El modo histórico se conserva para otros consumidores.
- Cinco nuevas pruebas sintéticas cubren idempotencia, cambios de metadatos, alteraciones del contenido, enlaces obsoletos y formato de entrega.

Ejemplo de uso en el circuito privado (índice previamente validado):
```sh
python3 fm1-practice/knowledge-base/integrate_unico.py --master /ruta/maestro.zip --index /ruta/practice-index.json --out /ruta/privada --version X-KB.1 --skip-unchanged --single-html
```

## Validación pendiente
CI de esta PR, adopción por la tarea productiva, comparación contra una copia autorizada del último ZIP privado, pruebas Android/iPad y medición real de regeneraciones evitadas. No se modificó ni se publicó el maestro privado. El skip es optativo para conservar el comportamiento previo. Los cambios de GUI o de versión por otros motivos siguen su propio flujo. Agenda y módulos pausados intactos.
