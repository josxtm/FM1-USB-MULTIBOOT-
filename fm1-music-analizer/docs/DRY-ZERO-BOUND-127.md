# DRY-ZERO-BOUND-127 · cota de soporte sonoro, sin reescribir notas

**2026-12-04 · Fase 14 · FAIL V1; V2 PASS de control de desarrollo, BLOCKED para producción.** Usa [dos renders aislados de jon frost](FROST-TRIPLEOSC-BANK-125.md), que ya están abiertos en desarrollo. No es una reserva independiente. No convierte duración en Note Off ni cambia Basic Pitch, el maestro o Codex.

**Hipótesis:** en una fuente aislada seca y con PCM verificado, es posible anotar un intervalo de silencio digital dentro de una nota emitida sin afirmar cómo o cuándo se cerró su comando. Útil cuando el detector prolonga la salida claramente fuera del soporte sonoro; inútil para mezclas con reverberación, instrumentos simultáneos, señales no nulas, identidad no acreditada o entradas censuradas. La anotación propuesta es `observed_segment_end_upper_bound` para ese segmento físico local, no para el evento musical completo.

## Regla probada sin etiquetas como entrada

Entradas: PCM estéreo f32 de fuente aislada seca, procedencia de render y hashes verificados, lista stock de eventos y sus vecinos. Salida: una cota en segundo/muestra para señal observada, o abstención con motivo. No se toca inicio, altura, duración, rol ni ningún evento original.

1. Rechazar si intervalo inválido, <120 ms, falta fuente seca o si otro evento stock se solapa >25 ms.
2. En un candidato buscar dentro de la duración original el primer tramo de 64 ms de cero digital **en ambos canales**, al menos 55 ms tras el comienzo y al menos 50 ms antes del final stock. Antes de ese tramo exigir 48 ms de soporte inmediato con ≥90 % de muestras no nulas. No sustituir cero exacto por una caída de amplitud.
3. Si la onda vuelve antes del final stock con más de 15 ms de margen, abstenerse. La cota es la primera trama cero del tramo que cumple las condiciones; la tolerancia de borde no certifica el resto de la nota.
4. V1 aceptó erróneamente un segmento que no comenzaba con el evento stock. V2 exige un bloque inicial de hasta 12 ms con ≥90 % de tramas no nulas comenzando dentro de 35 ms del inicio stock. El cambio está declarado tras el fallo y no se presenta como acierto ciego.

## Resultados

| Conjunto | V1 con cota | V2 con cota | Episodio en blanco desde cota a final stock, mediana V2 |
|---|---:|---:|---:|
| T13, 32 emisiones | 32 | 31 | 124,47 ms |
| T14, 40 emisiones | 11 | 11 | 102,54 ms |

En V2, T13 se abstiene una vez por soporte inicial desalineado. En T14 se abstiene 12 veces por retorno de señal y 17 sin tramo suficiente. T14 no tiene etiquetas exhaustivas de altura ni de final acústico. Los recuentos miden alcance del detector de intervalos de silencio, no precisión de fin de nota o notas recuperadas.

Controles deterministas: positivo sin retorno 1/1; casi cero no exacto, silencio inicial desalineado, retorno temprano, todo ceros, solape y procedencia desconocida 0/6 tras el cambio. V1 pasó 5/6 negativos y dejó pasar el silencio inicial tardío; el resultado se conserva. Un corte con retorno fuera de la ventana puede seguir siendo una cota válida del fragmento continuo ya terminado, nunca un motivo para reescribir el comando.

## Reproducción y decisión

Plan V1 `ead765ea0f459287b8fd36c926f2d8b10c740f9eb80f1a02592c40f510a900a4`, resultado `03afd5c0b3715cb6d9f905c84d5b72703ab0899fcc6235bcd93b6444596d96dc`. Enmienda V2 `098eb010b95512314237916c857ffc243d985a64922681d1150b13ac284a0ba2`, implementación experimental `8e3620a2afa98bc0669dbf943d30e4fba14b820a21f500f46ff0b8cb3195da71`, resultado `2bc6f3b6ba772b3050875acd0111d72e77f6421abdc514c9d271e8ca0a1890af`. Parámetros, fuente CC BY indicada sin versión, dependencias NumPy/SciPy y huellas PCM en [manifiesto](FROST-TRIPLEOSC-BANK-125.json). Una nueva reserva deberá incluir puertas prolongadas, efectos de corte o silencios de articulación y distintos productores. **No reemplazar salidas stock ni promover integración.** `confidence:null/BLOCKED_FOR_SELECTION`.
