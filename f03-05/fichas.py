# SPDX-License-Identifier: GPL-3.0-only
import json
from pathlib import Path
descriptions=[
'TRIO comparte una memoria de 11025 muestras. MODE 0 chorus 12+6 ms, 1 flanger 0,5+5 ms con retorno fijo del 55 %, 2 delay mono a media frecuencia. En 2 RATE controla TIME 30–500 ms y DEPTH el retorno 0–85 %. Reinicializar la línea al cambiar de modo.',
'CHORUS usa dos líneas de 2048 cuadros con barrido triangular en cuadratura de 12 a 18 ms, 0,1–3 Hz. Requiere modules/lib/fx_sweep.h y conservar la fase estéreo.',
'FLANGER usa líneas de 512 cuadros, barrido triangular en cuadratura de 0,5 a 5,5 ms y 0,05–2 Hz. Requiere modules/lib/fx_sweep.h y preservar la realimentación.',
'DELAY filtra la suma mono y diezma a 22050 Hz. Línea de 11025 muestras con retorno, eco común en ambos canales. Aplicar cambios de tiempo entre bloques.',
'PHASER encadena cuatro filtros pasatodo por lado con retorno y barrido triangular en cuadratura de 0,05–5 Hz. Frecuencia de corte aproximada de 0,5 a 6 kHz. Preservar el margen int32 antes de MASTER.',
'TREMOLO modula ambos canales con un triángulo común de 0,1–10 Hz en punto fijo. DEPTH cero mantiene la señal. Preservar el acumulador de fase.',
'DRIVE eleva la señal 1–20 veces, aplica una curva cúbica 1,5x − 0,5x³, filtro de un polo 0,9–20 kHz por lado y nivel. Conservar saturación y escala de coeficientes.',
'CRUSH redondea al escalón más cercano y retiene el valor durante RATE cuadros por canal. Frecuencia efectiva 44100/RATE Hz. El aliasing es deliberado. Bloqueado para adaptación por UB en C.',
'FREEVERB usa suma mono a 22050 Hz, siete peines amortiguados en paralelo y cuatro pasatodo en serie por canal, separación de 12 muestras e interpolación. ROOM 101 cierra la entrada y congela la cola. Verificar presupuesto de memoria y cadencia.'
]
s=['# Nueve fichas técnicas para Android y SEQTIK STUDIO',
'Condiciones de las nueve fichas. Código C entero a 44100 Hz, estéreo int32, interfaz firmware/dock/hb_module.h ABI 2. El host x86-64 ejecutó el DSP sin MMIO JieLi. El binario DOCK depende de la plataforma PI32v2. La adaptación del fuente a ARM64 es técnicamente plausible salvo la reserva en CRUSH. Exige recompilar, separar estado por instancia, conservar frecuencia, redondeo y límites, medir tiempos en destino y revisar licencia antes de distribuir. Sin implementación Android.',
'RAM estática en bytes = data + BSS de la cabecera oficial. No incluye pila, cargador ni buffers del anfitrión. Parámetros en orden del módulo con rango, unidad, valor de fábrica y paso. GPL-3.0-only exige conservar avisos y licencia y entregar fuente correspondiente al distribuir derivados bajo condiciones compatibles.']
for i,tag in enumerate('fxtrio0 fxchorus fxflanger fxdelay fxphaser fxtremolo fxdrive fxcrush freeverb'.split()):
    h=json.load(open(f'evidence/emu/{tag}/result.json'))['header']
    n=json.load(open(f'evidence/native/{tag}.json'))
    author='Jeremy-MW, adaptación de Freeverb de Jezar de dominio público' if i==8 else 'Joakim Eriksson'
    s.extend(['## '+h['name'],descriptions[i],f"{n['source']} · {author} · GPL-3.0-only · código {h['code_size']} B · RAM {h['data_size']+h['bss_size']} B ({h['data_size']} + {h['bss_size']}).",'\n'.join(f'- {a} {c}–{d} {b}, inicial {e}, paso {f}' for a,b,c,d,e,f in n['params'])])
Path('FICHAS.md').write_text('\n\n'.join(s)+'\n')
