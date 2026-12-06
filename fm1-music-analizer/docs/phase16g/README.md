# Prototipo experimental de reataque · 16G

No es un corrector validado. No se toca el motor, ni se cambian pesos o referencias. Para probar únicamente la lógica de selección, la comprobación temporal y la seguridad del intervalo:

```sh
python qa.py
python run.py entrada.wav sha256 raw.json grouped.json resultado.local.json
```

Entradas: WAV con SHA-256 esperado y dos listas JSON de tripletas `[altura MIDI, inicio en s, final en s]` de las salidas **tonales** RAW y GROUPED del mismo Dettato stock y del mismo WAV. Elimina las filas de kit solo al preparar esas dos listas, no de la evaluación global de otros experimentos. Sin Basic Pitch, etiquetas, stems, referencias de reloj externo o estados privilegiados. Salida local con hipótesis, métricas de tiempo, esquema auditado y lista experimental en memoria; no publiques las notas individuales.

Dependencias Python 3.12.16, NumPy 2.3.5 y SciPy 1.17.0 en x86-64. Para reproducir las entradas de motor, fija Dettato 2.0.1 y los pesos de origen conforme a su licencia ([repositorio](https://github.com/kobimusic/dettato)); no están incluidos. [Informe final](../PHASE16G-FINAL-299-300.md). Cero cambios de producción. Rollback: no usar el archivo de salida; ninguna sustitución se activa.
