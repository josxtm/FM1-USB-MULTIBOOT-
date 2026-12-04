# DETTATO-END-LOOKAHEAD-98

04/12/2026 · External Intelligence Fase 12 · validación científica

**FAIL como corrector selectivo de finales. PASS como control causal de abstención y como vector de ambigüedad.** Una ventana posterior descarta bajadas cortas que engañaban al test local, pero no distingue una bajada larga de un final. No cambia ninguna nota de producción. `confidence:null` y `BLOCKED_FOR_SELECTION` se conservan.

## Hipótesis y protocolo

No se retocó [el test local del corte 96](DETTATO-REPAIR-CAUSAL-96.md) que exige una caída acústica de al menos 18 dB antes de proponer conservar un final RAW. Después de ese test, buscar únicamente si el soporte armónico de la **misma altura** reaparece. La reaparición veta una corrección, no confirma que la nota original siguiera activa ni que hubiera un reataque. Un horizonte incompleto también obliga a abstenerse.

- A 16 kHz mono, partir de la frecuencia MIDI y buscar −20, 0, +20 cents maximizando el RMS armónico en [−65,−15] ms respecto al final RAW. Mínimos cuadrados ponderados con Hann, cinco armónicos y eliminación de media. Examinar cuadros de 50 ms, centros de +100 a +420 ms, salto de 20 ms. Vetar si hay tres centros consecutivos con RMS armónico ≥18 % del RMS armónico previo, o si falta audio para el análisis. El cuadro final usa muestras hasta +445 ms. No confundir este umbral del test nuevo con los 18 dB del test local.
- Desarrollo: 3 señales FM analíticas. Transferencia del control sin modificar umbrales: un lead musical renderizado de [Neon Skyline](NEON-SKYLINE-RENDER-REPRODUCTION.md), evento 14 de la pista lead, y las 16 notas ya admitidas de [Good-sounds v1.1, MTG-UPF](https://zenodo.org/records/4588740), flauta/clarinete/trompeta. El banco incluye grabaciones reales; aun así, son **transformaciones emparejadas y controladas de sonidos aislados**; no es una reserva ciega de techno ni implica cobertura de música comercial. Good-sounds se usa bajo la condición más conservadora CC BY-NC 4.0 de su descripción. No se redistribuyen grabaciones ni anotaciones. Se mantuvieron dos casos previamente no admitidos fuera del banco, y cuatro sonidos admitidos siguen fuera del alcance tonal del test local; cuentan como abstenciones, no se excluyen a posteriori.
- Cada clip comprende 1,9 s, desde 100 ms antes del ataque. Audio original verificable por WAV y manifiestos: SHA-256 lead `cd0ef934ae2634795070c4a577135835e8215ab7901f92cac01fef9585daa996`, referencia `d6c5668cad996938ca1b16415028b7619fc0feb7d7ef39c615b5031e05dd023c`, manifiesto Good-sounds `1769660c8b34419c3a6ebcff0e572a6cfda47001a5a146bdcb218bf2d025232e`. Las anotaciones originales no se cambiaron. El final RAW 0,72 s y el extendido 0,92 s son **entradas artificiales** para probar el veto, no etiquetas que el motor tenga disponibles. Producir en una copia caída lineal de 8 ms; comparar silencio final, señal intacta, caída con retorno a 120/280/520/780 ms y nivel en el valle 0/2 %, tap, y una nueva voz a +7 semitonos que entra a 0,98 s. El criterio de TP es proponer el final de la fuente en el control inequívoco; una bajada temporal no debe presentarse como corte de la identidad. No se mide acierto de MIDI Note Off ni F1 de transcripción.
- NumPy 2.3.5, SciPy 1.17.0, remuestreo polifásico. Plan `63819965c1e04608b50d949ef2c3ffd012f966dfb95682862eb85b3df2d24d06`, ejecución `994c1c655b0e194094ba7971aa00c4fa228cd710ad093b32e29f61fc29a26293`, test local `f99299034de58102d351f59447460375bce3ef199fef285ef1a6893865a6f0a1`; segunda ejecución produjo el mismo resultado byte por byte, SHA-256 `c6e0a86b96a62dee50836fe35630e280fb64656bfd57b3fe55db888f698409dc`.

## Resultados

Orden TP/FP/FN/TN. Las tasas son del **ensayo de decisión**, no de las notas del motor; los controles derivados de una misma fuente no son observaciones independientes.

| Banco | Casos | Test local | Test local + veto posterior |
|---|---:|---:|---:|
| FM analítica | 36 | 6/24/0/6 | 6/12/0/18 |
| Lead electrónico | 12 | 2/8/0/2 | 2/4/0/6 |
| Flauta grabada | 60 | 6/24/4/26 | 6/12/4/38 |
| Clarinete grabado | 72 | 8/32/4/28 | 8/16/4/44 |
| Trompeta grabada | 60 | 10/40/0/10 | 10/20/0/30 |
| **Transferencia, conjunta** | **204** | **26/104/8/66** | **26/52/8/118** |

En la transferencia, se conservaron las mismas **26 decisiones positivas**, pero quedaron **52 falsos acortamientos**: todos de retornos a 520/780 ms, fuera de la mirada posterior. Los 52 falsos acortamientos que sí se evitaron se reparten entre 120/280 ms. Precisión de decisión: 20,00 % → 33,33 %. Sensibilidad: 76,47 % en ambos. F1 de decisión: 31,71 % → 46,43 %. Cobertura: 130/204 → 78/204. No se cumple el requisito de cero falsos acortamientos. Prolongar el horizonte sin una hipótesis nueva no identifica el comando original y no se autoriza.

**Segundo control causal:** conservar un final seco y añadir un fragmento repetido de 100 ms, tomado justo antes del final, a ganancia 0,45, con fades de 8 ms. Es una nueva emisión de audio, no una continuación de la excitación. Para cada retardo hubo 13 propuestas locales sobre 17 casos. El veto bloqueó las 13 con retornos a 120/280 ms y ninguna con 520/780 ms. Este detector tampoco separa eco de recuperación de nivel. No se suma esta prueba a los 204 casos principales.

**Límite de observabilidad:** 80 pares compararon final contra caída a cero con retorno. Son idénticos muestra por muestra desde el inicio hasta la primera muestra de retorno del control, inclusive (el fade comienza en cero). Con un oscilador de fase libre también se verificó igualdad **en los 30.400 frames completos** para cuatro alturas (`33,53,69,76`) entre un gate con automatización a cero y dos gates con la misma envolvente de salida. Se canonizó el cero con signo antes de comparar PCM f32le. Son dos historias distintas de comando. Esta igualdad se limita al oscilador y las envolventes especificadas: no se afirma para toda síntesis ni que cualquier silencio sea ambiguo.

### Reproducción del vector de igualdad completa

```text
fs=16000; n=30400; t=índice entero
p∈{33,53,69,76}; f=440*2^((p−69)/12); q=2*pi*f*t/fs
osc=sin(q)+.3*sin(2q+.4)
env(l,r)=min(clip((t−l)/128,0,1), clip((r−t)/128,0,1))
e1=env(1600,11520); e2=env(19840,28000)
a=(.1*osc)*I(1600<=t<28000)*(e1+e2)
b=(.1*osc)*e1+(.1*osc)*e2
serializar f32le, convertir ±0 a +0 y comparar bytes
```

[Manifiesto y SHA-256 de los cuatro vectores](DETTATO-END-LOOKAHEAD-98.json). La comparación byte por byte se hizo en el entorno fijado; otra biblioteca trigonométrica puede variar en el último bit sin romper la equivalencia entre ambos historiales en el mismo entorno.

## Prueba de cobertura con Dettato de serie

Se ejecutaron cuatro clips de 1,9 s con [Dettato 2.0.1](https://github.com/kobimusic/dettato/tree/v2.0.1) y PyTorch 2.7.1 CPU: corte definitivo y bajada a cero con retorno de 520 ms, para el lead de Neon y una flauta (primer caso admitido, slot 0). Audio antes de la conversión f32 verificado contra los controles congelados. Se copiaron las entradas y ediciones originales; `apply` reprodujo exactamente REPAIR en los cuatro casos, incluidos scores y flags de inserción. Conteos RAW→REPAIR: lead 2→2 y 3→3; flauta 1→1 y 2→2. De los seis tokens de origen que REPAIR conservó, **ninguno** cumplió la geometría del test local (extensión observada entre −32 y +5 ms, frente a los +75 ms mínimos). Dos salidas adicionales eran inserciones. Por tanto no hubo ninguna oportunidad de restauración validada en estas cuatro inferencias: no se afirma una mejora musical real. Las inferencias duraron 23–24 s por clip, pico del proceso 1.412 MiB. Plan `7e3cca2425f1c5483701edd6b6ef322fd0ada2e6c070f96ab3e5ed041cc1ab92`; salida de diagnóstico `0c4eee0e0616a56bc49ae2d75b18ed6f260c548b19742aa727a5d161c9fcf50c`.

## Transferencia

No promover como restauración de RAW, estimación de final audible o detección de reataque. Registrar por separado la evidencia de caída, la de reaparición y los casos de señal o fuente ambigua. El test no asigna probabilidades ni sustituye el score del modelo. Las pruebas con audio seco/procesado necesitan una referencia de fuente separada y estimaciones naturales del reparador antes de decidir un parche. No se tocó el maestro privado ni la PR #119.
