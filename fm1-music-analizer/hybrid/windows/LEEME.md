# FM1 MUSIC ANALIZER para Windows x64, experimental

Entrega de instalación posterior a auditoría 049 (`c6f7375`). Reutiliza el
backend, la cola y la interfaz web existentes. No es RC2 ni cambia sus archivos.
La selección automática permanece bloqueada. No se acredita la GTX 1060 ni el
acceso desde la tablet. Basic Pitch no se incluye en este perfil.

## 1. Preparar e instalar

- Windows x64, NTFS local, cuenta estándar dedicada, CPython **3.12.10 x64** con
  el lanzador `py` y runtime Microsoft Visual C++ x64 compatible con PyTorch.
  Instale esos prerrequisitos desde Python.org y Microsoft con firma comprobada,
  durante la preparación inicial. No se incluyen en el ZIP. No use este
  prototipo como servidor público ni como instalación soportada.
- Compare `Get-FileHash .\FM1-Windows-Experimental.zip -Algorithm SHA256` con
  el archivo externo adjunto y la evidencia del commit. Extraiga en una carpeta
  de su cuenta, no en un directorio modificable por terceros. El manifiesto
  interno verifica integridad, no autenticidad. Desde la carpeta extraída,
  antes de ejecutar código, puede comprobar manualmente los hashes contra
  `MANIFIESTO.sha256`. El comando `py -3.12 -B windows\paquete.py check .`
  comprueba además la lista exacta de archivos.
- En `cmd.exe`, desde el directorio `windows`:

```bat
py -3.12 -I instalar.py prepare --profile cpu
INSTALAR.bat --profile cpu
```

Solo `prepare` usa red: baja ruedas específicas de Windows desde PyPI/PyTorch
y pesos de las revisiones fijadas de Hugging Face. Verifica cada SHA-256. El
directorio `payload-cpu` se puede trasladar junto al paquete a otra máquina
sin red. `INSTALAR` vuelve a verificar todo, instala con `--no-index`,
`--require-hashes`, valida dependencias y copia los pesos a la ruta privada.
No sobreescribe una instalación previa. `--payload RUTA` permite usar otra
ubicación durante preparación e instalación.

CUDA es una instalación independiente y **no validada**. Use
`prepare --profile cu126` y `INSTALAR.bat --profile cu126 --root "RUTA NUEVA"`.
Configure `FM1_INSTALL_ROOT` con esa ruta antes de usar los tres BAT de
operación. El perfil usa PyTorch 2.6.0 con ruedas CUDA 12.6; no instala CUDA 13
ni el Toolkit. Precisa controlador NVIDIA compatible. GTX 1060: Pascal SM 6.1
y 6 GB en el equipo objetivo, no capacidad garantizada de analizar una pista
entera. El diagnóstico no sustituye una inferencia ni valida la paridad CPU/GPU.
Si CUDA falla, use la instalación CPU; no hay conmutación silenciosa.

`wheels-win312.json` registra origen, versión, hash y licencia declarada.
Dettato y las cuatro tarjetas de modelos indican Apache-2.0. Las ruedas
mantienen avisos propios y de librerías incluidas (también NVIDIA en CUDA).
El ZIP del proyecto no contiene ruedas, pesos ni runtime; no concede derechos
nuevos sobre el código del repositorio ni autoriza a redistribuir descargas.
Se fija la última versión 3.12 con instalador convencional publicado en
Python.org; es una decisión de reproducibilidad para esta prueba, no una
garantía de actualizaciones de seguridad.

## 2. Arrancar y proteger

1. Ejecute `INICIAR.bat`. Abra `https://localhost:8765/` **solo si el cliente
   confía en un certificado válido para ese nombre**. En la primera instalación
   se genera un certificado autofirmado de 90 días con SAN para localhost y
   127.0.0.1. No se altera el almacén de confianza, ni se abre el firewall.
   Se imprime la huella SHA-256. Compruebe esa huella por un canal de confianza
   antes de incorporar únicamente el certificado público en un cliente que
   admita confianza explícita. Si su navegador no lo admite, configure un
   certificado firmado por una CA que ya confíe el cliente; no omita el aviso.
2. El token aleatorio se guarda en
   `%LOCALAPPDATA%\FM1Analyzer-WinExperimental\private\token`.
   Use el campo de la interfaz existente. No comparta la clave TLS, el token,
   los archivos de trabajos ni los logs. La ACL de la ruta privada se limita
   a la cuenta actual, SYSTEM y Administradores locales. No ejecute como admin.
3. `DETENER.bat` para la sesión propia sin matar procesos por coincidencia de
   nombre. `INICIAR.bat` permite reanudar; la cola marca interrumpidos los
   trabajos en curso y conserva exportaciones terminadas. Consulte
   `private\runtime\service.log` si falla el arranque.
4. `DIAGNOSTICO.bat` muestra controlador, VRAM, runtime PyTorch y arquitecturas
   compiladas; también valida pesos. El sondeo CUDA no mide inferencia.

LAN es opt-in. Con FM1 detenido, edite `private\config.json`: use una IPv4
privada concreta del MSI, nunca `0.0.0.0`, y configure un certificado con SAN
para el DNS/IP real usado por la tablet, firmado por una CA confiable para
ese cliente. Coloque la clave bajo `private`; compruebe el acceso desde la
tablet antes de enviar audio. Si se autoriza abrir firewall, limite al perfil
Privado, puerto exacto y dirección de la tablet o subred dedicada. No exponga
el puerto en el router. Para renovar TLS o rotar el token, detenga, sustituya
los archivos privados manteniendo ACL y reinicie. Rotar token revoca el anterior.

## 3. Pruebas y vuelta atrás

La CI propuesta usa Windows Server 2022 x64 sin GPU para verificar el ZIP,
instalación en carpeta nueva, HTTPS con identidad comprobada, inferencia CPU,
exportaciones y conservación al reiniciar. Offline en CI significa entrada
exclusivamente local para pip/modelos y proxys de red inválidos durante las
pruebas; no equivale a desconectar físicamente la NIC. Linux ejecuta pruebas
ligeras, no valida este instalador. GPU, Windows cliente físico y LAN quedan
pendientes. Referencia anterior, no valida este paquete:
[Windows](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47694869578)
y [Linux](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47694869432).

Para retirar: ejecute DETENER, copie resultados que quiera conservar a una
ubicación privada, y mueva la carpeta de instalación completa a un archivo
privado o elimínela explícitamente si ya no necesita los trabajos. Elimine
el ZIP extraído, payload y la regla de firewall o confianza del certificado
si las creó. No desinstale Python o VC++ si otro software los usa. Para
rollback use el ZIP anterior verificado y **su** ruta de instalación; no
sobrescriba ni migre la cola entre perfiles automáticamente.
