# FM1 MUSIC ANALIZER — estabilización del paquete Windows

Fecha UTC 2026-12-06. Auditoría 051. Rama `feat/fm1-music-analizer-codexjav`. Referencia probada del primer ZIP `cb12cc3085f16a17fae6da536ee87ee3808a9297`. La rama ya incorporaba `3acf67b`, revisión documental, antes de esta fase.

La primera entrega se conserva en su ejecución original. La reconstrucción local desde `cb12cc3` reprodujo el SHA-256 `245d7576bbc6631653e8eabe1707c7990e4edceff3c016bf2db0d5b6d44a0289` y verificó las 24 entradas declaradas. [CI 47697955510 y artefacto 16007649410](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47697955510/artifacts/16007649410)

## Hito 1 · Primer uso

`INSTALAR.bat` configura el perfil indicado mediante un payload verificado. Si falta, pregunta antes de usar red o acepta `--download`. Con payload local, la instalación usa pip sin índice y comprueba los hashes. El asistente crea TLS local y token, informa sus ubicaciones privadas y puede iniciar el servicio mediante `--start`. CPU y CUDA usan raíces, datos, credenciales y entornos distintos. La confianza TLS sigue siendo una operación del usuario. [Manual del paquete](windows/LEEME.md)

## Hito 2 · Canción completa

Trilithon, mezcla FLAC publicada por Saga Musix bajo CC BY-NC-SA 3.0. Ambos runners verificaron el FLAC `47dfe26bcdbc1d1067be10d07cbe8d7938a8cb7ad1d2850e1800a68f8f27b0c9` y el PCM `7e8aea6802fbf67a671aad857dfbaceb978559ac367aca3a27cc755537c55342`. Se escribió un WAV PCM24 estéreo de 44.100 Hz, 10.715.328 tramas, con el mismo procedimiento en los dos sistemas. [Fuente de audio y licencia](https://sagamusix.de/en/music/#t-trilithon)

Entradas, pesos y archivos de notas permanecen en el runner. La comparación usa identidad WAV y de modelo y SHA-256 de los miembros de exportación. Se excluye `report.json` de la igualdad byte a byte porque registra el tiempo. Windows ejecuta el trabajador dentro del Job de 6 GiB. La suma RSS del árbol se muestrea con un intervalo objetivo de 0,5 s en ambas plataformas. El pico de memoria comprometida del Job es una métrica adicional de Windows y el descenso libre del volumen incluye actividad ajena al proceso. El alcance es técnico, con dos pasadas por plataforma en runners distintos. Se mantuvieron el motor stock y los umbrales existentes.

### Resultado del CI de calificación

| Métrica | Windows Server 2022 | Linux Ubuntu 24.04 |
|---|---:|---:|
| Tiempo del trabajador | 948,281 s | 745,524 s |
| Tiempo de inferencia | 933,885 s | 736,133 s |
| Pico RSS muestreado del árbol | 3.948.519.424 B | 4.120.715.264 B |
| Pico de memoria comprometida del Job | 4.184.989.696 B | — |
| Descenso libre de volumen muestreado durante el trabajo | 880.640 B | 40.960 B |
| WAV de entrada | 64.292.012 B | 64.292.012 B |
| ZIP de resultados | 867.448 B | 867.488 B |
| Resumen del trabajador | 492 B | 494 B |
| Eventos admitidos / cuarentenas | 8.536 / 0 | 8.536 / 0 |
| MIDI exportados / abstenciones | 6.917 / 1.619 | 6.918 / 1.618 |

WAV SHA-256 `b288e15346d39d16ba189a031c49166012b5ca1f6cfdec3b724876a3c0cacafc`. Ambos usaron CPython 3.12.10, PyTorch 2.6.0 CPU y el manifiesto Dettato fijado. Los cuatro análisis finalizaron con código cero, validación de exportaciones y limpieza de temporales. Las dos pasadas reprodujeron los seis SHA de exportación dentro de cada sistema. Entre sistemas solo coincidió el fichero de cuarentenas. JSON, CSV, MIDI, consenso y procedencia MIDI difirieron. Windows registró una abstención MIDI adicional. La causa exacta de estas diferencias por evento queda pendiente. Los tiempos se informan por runner y los resultados carecen de anotación exhaustiva para medir precisión. [Primera pareja y comparación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47698993432) · [Métricas Windows](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47699583412/artifacts/16008519813) · [Métricas Linux](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47699583412/artifacts/16009141485)

## Hito 3 · Robustez y puesta en servicio

En Windows Server 2022 x64 se rechazaron una rueda alterada, espacio insuficiente simulado en la consulta del sistema y la instalación duplicada. La prueba terminó de forma abrupta el proceso instalador después de comenzar la creación de su entorno. `--recover` creó un intento nuevo, conservó el anterior y validó sus dependencias y pesos. El paquete extraído sirvió la interfaz por HTTPS, exigió token y produjo JSON, CSV, MIDI e informe con Dettato CPU sobre WAV sintético. Se confirmó la parada y la persistencia tras reiniciar. En Linux pasaron 147 pruebas y se omitieron tres exclusivas de Windows y una ONNX optativa. [CI de validación 47699583412](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47699583412)

El SHA del wheel Windows x64 CPython 3.12 `2.6.0+cu126` coincide entre el índice oficial y el lock `b10c39c83e5d1afd639b5c9f5683b351e97e41390a93f59c59187004a9949924`. La receta Windows PyTorch v2.6.0 enumera SM 6.1 y NVIDIA asigna esa capacidad a la GTX 1060. La compatibilidad comprobada es documental. Quedan pendientes el arranque en el MSI físico, el perfil CUDA en hardware, la instalación offline con WAN desconectada y el acceso HTTPS LAN desde Android. [Índice PyTorch](https://download.pytorch.org/whl/cu126/torch/) · [Receta Windows v2.6.0](https://github.com/pytorch/pytorch/blob/v2.6.0/.ci/pytorch/windows/cuda126.bat) · [NVIDIA, capacidad de GPU](https://developer.nvidia.com/cuda/gpus/legacy)

La revisión cancelada `15f3e75` se sustituyó tras comprobar que CPython crea ACL de directorio privado con el SID `OWNER RIGHTS`. La comprobación de la revisión siguiente acepta ese SID solo en las dos carpetas de arranque, con propietario validado. Los datos del servidor conservan sus ACL. [CI sustituido](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47699497781)

## Publicación y punto de reanudación

El CI `47699583412` aprobó las pruebas sobre `3770503e4f91c903473da001f6505e6d29398234`. La publicación se detuvo porque Ubuntu 26.04 carecía de Python 3.12.10 en la acción. La reconstrucción local también mostró que ZIP registra la plataforma de creación. El CI `47701613326` acreditó automáticamente los cinco jobs previos, verificó que el cambio afectaba únicamente al workflow y reconstruyó en Windows Server 2022 el ZIP exacto probado. Validó el SHA y las 24 entradas antes de subir el artefacto. [Calificación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47699583412) · [Publicación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47701613326)

**ZIP experimental 051** `FM1-Windows-Experimental-051-a130e12.zip`, SHA-256 `b30eb056e8f1fcf9070211a1850506152f3019a8106ee01aaf34376c8c348349`. La reconstrucción local con metadatos de ZIP Windows obtuvo el mismo digest y pasó el manifiesto de 24 entradas. El envoltorio de GitHub Actions contiene el ZIP y su fichero de hash externo. [Artefacto 16008993411](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47701613326/artifacts/16008993411)

Tras auditoría, seguir el manual para probar la instalación CPU offline en el MSI, la confianza HTTPS desde Android y la ruta CUDA física con un WAV corto. Si se investiga la diferencia MIDI, emparejar eventos con la misma entrada sin ajustar umbrales durante el diagnóstico. [Manual de despliegue](windows/LEEME.md)
