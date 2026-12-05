# DETTATO-TOKEN-DURATION-LEVERAGE-138

**PASS para inspeccionar el efecto de la duración RAW sobre REPAIR. FAIL como criterio de restauración.** En Neon Skyline, conservar RAW al detectar una cabeza sensible recupera cuatro identidades pero pierde **dos notas completas que REPAIR había corregido**. No integrar la regla. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

Una prolongación dudosa de REPAIR podría ser inestable ante perturbaciones del token de duración RAW por sí solo. Es una intervención diagnóstica, no cambiar WAV ni volver a pasar audio defectuoso. El [código Dettato](https://github.com/kobimusic/dettato) se ejecutó en CPU con sus artefactos fijados en la auditoría previa de Dettato 2.0.1. No publicar los pesos ni evidencia privada. Fuente congelada para `evidence/model.py` `f62b354678177de9f81f3941dd6960cd4c004fb072d1626dd74bd124f2e4ca0e`, `repair.py` `f408c925945447c4dbab0decc63e93767a0d3c8c72f849ab9cad94f582c32ea8`; Python, PyTorch 2.7.1 CPU, dos hilos.

1. Observar cada lote real de 8 s, matrices de evidencia congeladas, y mantener enlace de candidato a token RAW y salida GROUPED. Asegurar paridad exacta al repetir cada lote sin cambios; usar la traza stock para establecer la geometría. Elegir sin referencias únicamente titulares aceptados, con duración RAW convertida a tiempo original 75 ms–2 s, soporte WAV, ataque editado a ±35 ms del token y prolongación de fin ≥75 ms.
2. En dos copias por titular, alterar únicamente la duración de **ese** token por `exp(-0.2)` y `exp(+0.2)`. No cambiar audio, evidencia de 769 componentes, ataque, pitch, velocity, cohorte, pesos, ni duraciones de hermanos. La red vuelve a calcular contexto normalmente; ese es un canal de dependencia. Coincidencia de hashes y recuentos se controla fuera del motor.
3. Separar `d_OUT = d_RAW × exp(0.05*b − 4)` del cambio aprendido. Una diferencia de al menos tres bins en cualquiera de las copias, una puntuación interna <0,40 o un inicio candidato fuera de ventana marca el token como inestable. No interpretar la puntuación como probabilidad.
4. Solo para medir el límite de esta regla, proponer restituir el final del token RAW, conservar ataque y pitch stock, abstenerse en soporte inválido o si la zona de extensión cruza otra detección de igual pitch en >12 ms. No activar ni pasar referencias al selector. Registrar efectos colaterales de las copias sin adoptarlos. En el emparejamiento posterior, altura exacta, inicio ±50 ms y final dentro de máx(50 ms, 20% de duración). Las etiquetas temporales son **comando**, no final audible.

## Resultados

| Desarrollo / contraste | Elegibles / inestables | Ediciones experimentales | TP/FP/FN nota completa | F1 | Identidades |
|---|---:|---:|---|---|---|
| Neon, referencia tonal de comando | 9 / 9 | 6 | 104/11/19 → 106/9/17 | 87,39% → 89,08% | +4/−2 |
| AxeFromThe80s, eje afinado proxy congelado | 3 / 3 | 3 | 45/5/3 → 46/4/2 | 91,84% → 93,88% | +2/−1 |
| Settel, control con eco | 0 / 0 | 0 | 32/0/0 → 32/0/0 | 100,00% → 100,00% | +0/−0 |

- Neon y Settel verifican paridad exacta de eventos stock RAW/GROUPED con las trazas archivadas exactas. En AxeFromThe80s se verifica el mismo WAV congelado bajo el observador de fuente fijada; el eje afinado proxy es distinto del nominal y del despacho, no es recalibración. Las métricas de los tres ejes constan en el manifiesto.
- Inicio stock no se modifica; en Neon 115/0/8 en el conjunto tonal y en AxeFromThe80s 48/2/0 en el eje proxy. En Neon tres conflictos de igual pitch se abstienen, quedan seis ediciones. El selector retiene dos de cuatro identidades ganadas por REPAIR con el eje anterior (RAW físicamente válido), pierde las otras dos. En AxeFromThe80s, la reversión de otro final verdadero confirma que no es un solo banco el que contradice la hipótesis.
- Control Settel: 0 tokens elegibles y 0 propuestas. No es independencia para aprobar. Una intervención en RAM no sustituye al reparador ni puntúa un universo de pistas comerciales; no comparar porcentajes entre ejes no equivalentes.
- 5 cambios de tiempos de hermanos >15 ms y 3 copias con algún cambio de keep en Neon. Se descartan todas esas salidas colaterales. Lotes contrafactuales añadieron 0.261 s en Neon y 0.088 en AxeFromThe80s, después de inferencias de 137.51 y 105.44 s. RSS del proceso en esos casos 1729–1746 MiB. No son costes para otra plataforma.
- En AxeFromThe80s los tres candidatos compensaron el cambio de duración RAW por completo dentro del error numérico (desviación log absoluta máxima 3.17e-07). Eso no determina cuál final es acústicamente correcto.

En Neon, el cambio de la cabeza no significa que la duración final sea frágil: en 8 de 9 casos, ambos cambios de bin compensan el cambio de duración de entrada y dejan la variación absoluta en duración de salida ≤0,101 log (mediana de perturbaciones 0,050 log). El noveno llega a 0,750 log. También se observan repercusiones sobre vecinos sin editar sus tokens. **No usar estabilidad interna como testigo acústico**, ni rechazar una reparación por el movimiento de su cabeza sin descontar la multiplicación. Esta sensibilidad es útil como QA y es insuficiente para distinguir finales correctos de incorrectos. Conserva una reparación legítima aunque RAW sea anterior; se requiere evidencia externa y una reserva independiente.

## Integridad y transferencia

[Manifiesto agregado](DETTATO-TOKEN-DURATION-EVIDENCE-138.json) con las métricas por eje, versiones y hashes. No publicar tensores de evidencia, trazas por nota ni PCM. No modificar la PR #119, el modelo, la rama de Codex ni el maestro. Conservar los ensayos negativos para evitar repetir el mismo umbral.
