# INTERPHASE-RACK-ADMISSION-282 · Techno con comandos embebidos y ruta de audio verificable

**Fase 16D · 5 de diciembre de 2026. PASS estático; admisión acústica pendiente.** Fuente de un productor nuevo para preparación del banco, no una reserva multifuente ni un resultado musical. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Fuente, archivo y alcance

[Interphase, arreglo de Multivibrator](https://patchstorage.com/interphase-free-module-rack-patch/) para Rack 2. El ZIP de autor tiene SHA-256 `088bae1dad595caaa7e27fec5ab0b75faf3ad5beb671aea1d52d097f4a0b1bf0`; siete entradas, CRC correcto, y seis hashes del manifiesto del autor comprobados. El archivo `Interphase-B.vcv` es un tar Zstandard que contiene únicamente `patch.json` como fichero regular. Sin binarios de plugins, grabaciones ni muestras incluidas. El patch, frases y documentación tienen licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); no incluye master ni vídeo. Esta adaptación del autor cambia parte de la síntesis: un render fresco no se puede tratar como referencia de la grabación comercial.

## Inventario y ámbito de verdad

- 43 módulos y 92 cables. Versiones y recuentos en JSON coinciden con el manifiesto del autor.
- Una frase activa de 32 compases y 128 pulsos; 12.288 ticks almacenados (96 por pulso en el archivo, no medidos en ejecución). Cinco pistas con **709 comandos de nota**: 128 kick, 192 bass, 156 hats, 160 hook y 73 snare. Son conteos de comandos serializados, **no** ataques ejecutados ni notas audibles; las duraciones serializadas no son duración acústica. No se publican las secuencias.
- La voz MonoSlide se alcanza desde la pista hook: altura mediante SHASR, gate desde Player-Timeline y salida de voz bifurcada hacia filtro y mezcla seca/efectos. Según [el código 2.1.7](https://github.com/Eurikon/Twin-Slide/blob/v2.1.7/src/MonoSlide.cpp), **la entrada SLIDE no tiene cable** en esta realización. No diseñar la evaluación suponiendo portamento activado. El original sí puede aportar controles de reataque y eco; un cableado de slide añadido sería un derivado separado del mismo grupo, nunca una segunda reserva.

## Ensayo en Linux x86-64 y siguiente puerta

[Rack Free 2.6.6 oficial](https://vcvrack.com/downloads/) iniciado en perfil aislado sin interfaz; se cargaron Core 2.6.6, Fundamental 2.6.4 y [TwinSlide 2.1.7 oficial](https://github.com/Eurikon/Twin-Slide/releases/tag/v2.1.7). El log confirma la descompresión del patch, **no** el grafo completo: ocho paquetes (15 módulos, entre ellos Entrian-Free Player-Timeline e Impromptu Clocked) no quedaron cargados. El host intentó consultar su versión; no es prueba de aislamiento sin red. Sin captura PCM ni inferencia stock: no hay notas acústicas admitidas. La ficha de autor referencia pruebas macOS ARM, no resultados reproducidos de Linux.

Continuación: fijar los paquetes restantes de sus fuentes oficiales, comprobar el grafo íntegro con reloj y secuenciador, y hacer dos arranques desde el mismo estado. Capturar altura CV, gate, audio seco y mezcla en un único reloj de muestras; registrar retorno de eco si observable. Comparar PCM con y sin instrumentación y congelar referencias antes de abrir Basic Pitch o Dettato. Desconocidos, release y eco no se etiquetan como Note Off. Ningún corrector, uso de Raspberry física o entrada de hardware del usuario. Mantener todos los renders y variantes en un solo grupo productor/composición/cadena.

[Evidencia agregada 282](INTERPHASE-RACK-ADMISSION-EVIDENCE-282.json), SHA-256 `3399087bddce91333e4782b9e1ebc2dcddf99d554479604df5994765c8ed3c23`. No se redistribuyen audio, patch, MIDI ni plugins. Alcance estrictamente de admisión, no precisión ni una certificación musical.
