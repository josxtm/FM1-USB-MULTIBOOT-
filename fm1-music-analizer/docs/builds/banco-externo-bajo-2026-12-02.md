# Prueba externa: bajo eléctrico anotado

2026-12-02 UTC. Prueba de diagnóstico, no un lanzamiento ni una evaluación en techno. Fuente: [IDMT-SMT-Bass-Single-Track, Jakob Abeßer / Fraunhofer IDMT](https://doi.org/10.5281/zenodo.7544099). Se verificó el MD5 publicado, `c85540c664e8b13badd86880bacf11fa`. No se redistribuye audio ni anotaciones.

Se evaluaron las 17 pistas oficiales (948 notas). Se usaron las etiquetas originales de altura, ataque y final; sin ajuste de modelos ni transposición. Los tres motores recibieron el mismo audio, el mismo banco inicial de detecciones y 120 BPM fijos como valor de prueba, no como tempo certificado de las grabaciones. Altura MIDI exacta, inicio a ±50 ms y final a ±50 ms o ±20 % de la duración, lo que sea mayor. Emparejamiento uno a uno. Solo 166 notas de referencia entran en MIDI 45–84, el rango del detector experimental.

| Motor | Aciertos completos | Falsas detecciones | Omisiones | F1 completo, todas las notas | F1 completo, MIDI 45–84 |
|---|---:|---:|---:|---:|---:|
| v2.62 | 42 | 1861 | 906 | 2,95 % | 4,06 % |
| [v2.63, variante de 855 notas](v2.63.md) | 41 | 1883 | 907 | 2,86 % | 3,92 % |
| [v2.64](v2.64.md) | 45 | 1961 | 903 | 3,05 % | 4,14 % |

En v2.64 se emparejaron 100 notas por altura e inicio, pero solo 45 incluyendo el final. El rango no explica por sí solo el resultado: el F1 sigue siendo bajo dentro del rango. La v2.64 añade 3 aciertos completos y 100 falsas detecciones respecto a v2.62. No se recomienda promoverla a producción con esta evidencia. El ensayo no separa el impacto del tempo supuesto, el rango, la diferencia de timbre ni la sobreproducción de candidatos.

Siguiente: hacer un diagnóstico de falsas detecciones y desfases de final con tempo documentado, y reservar un conjunto distinto de techno con MIDI realizado y WAV alineados. No reutilizar el presente conjunto como validación independiente tras ajustar con él.

[Índice del módulo](../../README.md)
