# DETTATO-NEURAL-BRANCHES-260 | De HCQT a los mapas de ataque

05/12/2026 · Fase 16 · RECOVER-MISSING-RAW. **PASS de observación y diagnóstico causal acotado**, no de corrección. La transcripción de producción no se modifica. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Arquitectura comprobada en Dettato 2.0.1

1. **Entrada.** Media estéreo, remuestreo SoXR HQ a 16 kHz y retune stock cuando corresponde. HCQT es aquí una aproximación: STFT Hann centrada (2.048 muestras, 128 ms), potencia, filtros triangulares a 3 bins/semitono y log natural con ε=10⁻⁵. Ocho desplazamientos armónicos (0,5×, 1×, 2×, 3×, 4×, 5×, 6×, 7×) y un canal adicional de 512 muestras (32 ms) sin desplazamiento. Paso 10 ms; la representación no mantiene fase compleja. 
2. **Stem local.** BatchNorm de entrada y dos convoluciones 3×3 con BatchNorm/GELU; la siguiente reduce tiempo ×2 y frecuencia ×3. Sale una matriz de 368 canales, 20 ms y 96 semitonos; quedan 88 carriles antes de la bifurcación. La normalización de inferencia está en modo evaluación; no se reestima estadística por mezcla.
3. **Rama contextual.** Reducción a 40 ms con convolución temporal por canal; 15 bloques residuales con convolución temporal dilatada (1/2/4/8 cíclico) y mezcla de carriles en ±1, ±2, ±12, ±19, ±24, ±28 y ±31 semitonos. Después de los bloques 5, 10 y 15 hay atención axial de altura y tiempo (8 cabezas, sesgo relativo de altura y posiciones rotatorias temporales), seguida de GRU bidireccional por carril. El contexto incluye ambos sentidos dentro de cada ventana de 8 s.
4. **Fusión y cabezas.** Repetir fotogramas de la rama contextual para volver a 20 ms, sumar la rama local, BatchNorm, dos bloques de refinamiento y convolución 1×1. Seis mapas: ataque/trama/final en dos voces del mismo semitono, sigmoide; no son probabilidades calibradas. El recorrido stock promedia ventanas Hann de 8 s cada 2 s (cada 4 s para el resumen del agrupador). En cada carril, el decodificador sin pesos busca picos sobre umbral 0,25/0,30, suprime vecinos, fija final por pico de offset, caída en dos tramas o ataque posterior y aplica mínimo 20 ms; después empiezan REPAIR y GROUPED, fuera de este diagnóstico.

## Protocolo congelado

Ocho WAV del [derivado tonal reproducible de MilkyGoose](MILKYGOOSE-POLYPHONIC-PRE-RAW-249-255.md) (CC BY de versión no especificada), no la mezcla original del artista. Tres pistas recortadas verificadas por SHA, combinadas sin alterar los niveles históricos. Todas las afinaciones resultaron con factor 1,0. Se replicó la geometría del **segundo lote stock** de dos ventanas, con comienzos en audio acolchado 64.000/96.000 muestras. No se calcula la combinación Hann ni una salida RAW completa aquí. La primera ventana del lote cubre siete de las nueve referencias del bajo; no se mezclan esos denominadores con 249. Instrumentación pasiva a salidas de 37 módulos reales: forma, huella y RMS agregado; verificar mapas sigmoides de las seis cabezas bit a bit contra el mismo forward sin hooks en cada brazo, sin usar etiquetas. La cercanía a los comandos solo se consulta para medir mapas y picos ya producidos (±50 ms). El RMS o la distancia entre estados ocultos no cuantifican evidencia semántica perdida.

Intervención exclusivamente de laboratorio: en el punto `contexto + stem → BatchNorm`, tras cargar matrices del bajo B y del bajo más melodía B+M, probar las cuatro combinaciones de ambas ramas. Ningún tiempo de referencia entra en la sustitución; el donante es una matriz **completa** de la realización aislada, no disponible durante inferencia normal. Las dos combinaciones de identidad deben reproducir exactamente las seis cabezas antes de interpretar el cruce. Las mezclas de ramas pueden quedar fuera de la distribución de entrenamiento.

## Resultados

Las **seis cabezas se conservaron bit a bit en 8/8 brazos** con los hooks pasivos. Se observan tensores `[2,9,800,288]` en HCQT, `[2,368,400,96]` en stem, `[2,368,200,88]` en rama contextual y `[2,6,400,88]` en la proyección final. En el primer carril de ataque, para siete referencias: B **6/7**, B_RMS **6/7**, B+PAD **4/7**, B+melodía **0/7**, mezcla tonal completa **0/7**, y **0/7** para cada competidora sin bajo. El segundo carril no muestra picos sobre umbral en esos objetivos. Son picos por ventana, no notas aceptadas ni exhaustividad en la mezcla.

| Rama directa | Rama contextual | Picos de ataque 1 sobre umbral | Mediana de máximo ataque 1 | Mediana de máximo trama 1 cerca del ataque |
|---|---|---:|---:|---:|
| Bajo | Bajo | 6/7 | 0,8582 | 0,9976 |
| Bajo+melodía | Bajo+melodía | 0/7 | 0,0621 | 0,1606 |
| Bajo | Bajo+melodía | **0/7** | 0,0679 | 0,1907 |
| Bajo+melodía | Bajo | **6/7** | 0,8586 | 0,9971 |

Las dos reconstrucciones de identidad reprodujeron las seis cabezas bit a bit. **En este contraste, la pérdida sigue a la rama contextual de 40 ms**: cambiar solo la rama directa no la revierte; cambiar el contexto sí cambia los seis picos medidos. Eso sitúa la diferencia funcional en la vía contextual o en su interacción con la fusión/refinamiento; **no identifica la primera capa concreta ni demuestra que la atención, la GRU o una convolución individual causen el fallo**. Como se sustituye el estado contextual íntegro, también se alteran activaciones fuera de los objetivos. No es una recuperación musical operativa ni debe desplegarse.

## Transferencia y límites

Este corte permite escoger dónde investigar; no valida un algoritmo de recuperación ni atribuye un ataque a un instrumento concreto. No prueba cómo se comporta el motor con canciones completas de otros productores, ni certifica precisión global o rendimiento físico Pi 4. No incorporar combinaciones de estados donantes, ajustes de pesos, umbrales o normalización. Para revertir el laboratorio basta quitar los observadores y ejecutar el mismo motor stock. 

[Evidencia agregada, SHA-256 `ea1ff7045e978f923bf768fa10ecee77ee4efd579cf266d34aca23f549eb4b25`](DETTATO-NEURAL-BRANCHES-EVIDENCE-260.json), plan `554fb91a5294c8555fcb079421b0ceb45b666e3c58ec7157c27c6be1aac96942`, controlador `9f72b81e449191414c70bb6e25d74d1828419f4330bc5bcab6e839578ab8aa1e`. Cada brazo (dos pases del lote, con y sin instrumentación) tardó aproximadamente 30–33 s; pico de proceso ≈1.654 MiB, sin ampliar el perfil operativo. [Código original Dettato](https://github.com/kobimusic/dettato), Apache-2.0; modelo local y configuración fijados por SHA en manifiesto. Recursos CPU x86-64, Torch 2.7.1+cpu y NumPy 2.2.6. Codex, maestro y audio privado intactos.
