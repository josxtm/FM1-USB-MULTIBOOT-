# Nueve fichas técnicas para Android y SEQTIK STUDIO

Condiciones de las nueve fichas. Código C entero a 44100 Hz, estéreo int32, interfaz firmware/dock/hb_module.h ABI 2. El host x86-64 ejecutó el DSP sin MMIO JieLi. El binario DOCK depende de la plataforma PI32v2. La adaptación del fuente a ARM64 es técnicamente plausible salvo la reserva en CRUSH. Exige recompilar, separar estado por instancia, conservar frecuencia, redondeo y límites, medir tiempos en destino y revisar licencia antes de distribuir. Sin implementación Android.

RAM estática en bytes = data + BSS de la cabecera oficial. No incluye pila, cargador ni buffers del anfitrión. Parámetros en orden del módulo con rango, unidad, valor de fábrica y paso. GPL-3.0-only exige conservar avisos y licencia y entregar fuente correspondiente al distribuir derivados bajo condiciones compatibles.

## TRIO

TRIO comparte una memoria de 11025 muestras. MODE 0 chorus 12+6 ms, 1 flanger 0,5+5 ms con retorno fijo del 55 %, 2 delay mono a media frecuencia. En 2 RATE controla TIME 30–500 ms y DEPTH el retorno 0–85 %. Reinicializar la línea al cambiar de modo.

modules/fxtrio/trio.c · Joakim Eriksson · GPL-3.0-only · código 1596 B · RAM 22188 B (4 + 22184).

- MODE 0–2 , inicial 0, paso 1
- RATE 0–100 %, inicial 30, paso 1
- DEPTH 0–100 %, inicial 50, paso 1
- MIX 0–100 %, inicial 50, paso 1

## CHORUS

CHORUS usa dos líneas de 2048 cuadros con barrido triangular en cuadratura de 12 a 18 ms, 0,1–3 Hz. Requiere modules/lib/fx_sweep.h y conservar la fase estéreo.

modules/fxchorus/chorus.c · Joakim Eriksson · GPL-3.0-only · código 744 B · RAM 8264 B (0 + 8264).

- RATE 0–100 %, inicial 30, paso 1
- DEPTH 0–100 %, inicial 50, paso 1
- MIX 0–100 %, inicial 50, paso 1

## FLANGER

FLANGER usa líneas de 512 cuadros, barrido triangular en cuadratura de 0,5 a 5,5 ms y 0,05–2 Hz. Requiere modules/lib/fx_sweep.h y preservar la realimentación.

modules/fxflanger/flanger.c · Joakim Eriksson · GPL-3.0-only · código 768 B · RAM 2124 B (0 + 2124).

- RATE 0–100 %, inicial 20, paso 1
- DEPTH 0–100 %, inicial 60, paso 1
- FEEDBACK 0–90 %, inicial 55, paso 1
- MIX 0–100 %, inicial 50, paso 1

## DELAY

DELAY filtra la suma mono y diezma a 22050 Hz. Línea de 11025 muestras con retorno, eco común en ambos canales. Aplicar cambios de tiempo entre bloques.

modules/fxdelay/delay.c · Joakim Eriksson · GPL-3.0-only · código 572 B · RAM 22132 B (0 + 22132).

- TIME 30–500 ms, inicial 185, paso 5
- FEEDBACK 0–85 %, inicial 35, paso 1
- MIX 0–100 %, inicial 30, paso 1

## PHASER

PHASER encadena cuatro filtros pasatodo por lado con retorno y barrido triangular en cuadratura de 0,05–5 Hz. Frecuencia de corte aproximada de 0,5 a 6 kHz. Preservar el margen int32 antes de MASTER.

modules/fxphaser/phaser.c · Joakim Eriksson · GPL-3.0-only · código 660 B · RAM 80 B (0 + 80).

- RATE 0–100 %, inicial 25, paso 1
- DEPTH 0–100 %, inicial 70, paso 1
- FEEDBACK 0–100 %, inicial 40, paso 1
- MIX 0–100 %, inicial 50, paso 1

## TREMOLO

TREMOLO modula ambos canales con un triángulo común de 0,1–10 Hz en punto fijo. DEPTH cero mantiene la señal. Preservar el acumulador de fase.

modules/fxtremolo/tremolo.c · Joakim Eriksson · GPL-3.0-only · código 212 B · RAM 12 B (0 + 12).

- RATE 1–100 /10 Hz, inicial 40, paso 1
- DEPTH 0–100 %, inicial 60, paso 1

## DRIVE

DRIVE eleva la señal 1–20 veces, aplica una curva cúbica 1,5x − 0,5x³, filtro de un polo 0,9–20 kHz por lado y nivel. Conservar saturación y escala de coeficientes.

modules/fxdrive/drive.c · Joakim Eriksson · GPL-3.0-only · código 444 B · RAM 40 B (0 + 40).

- DRIVE 0–100 %, inicial 40, paso 1
- TONE 0–100 %, inicial 60, paso 1
- LEVEL 0–100 %, inicial 50, paso 1
- MIX 0–100 %, inicial 100, paso 1

## CRUSH

CRUSH redondea al escalón más cercano y retiene el valor durante RATE cuadros por canal. Frecuencia efectiva 44100/RATE Hz. El aliasing es deliberado. Bloqueado para adaptación por UB en C.

modules/fxcrush/crush.c · Joakim Eriksson · GPL-3.0-only · código 352 B · RAM 36 B (0 + 36).

- BITS 2–16 bit, inicial 8, paso 1
- RATE 1–40 frames, inicial 4, paso 1
- MIX 0–100 %, inicial 100, paso 1

## FREEVERB

FREEVERB usa suma mono a 22050 Hz, siete peines amortiguados en paralelo y cuatro pasatodo en serie por canal, separación de 12 muestras e interpolación. ROOM 101 cierra la entrada y congela la cola. Verificar presupuesto de memoria y cadencia.

modules/freeverb/freeverb.c · Jeremy-MW, adaptación de Freeverb de Jezar de dominio público · GPL-3.0-only · código 1516 B · RAM 22768 B (0 + 22768).

- ROOM 0–101 %, inicial 50, paso 1
- DAMP 0–100 %, inicial 50, paso 1
- WIDTH 0–100 %, inicial 100, paso 1
- MIX 0–100 %, inicial 30, paso 1
