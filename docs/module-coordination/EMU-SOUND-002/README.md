# EMU-SOUND-002 · Preflight P01 · R1

**BLOCKED para admisión operativa.** Las solicitudes A y B son válidas. El procedimiento público validado sólo admite una captura LCD. Carece de verificación efímera WAV y salida cerrada de métricas para A/B. El origen temporal absoluto queda inconcluso y se separa del diagnóstico de integridad.

[Directiva](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8153702548) · [SOUND-001 R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/041264f1f3fcfc68dead04b279b9016e3c0314a8/docs/module-coordination/EMU-SOUND-001-R1.md) · [Manifiesto para auditoría](P01.json) · [Base de coordinación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/4723660deea399a58a010f844fc499abb5aceaad/FM1-UNIVERSE.md) · emulator-qa.

CODEXJAV, un agente, 0 € adicionales. Se inspeccionaron fuentes y se usaron sólo las funciones de planificación y derivación de parámetros. Sin descargar el FWSC para ejecución, invocar firmware, producir PCM/WAV, lanzar CI, cambiar infraestructura, permisos o motor, ni fusionar. Las observaciones de R1 conservan su alcance.

## 1. Procedencia y exclusión de otras fuentes

| Requisito | Dictamen y evidencia |
|---|---|
| Identidad | RESUELTO. El [árbol recursivo de Felucca 1.8.4](https://api.github.com/repos/hugelton/Felucca/git/trees/a099e112dafc1654127ad5c9e560257dd0d31159?recursive=1) contiene firmware/engines, modo 160000, tipo commit, SHA `9a304aac5b2c29b14f38b8c7777f2dea5531bb92`. [Correspondencia del submódulo](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/.gitmodules). Se cotejaron los fuentes de esa revisión. SHA-256 en el manifiesto. |
| Derechos | [Engines MIT](https://github.com/hugelton/Felucca-Engines/blob/9a304aac5b2c29b14f38b8c7777f2dea5531bb92/LICENSE) y [Felucca GPL-3.0-only](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/README.md#L36-L40). BSP MPL-2.0. El pack CC0 queda excluido. No se distribuye código, preset, banco, firmware ni sonido. La licencia de código no determina por sí sola los derechos de una grabación. |
| Inicialización | [main.c](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/main.c#L51-L75) y [TRK_DEF](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/engines.c#L200-L205) fijan T1 a motor 0, preset 4, patrón 0. [preset_orig](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/ui.c#L1282-L1286) sólo remapea SAMPLE. [apply_preset_to](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/ui.c#L1367-L1387) copia parámetros, envolvente y envíos. PAT(1) en ACID es una referencia, el arranque deja vacíos los pasos. Prohibido cargar el patrón o activar transporte. |
| Síntesis | [ACID](https://github.com/hugelton/Felucca-Engines/blob/9a304aac5b2c29b14f38b8c7777f2dea5531bb92/src/eng_analog.c#L202-L208) fija WAVE, detune, mezcla y ruido a cero. [Render](https://github.com/hugelton/Felucca-Engines/blob/9a304aac5b2c29b14f38b8c7777f2dea5531bb92/src/eng_analog.c#L120-L179) calcula dos fases de sierra con peso nulo de la segunda, sin ruido añadido. [osc_saw](https://github.com/hugelton/Felucca-Engines/blob/9a304aac5b2c29b14f38b8c7777f2dea5531bb92/src/dsp.c#L102-L110) usa fase y corrección BLEP. Filtro y saturación aritméticos. Sin lector de muestras en esta ruta. |
| Efectos | [FX](https://github.com/hugelton/Felucca-Engines/blob/9a304aac5b2c29b14f38b8c7777f2dea5531bb92/src/felucca_engine.h#L125-L126) codifica los cuatro valores con +1 y el cargador resta 1. [Orden](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/core.h#L61) y [procesado](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/fx.c#L562-L612) dan distorsión 20, chorus 0, delay 45 y reverb 15. [Distorsión](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/fx.c#L96-L115) y retornos procesan la señal. Esperar cola tras note_off, sin exigir silencio inmediato. |
| Canal y voces | [G_ROUTE=0](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/params.c#L218), [midi_slot](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/seq.c#L1269-L1297) y [propiedad de nota](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/midi_control.c#L129-L151) asignan canal externo 1 a T1. [Note on/off](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/midi_control.c#L400-L404) actúa sobre esa ruta. Ningún estímulo previsto para T2–T4. |
| Límite | [USB toma la mezcla maestra](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/audio.c#L40-L50). [Restauración](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/project.c#L1423-L1438) podría alterar el estado si existiera un autosave. Requerir dos procesos limpios, sin [flash externa](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-live/src/main.rs#L484-L494), proyecto, panel, carga de presets ni otras entradas. La ausencia de muestras queda sustentada para la ruta estática. Una mezcla no certifica por separado el silencio físico de cada pista. Abortaría cualquier indicio de restauración, señal previa anómala o actividad ajena. |

## 2. Origen temporal USB · INCONCLUSIVE

[STOCK 0.6.0](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-soc/src/usb.rs#L709-L760) numera tramas de bus de 1 ms. [Streaming](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-soc/src/usb.rs#L994-L1037) registra el cambio de estado y tamaños atípicos. Sólo al recibir datos concatena las muestras. Un paquete vacío no añade silencio equivalente. Las respuestas sin datos y los tamaños normales no dejan un mapa completo de offsets. El [recibo S16](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless/lab_dispatch.py#L67-L81) conserva totales y hash. Los [ACK MIDI](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless/lab_dispatch.py#L125-L143) prueban transporte. Ninguno vincula el primer cuadro válido con el reloj de síntesis. No calcular el origen restando frames/44100 a 3000 ms.

**Medición mínima sin tocar STOCK.** En el único A/B futuro, leer localmente la traza ya habilitada. Conservar internamente número de trama de streaming, vacíos iniciales, envíos virtuales reales y ACK. Sólo si existe correspondencia unívoca entre sondeos y datos, acotar la primera entrega a un intervalo de bus y documentar su incertidumbre. No confundirla con generación de la muestra. Medir primer cambio respecto de A en índices PCM y cola relativa. Si faltan marcas, origen nulo y latencia absoluta inconclusa. Para demostrarla haría falta una observación correlacionada de ciclo virtual, primera transferencia no vacía, número de cuadros y offset acumulado por paquete, con retardo de cola conocido. No se dispone de ella en los recibos. Sin instrumentación adicional en esta misión.

## 3. Manifiesto de admisión · dos casos planificados

Se cotejaron 6/6 SHA-256 de los módulos Python con el [bloque de adquisición](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/cf7d4b682255e3855c18d14c7a2b6c2874e19190/name: FM1 DOTJAV Felucca public single boot pilot
on:
  push:
    branches: [test/dotjav-gha-public-felucca-pilot-001-final]
    paths: ['.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml']
permissions: {}
concurrency:
  group: fm1-dotjav-public-felucca-pilot-001-final
  cancel-in-progress: false
jobs:
  provision:
    if: github.run_attempt == 1
    runs-on: ubuntu-22.04
    timeout-minutes: 10
    steps:
      - name: Validate admission gates in this VM and execute one public LCD boot
        shell: bash
        run: |
          set -euo pipefail
          test "$GITHUB_REPOSITORY" = 'josxtm/FM1-USB-MULTIBOOT-'
          test "$GITHUB_REF" = 'refs/heads/test/dotjav-gha-public-felucca-pilot-001-final'
          test "$GITHUB_ACTOR" = 'javiermansoloredo'
          test "$GITHUB_ACTOR_ID" = '365654905'
          test "$GITHUB_EVENT_NAME" = push
          test "$GITHUB_RUN_ATTEMPT" = 1
          python3 - <<'PY'
          import json, os, re, urllib.request
          e=json.load(open(os.environ['GITHUB_EVENT_PATH']))
          before,after=e['before'],e['after']
          if not (e['ref']==os.environ['GITHUB_REF'] and after==os.environ['GITHUB_SHA'] and not e.get('forced') and not e.get('deleted') and all(re.fullmatch(r'[0-9a-f]{40}',x) and x!='0'*40 for x in (before,after))):
              raise SystemExit('admission trigger')
          url='https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-/compare/'+before+'...'+after
          with urllib.request.urlopen(url,timeout=20) as f:
              result=json.loads(f.read(2097153))
          files=result['files']
          if not (result['status']=='ahead' and result['ahead_by']==1 and len(files)==1 and files[0]['status']=='added' and files[0]['filename']=='.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml'):
              raise SystemExit('one distinct approved pilot file required')
          print('PILOT_OWNER_ADMISSION_8073232405_TRIGGER_PASS')
          PY
          test "$(uname -m)" = x86_64
          test "$(id -u)" -ne 0
          test -f /sys/fs/cgroup/cgroup.controllers
          test "$(ps -p 1 -o comm=)" = systemd
          sudo apt-get update -qq
          sudo apt-get install -y --no-install-recommends bubblewrap
          /usr/bin/bwrap --version
          root="$(sudo mktemp -d /run/fm1-v2-work.XXXXXX)"
          usrroot="$(sudo mktemp -d /run/fm1-v2-userspace.XXXXXX)"
          cname="fm1-dj-usr-v2-${GITHUB_RUN_ID}"
          basec="${cname}-base"
          unit="fm1-dj-final-joint-${GITHUB_RUN_ID}.service"
          mounted=0
          usr_mounted=0
          cleanup() {
            sudo systemctl stop "$unit" >/dev/null 2>&1 || true
            docker rm -f "$cname" "$basec" >/dev/null 2>&1 || true
            if [ "$usr_mounted" -eq 1 ]; then sudo umount "$usrroot"; fi
            if [ "$mounted" -eq 1 ]; then sudo umount "$root"; fi
            sudo rmdir "$usrroot" "$root"
          }
          trap cleanup EXIT
          sudo mount -t tmpfs -o size=134217728,nr_inodes=1024,nosuid,nodev,mode=0755 tmpfs "$root"
          mounted=1
          sudo mount -t tmpfs -o size=805306368,nr_inodes=65536,nosuid,nodev,mode=0755 tmpfs "$usrroot"
          usr_mounted=1
          sudo install -d -m 0755 "$usrroot/base"
          sudo install -d -m 0700 "$root/logs"
          image='ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391'
          timeout 90s docker pull --platform linux/amd64 "$image" 2>&1 | sudo tee "$root/logs/pull.log" >/dev/null
          docker create --name "$basec" --platform linux/amd64 --read-only "$image" /bin/true >/dev/null
          timeout 60s docker export "$basec" | sudo tar -xf - -C "$usrroot/base" --no-same-owner
          docker rm "$basec" >/dev/null
          sudo install -d -m 0755 "$usrroot/base/dev"
          for n in null zero random urandom; do
            test ! -e "$usrroot/base/dev/$n"
            sudo touch "$usrroot/base/dev/$n"
          done
          # Whole writable staging root is bounded and separate from the read-only outer container.
          # Only four standard virtual kernel devices are available in the staging chroot.
          rc=0
          timeout 180s docker run -i --name "$cname" --platform linux/amd64 --read-only \
            --memory=1g --memory-swap=1g --pids-limit=64 --cpus=1 --log-driver none \
            --mount "type=bind,src=$usrroot/base,dst=/mnt/fmroot" \
            --mount type=bind,src=/dev/null,dst=/mnt/fmroot/dev/null \
            --mount type=bind,src=/dev/zero,dst=/mnt/fmroot/dev/zero,readonly \
            --mount type=bind,src=/dev/random,dst=/mnt/fmroot/dev/random,readonly \
            --mount type=bind,src=/dev/urandom,dst=/mnt/fmroot/dev/urandom,readonly \
            --tmpfs /tmp:rw,size=8388608,nr_inodes=1024,mode=1777 \
            --tmpfs /run:rw,size=8388608,nr_inodes=1024 \
            "$image" /bin/bash -se 2>&1 <<'SH' | sudo tee "$root/logs/provision.log" >/dev/null || rc=$?
          set -euo pipefail
          dest=/mnt/fmroot
          test -d "$dest/usr" && test -d "$dest/var/lib/dpkg"
          test "$(stat -c '%F' "$dest/dev/null")" = 'character special file'
          test ! -e "$dest/dev/snd" && test ! -e "$dest/dev/bus/usb"
          cp --remove-destination /etc/resolv.conf "$dest/etc/resolv.conf"
          if [ ! -x "$dest/usr/sbin/policy-rc.d" ]; then
            printf '#!/bin/sh\nexit 101\n' > "$dest/usr/sbin/policy-rc.d"
            chmod 0755 "$dest/usr/sbin/policy-rc.d"
          fi
          chroot "$dest" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C DEBIAN_FRONTEND=noninteractive /bin/bash -ec '
            apt-get update -qq
            apt-get install -y --no-install-recommends iproute2=6.1.0-1ubuntu6.4
            test "$(dpkg-query -W -f="\${Version}" iproute2)" = "6.1.0-1ubuntu6.4"
            echo FIXED_IPROUTE2_PASS
            apt-get install -y --no-install-recommends python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1
            dpkg --audit > /var/lib/fm1-dpkg-audit.txt
            test ! -s /var/lib/fm1-dpkg-audit.txt
            dpkg-query -W -f="\${binary:Package}\t\${Version}\t\${Architecture}\n" | LC_ALL=C sort > /var/lib/fm1-package-inventory.tsv
            apt-get clean
            echo FULL_DEPENDENCIES_PASS
          '
          SH
          # Exact causal output, if any, remains bounded; no alternate retry.
          if [ "$rc" -ne 0 ]; then
            sudo grep -Ein -C 5 'dpkg: error|read-only file|unable to|no space left|not permitted|sub-process|cannot |failed|FIXED_IPROUTE2_PASS' "$root/logs/provision.log" | tail -n 100 || true
            sudo tail -n 20 "$root/logs/provision.log"
            exit "$rc"
          fi
          sudo grep -qx FIXED_IPROUTE2_PASS "$root/logs/provision.log"
          sudo grep -qx FULL_DEPENDENCIES_PASS "$root/logs/provision.log"
          docker rm "$cname" >/dev/null
          # Staging is no longer writable after the custodian completes installation.
          sudo mount -o remount,ro,nosuid,nodev "$usrroot"
          sudo python3 - "$usrroot/base" "$root/logs" <<'PY'
          import hashlib, json, os, pathlib, stat, sys
          base=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          def digest(path):
              h=hashlib.sha256()
              with path.open('rb') as f:
                  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
              return h.hexdigest()
          require(os.statvfs(base).f_flag & os.ST_RDONLY,'frozen stage')
          require((base/'var/lib/fm1-dpkg-audit.txt').stat().st_size==0,'dpkg audit')
          pkg=base/'var/lib/fm1-package-inventory.tsv'
          packages=pkg.read_text().splitlines()
          inventory={}
          for line in packages:
              name,version,arch=line.split('\t')
              require(bool(name and version and arch),'inventory fields')
              inventory[name.split(':')[0]]=version
          deps='python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1'.split()
          require(all(n in inventory for n in deps) and inventory['iproute2']=='6.1.0-1ubuntu6.4','all packages')
          usr=base/'usr'
          def manifest():
              rows=[]
              counts={'regular':0,'symlink':0,'directory':0,'regular_bytes':0}
              for root,dirs,files in os.walk(usr,followlinks=False):
                  for n in sorted(dirs+files):
                      p=pathlib.Path(root)/n; st=p.lstat()
                      e={'path':p.relative_to(usr).as_posix(),'mode':stat.S_IMODE(st.st_mode),'uid':st.st_uid,'gid':st.st_gid}
                      if p.is_symlink(): e.update(type='symlink',target=os.readlink(p)); counts['symlink']+=1
                      elif stat.S_ISREG(st.st_mode):
                          e.update(type='regular',bytes=st.st_size,sha256=digest(p)); counts['regular']+=1; counts['regular_bytes']+=st.st_size
                      elif stat.S_ISDIR(st.st_mode): e.update(type='directory'); counts['directory']+=1
                      else: raise RuntimeError('unexpected userspace member')
                      rows.append(e)
              raw=b''.join((json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode() for x in sorted(rows,key=lambda x:x['path']))
              return raw,counts
          raw,counts=manifest()
          require(len(raw)<=32*1024*1024,'manifest size')
          (out/'usr-manifest.jsonl').write_bytes(raw)
          reread,again=manifest()
          require(raw==reread and counts==again,'independent reread parity')
          require(digest(pkg)=='6843fa3298e3484924cf6d88cfc71f063677b6c0ac37b5b0bf1dbcd063c1db6d','accepted package inventory drift')
          require(hashlib.sha256(raw).hexdigest()=='cb2c0fa5db5c6b7977d05ded373b15e5946bedd0f8d2862cc2fb75db252e1d50','accepted userspace manifest drift')
          print('FIXED_IPROUTE2_PASS')
          print('FULL_DEPENDENCIES_PASS',json.dumps({n:inventory[n] for n in deps},sort_keys=True))
          print('PACKAGE_INVENTORY_SHA256',digest(pkg),'rows',len(packages),'bytes',pkg.stat().st_size)
          for line in packages: print('PACKAGE',line)
          print('USR_MANIFEST_SHA256',hashlib.sha256(raw).hexdigest(),'bytes',len(raw),json.dumps(counts,sort_keys=True))
          print('READ_ONLY_INTEGRITY_PASS',json.dumps({'rootfs_bytes':os.statvfs(base).f_blocks*os.statvfs(base).f_frsize,'rootfs_inodes':os.statvfs(base).f_files,'firmware_executed':False,'engine_downloaded':False},sort_keys=True))
          PY
          sudo install -d -m 0755 "$root/code" "$root/inputs"
          sudo install -d -o nobody -g nogroup -m 0700 "$root/work"
          sudo install -d -m 0700 "$root/return"
          fetch() {
            sudo curl --fail --silent --show-error --location --max-time 40 --max-filesize "$2" --proto '=https' --proto-redir '=https' "$1" -o "$3"
            test "$(sudo stat -c '%s' "$3")" = "$2"
            printf '%s  %s\n' "$4" "$3" | sudo sha256sum -c -
          }
          base='https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless'
          fetch "$base/lab_contract.py" 8833 "$root/code/lab_contract.py" c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15
          fetch "$base/lab_native.py" 5528 "$root/code/lab_native.py" 724fd5064847a34db6af4ceba218a8624a03637f5c00a02fbc1567689d9952fb
          fetch "$base/netguard.py" 3944 "$root/code/netguard.py" 15aca258b792d0a6cb024bf6b249c9fdeeb2b089274ba2395bfe750f4490deb5
          fetch "$base/lab_dispatch.py" 14879 "$root/code/lab_dispatch.py" ccf670c48f2588685a5e7c178ed63f1aedb06e46f8f5a93443734ebc2812e77e
          fetch "$base/pcm_capture.py" 3028 "$root/code/pcm_capture.py" 566d5cb625ed3b2065c4ad3a63817a11e5c61ebf39e2a38a3590d67fd4a012fd
          fetch "$base/verify_pcm24.py" 9951 "$root/code/verify_pcm24.py" 900f596a57e2e5b8a81b51eeb57d6d548541dd28fd13fecff5480318fdf208e0
          fetch 'https://github.com/joakimeriksson/fm1-emu/releases/download/v0.6.0/fm1-emu-0.6.0-linux-x86_64.tar.gz' 3039602 "$root/inputs/engine.tar.gz" 68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0
          fetch 'https://github.com/hugelton/Felucca/releases/download/v1.8.4/felucca-1.8.4.fwsc' 610286 "$root/inputs/input.fwsc" fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe
          sudo python3 - "$root" <<'PY'
          import hashlib, pathlib, sys, tarfile
          root=pathlib.Path(sys.argv[1])
          with tarfile.open(root/'inputs/engine.tar.gz','r:gz') as t:
              m=t.getmember('fm1-emu-0.6.0-linux-x86_64/fm1-live')
              if not m.isfile() or not 0<m.size<16000000: raise SystemExit('engine member')
              data=t.extractfile(m).read()
          if hashlib.sha256(data).hexdigest()!='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6': raise SystemExit('engine pin')
          (root/'inputs/fm1-live').write_bytes(data)
          PY
          sudo tee "$root/code/joint.py" >/dev/null <<'PY'
          import hashlib, json, os, pathlib, subprocess, sys
          import lab_native, netguard
          p=pathlib.Path(sys.argv[1])
          usr=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          require(os.geteuid()!=0,'UID')
          for path in (p/'code',p/'inputs',p/'code/lab_native.py',p/'inputs/fm1-live',p/'inputs/input.fwsc'):
              require(path.stat().st_uid==0 and not os.access(path,os.W_OK),'protected roots')
          cg=pathlib.Path('/sys/fs/cgroup'+pathlib.Path('/proc/self/cgroup').read_text().strip().split('::',1)[1])
          def read(n): return (cg/n).read_text().strip()
          require(read('memory.max')=='1073741824' and read('memory.swap.max')=='0' and read('pids.max')=='64','cgroup')
          cpu=[int(a) for a in read('cpu.max').split()]
          require(cpu[0]==cpu[1],'CPU')
          v=os.statvfs(p)
          require(v.f_blocks*v.f_frsize==134217728 and v.f_files<=1024,'staging/output bounds')
          mountmap={'/code/'+n:p/'code'/n for n in ('lab_contract.py','lab_native.py','netguard.py')}
          mountmap.update({'/inputs/fm1-live':p/'inputs/fm1-live','/inputs/input.fwsc':p/'inputs/input.fwsc'})
          payload='''import hashlib, json, os, pathlib, sys
          sys.path.insert(0,"/code")
          from netguard import worker_probe
          def require(x,n):
              if not x: raise RuntimeError(n)
          probe=worker_probe(sys.argv[1])
          for path in ("/inputs/fm1-live","/inputs/input.fwsc","/code/lab_native.py"):
              require(os.statvfs(path).f_flag & os.ST_RDONLY,"read-only")
          require(not pathlib.Path("/dev/snd").exists() and not pathlib.Path("/dev/bus/usb").exists(),"devices")
          require(hashlib.file_digest(open("/inputs/fm1-live","rb"),"sha256").hexdigest()=="dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6","engine")
          require(hashlib.file_digest(open("/inputs/input.fwsc","rb"),"sha256").hexdigest()=="fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe","fw")
          print("ORIGINAL_SANDBOX_NEUTRAL_PASS",json.dumps({"interfaces":probe["interfaces"],"main_routes":probe["main_routes"],"external_route":probe["external_route"],"loopback":probe["loopback"],"firmware_executed":False}))
          '''
          args=lab_native.sandbox(p/'work',mountmap)
          # Exact read-only userspace substitution from the admitted historical public E06 recipe.
          pos=args.index('--ro-bind')
          require(args[pos+1:pos+3]==['/usr','/usr'],'original mount shape')
          require(not os.access(usr,os.W_OK) and usr.stat().st_uid==0,'protected userspace')
          uv=os.statvfs(usr)
          require(uv.f_blocks*uv.f_frsize==805306368 and uv.f_files<=65536,'userspace staging bounds')
          args[pos+1]=str(usr)
          # Only the original sandbox and innocuous Python are invoked, never worker/native_shot.
          with (p/'work'/'neutral.log').open('xb') as log:
              subprocess.run(args+['--','/usr/bin/python3','-B','-c',payload,netguard.namespace()],stdout=log,stderr=subprocess.STDOUT,timeout=30,check=True)
          raw=(p/'work'/'neutral.log').read_bytes()
          require(len(raw)<65536 and b'ORIGINAL_SANDBOX_NEUTRAL_PASS' in raw,'neutral evidence')
          # Original historical dynamic-loader dependency inspection; no application entrypoint.
          with (p/'work'/'loader.log').open('xb') as log:
              subprocess.run(args+['--','/lib64/ld-linux-x86-64.so.2','--list','/inputs/fm1-live'],stdout=log,stderr=subprocess.STDOUT,timeout=20,check=True)
          require((p/'work'/'loader.log').stat().st_size<65536,'dependency log')
          print('JOINT_NEUTRAL_PASS',json.dumps({'cpu_max':read('cpu.max'),'memory_max':read('memory.max'),'swap_max':read('memory.swap.max'),'pids_max':read('pids.max'),'bounded_bytes':v.f_blocks*v.f_frsize,'bounded_inodes':v.f_files,'network_readonly_fixture':'PASS','loader_list_only':'PASS','firmware_executed':False},sort_keys=True),flush=True)
          # One owner-admitted public event-free LCD boot, only after every gate above.
          import lab_contract, lab_dispatch
          original=lab_native.sandbox
          def sandbox_with_verified_usr(work,mounts):
              command=original(work,mounts)
              offset=command.index('--ro-bind')
              require(command[offset+1:offset+3]==['/usr','/usr'],'original mount shape')
              require(os.statvfs(usr).f_flag & os.ST_RDONLY,'frozen userspace')
              command[offset+1]=str(usr)
              return command
          lab_native.sandbox=sandbox_with_verified_usr
          request=lab_contract.example('native-felucca-184')
          require(request['duration_ms']==2800 and request['events']==[] and request['capabilities']==['lcd.ppm'] and request['mode']=='FULL_SYSTEM','specific approved public request')
          plan=lab_contract.plan(request)
          with (p/'work'/'single-attempt').open('x') as marker:
              marker.write(plan['request_sha256'])
          print('PILOT_ATTEMPT_STARTED',plan['request_sha256'],flush=True)
          result=lab_dispatch.dispatch(request,p/'work'/'pilot',p/'inputs'/'fm1-live',p/'inputs'/'input.fwsc',trusted_lab=True)
          require(result['status']=='CAPTURE_VERIFIED','native shot result '+str(result.get('reason','unknown')))
          verified=lab_dispatch.verify_receipt(p/'work'/'pilot',request)
          require(result==verified and verified['capabilities']['lcd.ppm']['status']=='CAPTURE_VERIFIED','original receipt verification')
          print('PILOT_CAPTURE_VERIFIED',json.dumps({'request_sha256':plan['request_sha256'],'status':result['status'],'lcd':result['capabilities']['lcd.ppm'],'firmware_executed':True},sort_keys=True),flush=True)
          PY
          sudo chmod 0444 "$root/code/"*.py "$root/inputs/input.fwsc" "$root/inputs/engine.tar.gz"
          sudo chmod 0555 "$root/code" "$root/inputs" "$root/inputs/fm1-live"
          pin_before="$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          py="$(find /opt/hostedtoolcache/Python -path '*/3.12.*/x64/bin/python3' -print | sort -V | tail -1)"
          test -x "$py"
          "$py" -B -c 'import hashlib; assert hasattr(hashlib,"file_digest")'
          rc=0
          timeout 75s sudo systemd-run --unit="$unit" --wait --pipe --collect --service-type=exec \
            --property=User=nobody --property=Group=nogroup --property=NoNewPrivileges=yes \
            --property=ProtectSystem=strict --property=ProtectHome=yes --property=PrivateDevices=yes \
            --property=PrivateNetwork=yes --property=ProtectControlGroups=yes \
            --property="ReadWritePaths=$root/work" \
            --property=CPUQuota=100% --property=MemoryMax=1G --property=MemorySwapMax=0 --property=TasksMax=64 \
            --property='TemporaryFileSystem=/tmp:rw,size=8388608,nr_inodes=128,mode=1777' \
            --property=RuntimeMaxSec=60s --property=TimeoutStopSec=3s --property=KillMode=control-group \
            "$py" -B "$root/code/joint.py" "$root" "$usrroot/base/usr" 2>&1 | sudo tee "$root/return/joint-status.log" >/dev/null || rc=$?
          sudo tail -n 25 "$root/return/joint-status.log"
          if [ "$rc" -ne 0 ]; then
            sudo tail -c 8192 "$root/work/neutral.log" 2>/dev/null || true
            sudo tail -c 8192 "$root/work/loader.log" 2>/dev/null || true
            exit "$rc"
          fi
          test "$pin_before" = "$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          group="/sys/fs/cgroup/system.slice/$unit"
          if [ -e "$group/cgroup.events" ]; then grep -qx 'populated 0' "$group/cgroup.events"; fi
          sudo grep -q '^JOINT_NEUTRAL_PASS ' "$root/return/joint-status.log"
          sudo grep -q '^PILOT_CAPTURE_VERIFIED ' "$root/return/joint-status.log"
          sudo python3 - "$root" "$GITHUB_RUN_ID" "$GITHUB_SHA" <<'PY'
          import base64, hashlib, json, pathlib, sys, zipfile
          p=pathlib.Path(sys.argv[1])
          base=p/'work'/'pilot'
          def require(x,label):
              if not x: raise RuntimeError(label)
          def h(data): return hashlib.sha256(data).hexdigest()
          request=(base/'request.json').read_bytes()
          receipt=(base/'receipt.json').read_bytes()
          r=json.loads(receipt); q=json.loads(request)
          canonical=json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
          require(q['events']==[] and q['capabilities']==['lcd.ppm'] and q['duration_ms']==2800,'scope')
          require(r['status']=='CAPTURE_VERIFIED' and r['request_sha256']==h(canonical),'receipt')
          require(r['engine_sha256']=='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6' and r['subject_sha256']=='fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe','input pins')
          lcdpath=base/'run'/'work'/'lcd.ppm'
          require(lcdpath.is_file() and not lcdpath.is_symlink() and lcdpath.resolve().is_relative_to((base/'run').resolve()),'LCD path')
          lcd=lcdpath.read_bytes()
          cap=r['capabilities']['lcd.ppm']; require(cap['status']=='CAPTURE_VERIFIED' and cap['artifact']['sha256']==h(lcd) and cap['artifact']['bytes']==len(lcd),'LCD receipt')
          require(len(lcd)==172815 and lcd.startswith(b'P6\n240 240\n255\n'),'LCD P6 240x240')
          contents={'request.json':request,'receipt.json':receipt,'lcd.ppm':lcd}
          manifest={'schema':'fm1.dotjav.public.pilot/v1','classification':'PUBLIC_EVENT_FREE_LCD_ONLY','operator_scope':'DOTJAV_OWNER_AUTHORIZED_ONE_OFF','admission_comment':8073232405,'run_id':sys.argv[2],'commit':sys.argv[3],'request_sha256':h(canonical),'receipt_sha256':h(receipt),'firmware_executed':True,'files':{n:{'bytes':len(b),'sha256':h(b)} for n,b in contents.items()}}
          out=p/'return'/'felucca-public-lcd.zip'
          with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
              for n,b in contents.items(): z.writestr(n,b)
              z.writestr('manifest.json',json.dumps(manifest,sort_keys=True,separators=(',',':')))
          with zipfile.ZipFile(out) as z:
              require(z.testzip() is None and set(z.namelist())==set(contents)|{'manifest.json'},'ZIP CRC')
              require(all(z.read(n)==b for n,b in contents.items()),'ZIP readback')
          raw=out.read_bytes()
          require(len(raw)<=262144,'return bound')
          print('PILOT_PUBLIC_EXPORT',json.dumps({'bytes':len(raw),'sha256':h(raw),'lcd_sha256':h(lcd),'receipt_sha256':h(receipt)},sort_keys=True))
          encoded=base64.b64encode(raw).decode('ascii')
          chunks=[encoded[i:i+2048] for i in range(0,len(encoded),2048)]
          for i,chunk in enumerate(chunks): print('PILOT_RETURN_CHUNK',i,len(chunks),chunk)
          PY
          echo 'PUBLIC_PILOT_ONE_ATTEMPT_CAPTURE_VERIFIED'
#L184-L200). [Contrato](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless/lab_contract.py#L84-L149) y [settings](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless/lab_native.py#L32-L55) dieron PLANNED_NOT_EXECUTED para 2/2. Los hashes completos de solicitudes canónicas, entradas y comandos se conservan en [P01.json](P01.json). Las propiedades esperadas no son resultados medidos.

| Caso | Entrada USB virtual · 3000 ms | Resultado del plan |
|---|---|---|
| A | Sólo S16, cero eventos. Sin capacidad MIDI porque exigiría notas explícitas. | 33ea3023… · keys vacío, USB activo |
| B | S16 y MIDI, canal 1, nota propia 62, velocidad 80 a 2000 ms, off a 2300 ms | f251e4ee… · 903e50 y 803e00, dos eventos de 64, ambos antes de 2960 ms |

[Worker](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless/lab_native.py#L81-L119) conserva FM1_BENCH_KEYS presente y vacío para inhibir entradas implícitas. --midi none excluye MIDI del host, --usb mantiene el bus emulado. --lcd-only no impide la salida USB. [collect](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless/lab_dispatch.py#L175-L199) no exige capacidad LCD y sólo pide comprobación MIDI en B. El fichero LCD incidental también debe quedar local.

### Comandos exactos y frontera de ejecución

Para reproducir **sólo planificación** desde el directorio de las seis fuentes fijadas con P01.json al lado, sin cargar el dispatcher operativo ni usar binarios:

```sh
python3 -B - <<'PY'
import json, lab_contract as c, lab_native as n
with open("P01.json") as src:
    m = json.load(src, object_pairs_hook=c.unique_pairs)
for name in ("A", "B"):
    case = m["cases"][name]
    plan = c.plan(case["request"])
    expected = case["expected_settings_subset"]
    actual = n.settings(plan["request"])
    if plan["request_sha256"] != case["request_sha256"] or any(actual[k] != v for k,v in expected.items()):
        raise SystemExit("STOP")
    print(name, plan["status"], plan["request_sha256"])
PY
```

**Referencia para auditoría posterior, no autorizada para ejecución.** P01.json fija argv y entorno del proceso interior. No invocarlo directamente. Dentro del supervisor original, con p, require y puente RO de [joint.py](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/cf7d4b682255e3855c18d14c7a2b6c2874e19190/name: FM1 DOTJAV Felucca public single boot pilot
on:
  push:
    branches: [test/dotjav-gha-public-felucca-pilot-001-final]
    paths: ['.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml']
permissions: {}
concurrency:
  group: fm1-dotjav-public-felucca-pilot-001-final
  cancel-in-progress: false
jobs:
  provision:
    if: github.run_attempt == 1
    runs-on: ubuntu-22.04
    timeout-minutes: 10
    steps:
      - name: Validate admission gates in this VM and execute one public LCD boot
        shell: bash
        run: |
          set -euo pipefail
          test "$GITHUB_REPOSITORY" = 'josxtm/FM1-USB-MULTIBOOT-'
          test "$GITHUB_REF" = 'refs/heads/test/dotjav-gha-public-felucca-pilot-001-final'
          test "$GITHUB_ACTOR" = 'javiermansoloredo'
          test "$GITHUB_ACTOR_ID" = '365654905'
          test "$GITHUB_EVENT_NAME" = push
          test "$GITHUB_RUN_ATTEMPT" = 1
          python3 - <<'PY'
          import json, os, re, urllib.request
          e=json.load(open(os.environ['GITHUB_EVENT_PATH']))
          before,after=e['before'],e['after']
          if not (e['ref']==os.environ['GITHUB_REF'] and after==os.environ['GITHUB_SHA'] and not e.get('forced') and not e.get('deleted') and all(re.fullmatch(r'[0-9a-f]{40}',x) and x!='0'*40 for x in (before,after))):
              raise SystemExit('admission trigger')
          url='https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-/compare/'+before+'...'+after
          with urllib.request.urlopen(url,timeout=20) as f:
              result=json.loads(f.read(2097153))
          files=result['files']
          if not (result['status']=='ahead' and result['ahead_by']==1 and len(files)==1 and files[0]['status']=='added' and files[0]['filename']=='.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml'):
              raise SystemExit('one distinct approved pilot file required')
          print('PILOT_OWNER_ADMISSION_8073232405_TRIGGER_PASS')
          PY
          test "$(uname -m)" = x86_64
          test "$(id -u)" -ne 0
          test -f /sys/fs/cgroup/cgroup.controllers
          test "$(ps -p 1 -o comm=)" = systemd
          sudo apt-get update -qq
          sudo apt-get install -y --no-install-recommends bubblewrap
          /usr/bin/bwrap --version
          root="$(sudo mktemp -d /run/fm1-v2-work.XXXXXX)"
          usrroot="$(sudo mktemp -d /run/fm1-v2-userspace.XXXXXX)"
          cname="fm1-dj-usr-v2-${GITHUB_RUN_ID}"
          basec="${cname}-base"
          unit="fm1-dj-final-joint-${GITHUB_RUN_ID}.service"
          mounted=0
          usr_mounted=0
          cleanup() {
            sudo systemctl stop "$unit" >/dev/null 2>&1 || true
            docker rm -f "$cname" "$basec" >/dev/null 2>&1 || true
            if [ "$usr_mounted" -eq 1 ]; then sudo umount "$usrroot"; fi
            if [ "$mounted" -eq 1 ]; then sudo umount "$root"; fi
            sudo rmdir "$usrroot" "$root"
          }
          trap cleanup EXIT
          sudo mount -t tmpfs -o size=134217728,nr_inodes=1024,nosuid,nodev,mode=0755 tmpfs "$root"
          mounted=1
          sudo mount -t tmpfs -o size=805306368,nr_inodes=65536,nosuid,nodev,mode=0755 tmpfs "$usrroot"
          usr_mounted=1
          sudo install -d -m 0755 "$usrroot/base"
          sudo install -d -m 0700 "$root/logs"
          image='ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391'
          timeout 90s docker pull --platform linux/amd64 "$image" 2>&1 | sudo tee "$root/logs/pull.log" >/dev/null
          docker create --name "$basec" --platform linux/amd64 --read-only "$image" /bin/true >/dev/null
          timeout 60s docker export "$basec" | sudo tar -xf - -C "$usrroot/base" --no-same-owner
          docker rm "$basec" >/dev/null
          sudo install -d -m 0755 "$usrroot/base/dev"
          for n in null zero random urandom; do
            test ! -e "$usrroot/base/dev/$n"
            sudo touch "$usrroot/base/dev/$n"
          done
          # Whole writable staging root is bounded and separate from the read-only outer container.
          # Only four standard virtual kernel devices are available in the staging chroot.
          rc=0
          timeout 180s docker run -i --name "$cname" --platform linux/amd64 --read-only \
            --memory=1g --memory-swap=1g --pids-limit=64 --cpus=1 --log-driver none \
            --mount "type=bind,src=$usrroot/base,dst=/mnt/fmroot" \
            --mount type=bind,src=/dev/null,dst=/mnt/fmroot/dev/null \
            --mount type=bind,src=/dev/zero,dst=/mnt/fmroot/dev/zero,readonly \
            --mount type=bind,src=/dev/random,dst=/mnt/fmroot/dev/random,readonly \
            --mount type=bind,src=/dev/urandom,dst=/mnt/fmroot/dev/urandom,readonly \
            --tmpfs /tmp:rw,size=8388608,nr_inodes=1024,mode=1777 \
            --tmpfs /run:rw,size=8388608,nr_inodes=1024 \
            "$image" /bin/bash -se 2>&1 <<'SH' | sudo tee "$root/logs/provision.log" >/dev/null || rc=$?
          set -euo pipefail
          dest=/mnt/fmroot
          test -d "$dest/usr" && test -d "$dest/var/lib/dpkg"
          test "$(stat -c '%F' "$dest/dev/null")" = 'character special file'
          test ! -e "$dest/dev/snd" && test ! -e "$dest/dev/bus/usb"
          cp --remove-destination /etc/resolv.conf "$dest/etc/resolv.conf"
          if [ ! -x "$dest/usr/sbin/policy-rc.d" ]; then
            printf '#!/bin/sh\nexit 101\n' > "$dest/usr/sbin/policy-rc.d"
            chmod 0755 "$dest/usr/sbin/policy-rc.d"
          fi
          chroot "$dest" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C DEBIAN_FRONTEND=noninteractive /bin/bash -ec '
            apt-get update -qq
            apt-get install -y --no-install-recommends iproute2=6.1.0-1ubuntu6.4
            test "$(dpkg-query -W -f="\${Version}" iproute2)" = "6.1.0-1ubuntu6.4"
            echo FIXED_IPROUTE2_PASS
            apt-get install -y --no-install-recommends python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1
            dpkg --audit > /var/lib/fm1-dpkg-audit.txt
            test ! -s /var/lib/fm1-dpkg-audit.txt
            dpkg-query -W -f="\${binary:Package}\t\${Version}\t\${Architecture}\n" | LC_ALL=C sort > /var/lib/fm1-package-inventory.tsv
            apt-get clean
            echo FULL_DEPENDENCIES_PASS
          '
          SH
          # Exact causal output, if any, remains bounded; no alternate retry.
          if [ "$rc" -ne 0 ]; then
            sudo grep -Ein -C 5 'dpkg: error|read-only file|unable to|no space left|not permitted|sub-process|cannot |failed|FIXED_IPROUTE2_PASS' "$root/logs/provision.log" | tail -n 100 || true
            sudo tail -n 20 "$root/logs/provision.log"
            exit "$rc"
          fi
          sudo grep -qx FIXED_IPROUTE2_PASS "$root/logs/provision.log"
          sudo grep -qx FULL_DEPENDENCIES_PASS "$root/logs/provision.log"
          docker rm "$cname" >/dev/null
          # Staging is no longer writable after the custodian completes installation.
          sudo mount -o remount,ro,nosuid,nodev "$usrroot"
          sudo python3 - "$usrroot/base" "$root/logs" <<'PY'
          import hashlib, json, os, pathlib, stat, sys
          base=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          def digest(path):
              h=hashlib.sha256()
              with path.open('rb') as f:
                  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
              return h.hexdigest()
          require(os.statvfs(base).f_flag & os.ST_RDONLY,'frozen stage')
          require((base/'var/lib/fm1-dpkg-audit.txt').stat().st_size==0,'dpkg audit')
          pkg=base/'var/lib/fm1-package-inventory.tsv'
          packages=pkg.read_text().splitlines()
          inventory={}
          for line in packages:
              name,version,arch=line.split('\t')
              require(bool(name and version and arch),'inventory fields')
              inventory[name.split(':')[0]]=version
          deps='python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1'.split()
          require(all(n in inventory for n in deps) and inventory['iproute2']=='6.1.0-1ubuntu6.4','all packages')
          usr=base/'usr'
          def manifest():
              rows=[]
              counts={'regular':0,'symlink':0,'directory':0,'regular_bytes':0}
              for root,dirs,files in os.walk(usr,followlinks=False):
                  for n in sorted(dirs+files):
                      p=pathlib.Path(root)/n; st=p.lstat()
                      e={'path':p.relative_to(usr).as_posix(),'mode':stat.S_IMODE(st.st_mode),'uid':st.st_uid,'gid':st.st_gid}
                      if p.is_symlink(): e.update(type='symlink',target=os.readlink(p)); counts['symlink']+=1
                      elif stat.S_ISREG(st.st_mode):
                          e.update(type='regular',bytes=st.st_size,sha256=digest(p)); counts['regular']+=1; counts['regular_bytes']+=st.st_size
                      elif stat.S_ISDIR(st.st_mode): e.update(type='directory'); counts['directory']+=1
                      else: raise RuntimeError('unexpected userspace member')
                      rows.append(e)
              raw=b''.join((json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode() for x in sorted(rows,key=lambda x:x['path']))
              return raw,counts
          raw,counts=manifest()
          require(len(raw)<=32*1024*1024,'manifest size')
          (out/'usr-manifest.jsonl').write_bytes(raw)
          reread,again=manifest()
          require(raw==reread and counts==again,'independent reread parity')
          require(digest(pkg)=='6843fa3298e3484924cf6d88cfc71f063677b6c0ac37b5b0bf1dbcd063c1db6d','accepted package inventory drift')
          require(hashlib.sha256(raw).hexdigest()=='cb2c0fa5db5c6b7977d05ded373b15e5946bedd0f8d2862cc2fb75db252e1d50','accepted userspace manifest drift')
          print('FIXED_IPROUTE2_PASS')
          print('FULL_DEPENDENCIES_PASS',json.dumps({n:inventory[n] for n in deps},sort_keys=True))
          print('PACKAGE_INVENTORY_SHA256',digest(pkg),'rows',len(packages),'bytes',pkg.stat().st_size)
          for line in packages: print('PACKAGE',line)
          print('USR_MANIFEST_SHA256',hashlib.sha256(raw).hexdigest(),'bytes',len(raw),json.dumps(counts,sort_keys=True))
          print('READ_ONLY_INTEGRITY_PASS',json.dumps({'rootfs_bytes':os.statvfs(base).f_blocks*os.statvfs(base).f_frsize,'rootfs_inodes':os.statvfs(base).f_files,'firmware_executed':False,'engine_downloaded':False},sort_keys=True))
          PY
          sudo install -d -m 0755 "$root/code" "$root/inputs"
          sudo install -d -o nobody -g nogroup -m 0700 "$root/work"
          sudo install -d -m 0700 "$root/return"
          fetch() {
            sudo curl --fail --silent --show-error --location --max-time 40 --max-filesize "$2" --proto '=https' --proto-redir '=https' "$1" -o "$3"
            test "$(sudo stat -c '%s' "$3")" = "$2"
            printf '%s  %s\n' "$4" "$3" | sudo sha256sum -c -
          }
          base='https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless'
          fetch "$base/lab_contract.py" 8833 "$root/code/lab_contract.py" c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15
          fetch "$base/lab_native.py" 5528 "$root/code/lab_native.py" 724fd5064847a34db6af4ceba218a8624a03637f5c00a02fbc1567689d9952fb
          fetch "$base/netguard.py" 3944 "$root/code/netguard.py" 15aca258b792d0a6cb024bf6b249c9fdeeb2b089274ba2395bfe750f4490deb5
          fetch "$base/lab_dispatch.py" 14879 "$root/code/lab_dispatch.py" ccf670c48f2588685a5e7c178ed63f1aedb06e46f8f5a93443734ebc2812e77e
          fetch "$base/pcm_capture.py" 3028 "$root/code/pcm_capture.py" 566d5cb625ed3b2065c4ad3a63817a11e5c61ebf39e2a38a3590d67fd4a012fd
          fetch "$base/verify_pcm24.py" 9951 "$root/code/verify_pcm24.py" 900f596a57e2e5b8a81b51eeb57d6d548541dd28fd13fecff5480318fdf208e0
          fetch 'https://github.com/joakimeriksson/fm1-emu/releases/download/v0.6.0/fm1-emu-0.6.0-linux-x86_64.tar.gz' 3039602 "$root/inputs/engine.tar.gz" 68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0
          fetch 'https://github.com/hugelton/Felucca/releases/download/v1.8.4/felucca-1.8.4.fwsc' 610286 "$root/inputs/input.fwsc" fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe
          sudo python3 - "$root" <<'PY'
          import hashlib, pathlib, sys, tarfile
          root=pathlib.Path(sys.argv[1])
          with tarfile.open(root/'inputs/engine.tar.gz','r:gz') as t:
              m=t.getmember('fm1-emu-0.6.0-linux-x86_64/fm1-live')
              if not m.isfile() or not 0<m.size<16000000: raise SystemExit('engine member')
              data=t.extractfile(m).read()
          if hashlib.sha256(data).hexdigest()!='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6': raise SystemExit('engine pin')
          (root/'inputs/fm1-live').write_bytes(data)
          PY
          sudo tee "$root/code/joint.py" >/dev/null <<'PY'
          import hashlib, json, os, pathlib, subprocess, sys
          import lab_native, netguard
          p=pathlib.Path(sys.argv[1])
          usr=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          require(os.geteuid()!=0,'UID')
          for path in (p/'code',p/'inputs',p/'code/lab_native.py',p/'inputs/fm1-live',p/'inputs/input.fwsc'):
              require(path.stat().st_uid==0 and not os.access(path,os.W_OK),'protected roots')
          cg=pathlib.Path('/sys/fs/cgroup'+pathlib.Path('/proc/self/cgroup').read_text().strip().split('::',1)[1])
          def read(n): return (cg/n).read_text().strip()
          require(read('memory.max')=='1073741824' and read('memory.swap.max')=='0' and read('pids.max')=='64','cgroup')
          cpu=[int(a) for a in read('cpu.max').split()]
          require(cpu[0]==cpu[1],'CPU')
          v=os.statvfs(p)
          require(v.f_blocks*v.f_frsize==134217728 and v.f_files<=1024,'staging/output bounds')
          mountmap={'/code/'+n:p/'code'/n for n in ('lab_contract.py','lab_native.py','netguard.py')}
          mountmap.update({'/inputs/fm1-live':p/'inputs/fm1-live','/inputs/input.fwsc':p/'inputs/input.fwsc'})
          payload='''import hashlib, json, os, pathlib, sys
          sys.path.insert(0,"/code")
          from netguard import worker_probe
          def require(x,n):
              if not x: raise RuntimeError(n)
          probe=worker_probe(sys.argv[1])
          for path in ("/inputs/fm1-live","/inputs/input.fwsc","/code/lab_native.py"):
              require(os.statvfs(path).f_flag & os.ST_RDONLY,"read-only")
          require(not pathlib.Path("/dev/snd").exists() and not pathlib.Path("/dev/bus/usb").exists(),"devices")
          require(hashlib.file_digest(open("/inputs/fm1-live","rb"),"sha256").hexdigest()=="dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6","engine")
          require(hashlib.file_digest(open("/inputs/input.fwsc","rb"),"sha256").hexdigest()=="fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe","fw")
          print("ORIGINAL_SANDBOX_NEUTRAL_PASS",json.dumps({"interfaces":probe["interfaces"],"main_routes":probe["main_routes"],"external_route":probe["external_route"],"loopback":probe["loopback"],"firmware_executed":False}))
          '''
          args=lab_native.sandbox(p/'work',mountmap)
          # Exact read-only userspace substitution from the admitted historical public E06 recipe.
          pos=args.index('--ro-bind')
          require(args[pos+1:pos+3]==['/usr','/usr'],'original mount shape')
          require(not os.access(usr,os.W_OK) and usr.stat().st_uid==0,'protected userspace')
          uv=os.statvfs(usr)
          require(uv.f_blocks*uv.f_frsize==805306368 and uv.f_files<=65536,'userspace staging bounds')
          args[pos+1]=str(usr)
          # Only the original sandbox and innocuous Python are invoked, never worker/native_shot.
          with (p/'work'/'neutral.log').open('xb') as log:
              subprocess.run(args+['--','/usr/bin/python3','-B','-c',payload,netguard.namespace()],stdout=log,stderr=subprocess.STDOUT,timeout=30,check=True)
          raw=(p/'work'/'neutral.log').read_bytes()
          require(len(raw)<65536 and b'ORIGINAL_SANDBOX_NEUTRAL_PASS' in raw,'neutral evidence')
          # Original historical dynamic-loader dependency inspection; no application entrypoint.
          with (p/'work'/'loader.log').open('xb') as log:
              subprocess.run(args+['--','/lib64/ld-linux-x86-64.so.2','--list','/inputs/fm1-live'],stdout=log,stderr=subprocess.STDOUT,timeout=20,check=True)
          require((p/'work'/'loader.log').stat().st_size<65536,'dependency log')
          print('JOINT_NEUTRAL_PASS',json.dumps({'cpu_max':read('cpu.max'),'memory_max':read('memory.max'),'swap_max':read('memory.swap.max'),'pids_max':read('pids.max'),'bounded_bytes':v.f_blocks*v.f_frsize,'bounded_inodes':v.f_files,'network_readonly_fixture':'PASS','loader_list_only':'PASS','firmware_executed':False},sort_keys=True),flush=True)
          # One owner-admitted public event-free LCD boot, only after every gate above.
          import lab_contract, lab_dispatch
          original=lab_native.sandbox
          def sandbox_with_verified_usr(work,mounts):
              command=original(work,mounts)
              offset=command.index('--ro-bind')
              require(command[offset+1:offset+3]==['/usr','/usr'],'original mount shape')
              require(os.statvfs(usr).f_flag & os.ST_RDONLY,'frozen userspace')
              command[offset+1]=str(usr)
              return command
          lab_native.sandbox=sandbox_with_verified_usr
          request=lab_contract.example('native-felucca-184')
          require(request['duration_ms']==2800 and request['events']==[] and request['capabilities']==['lcd.ppm'] and request['mode']=='FULL_SYSTEM','specific approved public request')
          plan=lab_contract.plan(request)
          with (p/'work'/'single-attempt').open('x') as marker:
              marker.write(plan['request_sha256'])
          print('PILOT_ATTEMPT_STARTED',plan['request_sha256'],flush=True)
          result=lab_dispatch.dispatch(request,p/'work'/'pilot',p/'inputs'/'fm1-live',p/'inputs'/'input.fwsc',trusted_lab=True)
          require(result['status']=='CAPTURE_VERIFIED','native shot result '+str(result.get('reason','unknown')))
          verified=lab_dispatch.verify_receipt(p/'work'/'pilot',request)
          require(result==verified and verified['capabilities']['lcd.ppm']['status']=='CAPTURE_VERIFIED','original receipt verification')
          print('PILOT_CAPTURE_VERIFIED',json.dumps({'request_sha256':plan['request_sha256'],'status':result['status'],'lcd':result['capabilities']['lcd.ppm'],'firmware_executed':True},sort_keys=True),flush=True)
          PY
          sudo chmod 0444 "$root/code/"*.py "$root/inputs/input.fwsc" "$root/inputs/engine.tar.gz"
          sudo chmod 0555 "$root/code" "$root/inputs" "$root/inputs/fm1-live"
          pin_before="$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          py="$(find /opt/hostedtoolcache/Python -path '*/3.12.*/x64/bin/python3' -print | sort -V | tail -1)"
          test -x "$py"
          "$py" -B -c 'import hashlib; assert hasattr(hashlib,"file_digest")'
          rc=0
          timeout 75s sudo systemd-run --unit="$unit" --wait --pipe --collect --service-type=exec \
            --property=User=nobody --property=Group=nogroup --property=NoNewPrivileges=yes \
            --property=ProtectSystem=strict --property=ProtectHome=yes --property=PrivateDevices=yes \
            --property=PrivateNetwork=yes --property=ProtectControlGroups=yes \
            --property="ReadWritePaths=$root/work" \
            --property=CPUQuota=100% --property=MemoryMax=1G --property=MemorySwapMax=0 --property=TasksMax=64 \
            --property='TemporaryFileSystem=/tmp:rw,size=8388608,nr_inodes=128,mode=1777' \
            --property=RuntimeMaxSec=60s --property=TimeoutStopSec=3s --property=KillMode=control-group \
            "$py" -B "$root/code/joint.py" "$root" "$usrroot/base/usr" 2>&1 | sudo tee "$root/return/joint-status.log" >/dev/null || rc=$?
          sudo tail -n 25 "$root/return/joint-status.log"
          if [ "$rc" -ne 0 ]; then
            sudo tail -c 8192 "$root/work/neutral.log" 2>/dev/null || true
            sudo tail -c 8192 "$root/work/loader.log" 2>/dev/null || true
            exit "$rc"
          fi
          test "$pin_before" = "$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          group="/sys/fs/cgroup/system.slice/$unit"
          if [ -e "$group/cgroup.events" ]; then grep -qx 'populated 0' "$group/cgroup.events"; fi
          sudo grep -q '^JOINT_NEUTRAL_PASS ' "$root/return/joint-status.log"
          sudo grep -q '^PILOT_CAPTURE_VERIFIED ' "$root/return/joint-status.log"
          sudo python3 - "$root" "$GITHUB_RUN_ID" "$GITHUB_SHA" <<'PY'
          import base64, hashlib, json, pathlib, sys, zipfile
          p=pathlib.Path(sys.argv[1])
          base=p/'work'/'pilot'
          def require(x,label):
              if not x: raise RuntimeError(label)
          def h(data): return hashlib.sha256(data).hexdigest()
          request=(base/'request.json').read_bytes()
          receipt=(base/'receipt.json').read_bytes()
          r=json.loads(receipt); q=json.loads(request)
          canonical=json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
          require(q['events']==[] and q['capabilities']==['lcd.ppm'] and q['duration_ms']==2800,'scope')
          require(r['status']=='CAPTURE_VERIFIED' and r['request_sha256']==h(canonical),'receipt')
          require(r['engine_sha256']=='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6' and r['subject_sha256']=='fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe','input pins')
          lcdpath=base/'run'/'work'/'lcd.ppm'
          require(lcdpath.is_file() and not lcdpath.is_symlink() and lcdpath.resolve().is_relative_to((base/'run').resolve()),'LCD path')
          lcd=lcdpath.read_bytes()
          cap=r['capabilities']['lcd.ppm']; require(cap['status']=='CAPTURE_VERIFIED' and cap['artifact']['sha256']==h(lcd) and cap['artifact']['bytes']==len(lcd),'LCD receipt')
          require(len(lcd)==172815 and lcd.startswith(b'P6\n240 240\n255\n'),'LCD P6 240x240')
          contents={'request.json':request,'receipt.json':receipt,'lcd.ppm':lcd}
          manifest={'schema':'fm1.dotjav.public.pilot/v1','classification':'PUBLIC_EVENT_FREE_LCD_ONLY','operator_scope':'DOTJAV_OWNER_AUTHORIZED_ONE_OFF','admission_comment':8073232405,'run_id':sys.argv[2],'commit':sys.argv[3],'request_sha256':h(canonical),'receipt_sha256':h(receipt),'firmware_executed':True,'files':{n:{'bytes':len(b),'sha256':h(b)} for n,b in contents.items()}}
          out=p/'return'/'felucca-public-lcd.zip'
          with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
              for n,b in contents.items(): z.writestr(n,b)
              z.writestr('manifest.json',json.dumps(manifest,sort_keys=True,separators=(',',':')))
          with zipfile.ZipFile(out) as z:
              require(z.testzip() is None and set(z.namelist())==set(contents)|{'manifest.json'},'ZIP CRC')
              require(all(z.read(n)==b for n,b in contents.items()),'ZIP readback')
          raw=out.read_bytes()
          require(len(raw)<=262144,'return bound')
          print('PILOT_PUBLIC_EXPORT',json.dumps({'bytes':len(raw),'sha256':h(raw),'lcd_sha256':h(lcd),'receipt_sha256':h(receipt)},sort_keys=True))
          encoded=base64.b64encode(raw).decode('ascii')
          chunks=[encoded[i:i+2048] for i in range(0,len(encoded),2048)]
          for i,chunk in enumerate(chunks): print('PILOT_RETURN_CHUNK',i,len(chunks),chunk)
          PY
          echo 'PUBLIC_PILOT_ONE_ATTEMPT_CAPTURE_VERIFIED'
#L203-L263), las llamadas previstas para cada name en orden A y B serían las siguientes. El manifiesto m tendría que estar fijado y montado RO. El fragmento no implementa H01–H06 ni el exportador.

```python
case = m["cases"][name]
q = case["request"]
require(lab_contract.plan(q)["request_sha256"] == case["request_sha256"], "pin")
root = p / "work" / name
result = lab_dispatch.dispatch(q, root, p/"inputs"/"fm1-live", p/"inputs"/"input.fwsc", trusted_lab=True)
require(result["status"] == "CAPTURE_VERIFIED", "capture")
require(result == lab_dispatch.verify_receipt(root, q), "receipt")
```

## 4. Compatibilidad con GHA R1 y condiciones de parada

[Controles históricos](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8073093210) · [admisión consumida](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8073232405) · [perfil R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8073575968). Estado de diseño, sin nuevo PASS operativo.

- **H01.** Misma VM Ubuntu 22.04, receta congelada de 158 paquetes y 5661 entradas, imagen y fuentes de P01.json. Verificar bytes y hashes antes y después. Detener por deriva.
- **H02–H03.** Conservar [supervisor](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/cf7d4b682255e3855c18d14c7a2b6c2874e19190/name: FM1 DOTJAV Felucca public single boot pilot
on:
  push:
    branches: [test/dotjav-gha-public-felucca-pilot-001-final]
    paths: ['.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml']
permissions: {}
concurrency:
  group: fm1-dotjav-public-felucca-pilot-001-final
  cancel-in-progress: false
jobs:
  provision:
    if: github.run_attempt == 1
    runs-on: ubuntu-22.04
    timeout-minutes: 10
    steps:
      - name: Validate admission gates in this VM and execute one public LCD boot
        shell: bash
        run: |
          set -euo pipefail
          test "$GITHUB_REPOSITORY" = 'josxtm/FM1-USB-MULTIBOOT-'
          test "$GITHUB_REF" = 'refs/heads/test/dotjav-gha-public-felucca-pilot-001-final'
          test "$GITHUB_ACTOR" = 'javiermansoloredo'
          test "$GITHUB_ACTOR_ID" = '365654905'
          test "$GITHUB_EVENT_NAME" = push
          test "$GITHUB_RUN_ATTEMPT" = 1
          python3 - <<'PY'
          import json, os, re, urllib.request
          e=json.load(open(os.environ['GITHUB_EVENT_PATH']))
          before,after=e['before'],e['after']
          if not (e['ref']==os.environ['GITHUB_REF'] and after==os.environ['GITHUB_SHA'] and not e.get('forced') and not e.get('deleted') and all(re.fullmatch(r'[0-9a-f]{40}',x) and x!='0'*40 for x in (before,after))):
              raise SystemExit('admission trigger')
          url='https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-/compare/'+before+'...'+after
          with urllib.request.urlopen(url,timeout=20) as f:
              result=json.loads(f.read(2097153))
          files=result['files']
          if not (result['status']=='ahead' and result['ahead_by']==1 and len(files)==1 and files[0]['status']=='added' and files[0]['filename']=='.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml'):
              raise SystemExit('one distinct approved pilot file required')
          print('PILOT_OWNER_ADMISSION_8073232405_TRIGGER_PASS')
          PY
          test "$(uname -m)" = x86_64
          test "$(id -u)" -ne 0
          test -f /sys/fs/cgroup/cgroup.controllers
          test "$(ps -p 1 -o comm=)" = systemd
          sudo apt-get update -qq
          sudo apt-get install -y --no-install-recommends bubblewrap
          /usr/bin/bwrap --version
          root="$(sudo mktemp -d /run/fm1-v2-work.XXXXXX)"
          usrroot="$(sudo mktemp -d /run/fm1-v2-userspace.XXXXXX)"
          cname="fm1-dj-usr-v2-${GITHUB_RUN_ID}"
          basec="${cname}-base"
          unit="fm1-dj-final-joint-${GITHUB_RUN_ID}.service"
          mounted=0
          usr_mounted=0
          cleanup() {
            sudo systemctl stop "$unit" >/dev/null 2>&1 || true
            docker rm -f "$cname" "$basec" >/dev/null 2>&1 || true
            if [ "$usr_mounted" -eq 1 ]; then sudo umount "$usrroot"; fi
            if [ "$mounted" -eq 1 ]; then sudo umount "$root"; fi
            sudo rmdir "$usrroot" "$root"
          }
          trap cleanup EXIT
          sudo mount -t tmpfs -o size=134217728,nr_inodes=1024,nosuid,nodev,mode=0755 tmpfs "$root"
          mounted=1
          sudo mount -t tmpfs -o size=805306368,nr_inodes=65536,nosuid,nodev,mode=0755 tmpfs "$usrroot"
          usr_mounted=1
          sudo install -d -m 0755 "$usrroot/base"
          sudo install -d -m 0700 "$root/logs"
          image='ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391'
          timeout 90s docker pull --platform linux/amd64 "$image" 2>&1 | sudo tee "$root/logs/pull.log" >/dev/null
          docker create --name "$basec" --platform linux/amd64 --read-only "$image" /bin/true >/dev/null
          timeout 60s docker export "$basec" | sudo tar -xf - -C "$usrroot/base" --no-same-owner
          docker rm "$basec" >/dev/null
          sudo install -d -m 0755 "$usrroot/base/dev"
          for n in null zero random urandom; do
            test ! -e "$usrroot/base/dev/$n"
            sudo touch "$usrroot/base/dev/$n"
          done
          # Whole writable staging root is bounded and separate from the read-only outer container.
          # Only four standard virtual kernel devices are available in the staging chroot.
          rc=0
          timeout 180s docker run -i --name "$cname" --platform linux/amd64 --read-only \
            --memory=1g --memory-swap=1g --pids-limit=64 --cpus=1 --log-driver none \
            --mount "type=bind,src=$usrroot/base,dst=/mnt/fmroot" \
            --mount type=bind,src=/dev/null,dst=/mnt/fmroot/dev/null \
            --mount type=bind,src=/dev/zero,dst=/mnt/fmroot/dev/zero,readonly \
            --mount type=bind,src=/dev/random,dst=/mnt/fmroot/dev/random,readonly \
            --mount type=bind,src=/dev/urandom,dst=/mnt/fmroot/dev/urandom,readonly \
            --tmpfs /tmp:rw,size=8388608,nr_inodes=1024,mode=1777 \
            --tmpfs /run:rw,size=8388608,nr_inodes=1024 \
            "$image" /bin/bash -se 2>&1 <<'SH' | sudo tee "$root/logs/provision.log" >/dev/null || rc=$?
          set -euo pipefail
          dest=/mnt/fmroot
          test -d "$dest/usr" && test -d "$dest/var/lib/dpkg"
          test "$(stat -c '%F' "$dest/dev/null")" = 'character special file'
          test ! -e "$dest/dev/snd" && test ! -e "$dest/dev/bus/usb"
          cp --remove-destination /etc/resolv.conf "$dest/etc/resolv.conf"
          if [ ! -x "$dest/usr/sbin/policy-rc.d" ]; then
            printf '#!/bin/sh\nexit 101\n' > "$dest/usr/sbin/policy-rc.d"
            chmod 0755 "$dest/usr/sbin/policy-rc.d"
          fi
          chroot "$dest" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C DEBIAN_FRONTEND=noninteractive /bin/bash -ec '
            apt-get update -qq
            apt-get install -y --no-install-recommends iproute2=6.1.0-1ubuntu6.4
            test "$(dpkg-query -W -f="\${Version}" iproute2)" = "6.1.0-1ubuntu6.4"
            echo FIXED_IPROUTE2_PASS
            apt-get install -y --no-install-recommends python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1
            dpkg --audit > /var/lib/fm1-dpkg-audit.txt
            test ! -s /var/lib/fm1-dpkg-audit.txt
            dpkg-query -W -f="\${binary:Package}\t\${Version}\t\${Architecture}\n" | LC_ALL=C sort > /var/lib/fm1-package-inventory.tsv
            apt-get clean
            echo FULL_DEPENDENCIES_PASS
          '
          SH
          # Exact causal output, if any, remains bounded; no alternate retry.
          if [ "$rc" -ne 0 ]; then
            sudo grep -Ein -C 5 'dpkg: error|read-only file|unable to|no space left|not permitted|sub-process|cannot |failed|FIXED_IPROUTE2_PASS' "$root/logs/provision.log" | tail -n 100 || true
            sudo tail -n 20 "$root/logs/provision.log"
            exit "$rc"
          fi
          sudo grep -qx FIXED_IPROUTE2_PASS "$root/logs/provision.log"
          sudo grep -qx FULL_DEPENDENCIES_PASS "$root/logs/provision.log"
          docker rm "$cname" >/dev/null
          # Staging is no longer writable after the custodian completes installation.
          sudo mount -o remount,ro,nosuid,nodev "$usrroot"
          sudo python3 - "$usrroot/base" "$root/logs" <<'PY'
          import hashlib, json, os, pathlib, stat, sys
          base=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          def digest(path):
              h=hashlib.sha256()
              with path.open('rb') as f:
                  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
              return h.hexdigest()
          require(os.statvfs(base).f_flag & os.ST_RDONLY,'frozen stage')
          require((base/'var/lib/fm1-dpkg-audit.txt').stat().st_size==0,'dpkg audit')
          pkg=base/'var/lib/fm1-package-inventory.tsv'
          packages=pkg.read_text().splitlines()
          inventory={}
          for line in packages:
              name,version,arch=line.split('\t')
              require(bool(name and version and arch),'inventory fields')
              inventory[name.split(':')[0]]=version
          deps='python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1'.split()
          require(all(n in inventory for n in deps) and inventory['iproute2']=='6.1.0-1ubuntu6.4','all packages')
          usr=base/'usr'
          def manifest():
              rows=[]
              counts={'regular':0,'symlink':0,'directory':0,'regular_bytes':0}
              for root,dirs,files in os.walk(usr,followlinks=False):
                  for n in sorted(dirs+files):
                      p=pathlib.Path(root)/n; st=p.lstat()
                      e={'path':p.relative_to(usr).as_posix(),'mode':stat.S_IMODE(st.st_mode),'uid':st.st_uid,'gid':st.st_gid}
                      if p.is_symlink(): e.update(type='symlink',target=os.readlink(p)); counts['symlink']+=1
                      elif stat.S_ISREG(st.st_mode):
                          e.update(type='regular',bytes=st.st_size,sha256=digest(p)); counts['regular']+=1; counts['regular_bytes']+=st.st_size
                      elif stat.S_ISDIR(st.st_mode): e.update(type='directory'); counts['directory']+=1
                      else: raise RuntimeError('unexpected userspace member')
                      rows.append(e)
              raw=b''.join((json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode() for x in sorted(rows,key=lambda x:x['path']))
              return raw,counts
          raw,counts=manifest()
          require(len(raw)<=32*1024*1024,'manifest size')
          (out/'usr-manifest.jsonl').write_bytes(raw)
          reread,again=manifest()
          require(raw==reread and counts==again,'independent reread parity')
          require(digest(pkg)=='6843fa3298e3484924cf6d88cfc71f063677b6c0ac37b5b0bf1dbcd063c1db6d','accepted package inventory drift')
          require(hashlib.sha256(raw).hexdigest()=='cb2c0fa5db5c6b7977d05ded373b15e5946bedd0f8d2862cc2fb75db252e1d50','accepted userspace manifest drift')
          print('FIXED_IPROUTE2_PASS')
          print('FULL_DEPENDENCIES_PASS',json.dumps({n:inventory[n] for n in deps},sort_keys=True))
          print('PACKAGE_INVENTORY_SHA256',digest(pkg),'rows',len(packages),'bytes',pkg.stat().st_size)
          for line in packages: print('PACKAGE',line)
          print('USR_MANIFEST_SHA256',hashlib.sha256(raw).hexdigest(),'bytes',len(raw),json.dumps(counts,sort_keys=True))
          print('READ_ONLY_INTEGRITY_PASS',json.dumps({'rootfs_bytes':os.statvfs(base).f_blocks*os.statvfs(base).f_frsize,'rootfs_inodes':os.statvfs(base).f_files,'firmware_executed':False,'engine_downloaded':False},sort_keys=True))
          PY
          sudo install -d -m 0755 "$root/code" "$root/inputs"
          sudo install -d -o nobody -g nogroup -m 0700 "$root/work"
          sudo install -d -m 0700 "$root/return"
          fetch() {
            sudo curl --fail --silent --show-error --location --max-time 40 --max-filesize "$2" --proto '=https' --proto-redir '=https' "$1" -o "$3"
            test "$(sudo stat -c '%s' "$3")" = "$2"
            printf '%s  %s\n' "$4" "$3" | sudo sha256sum -c -
          }
          base='https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless'
          fetch "$base/lab_contract.py" 8833 "$root/code/lab_contract.py" c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15
          fetch "$base/lab_native.py" 5528 "$root/code/lab_native.py" 724fd5064847a34db6af4ceba218a8624a03637f5c00a02fbc1567689d9952fb
          fetch "$base/netguard.py" 3944 "$root/code/netguard.py" 15aca258b792d0a6cb024bf6b249c9fdeeb2b089274ba2395bfe750f4490deb5
          fetch "$base/lab_dispatch.py" 14879 "$root/code/lab_dispatch.py" ccf670c48f2588685a5e7c178ed63f1aedb06e46f8f5a93443734ebc2812e77e
          fetch "$base/pcm_capture.py" 3028 "$root/code/pcm_capture.py" 566d5cb625ed3b2065c4ad3a63817a11e5c61ebf39e2a38a3590d67fd4a012fd
          fetch "$base/verify_pcm24.py" 9951 "$root/code/verify_pcm24.py" 900f596a57e2e5b8a81b51eeb57d6d548541dd28fd13fecff5480318fdf208e0
          fetch 'https://github.com/joakimeriksson/fm1-emu/releases/download/v0.6.0/fm1-emu-0.6.0-linux-x86_64.tar.gz' 3039602 "$root/inputs/engine.tar.gz" 68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0
          fetch 'https://github.com/hugelton/Felucca/releases/download/v1.8.4/felucca-1.8.4.fwsc' 610286 "$root/inputs/input.fwsc" fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe
          sudo python3 - "$root" <<'PY'
          import hashlib, pathlib, sys, tarfile
          root=pathlib.Path(sys.argv[1])
          with tarfile.open(root/'inputs/engine.tar.gz','r:gz') as t:
              m=t.getmember('fm1-emu-0.6.0-linux-x86_64/fm1-live')
              if not m.isfile() or not 0<m.size<16000000: raise SystemExit('engine member')
              data=t.extractfile(m).read()
          if hashlib.sha256(data).hexdigest()!='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6': raise SystemExit('engine pin')
          (root/'inputs/fm1-live').write_bytes(data)
          PY
          sudo tee "$root/code/joint.py" >/dev/null <<'PY'
          import hashlib, json, os, pathlib, subprocess, sys
          import lab_native, netguard
          p=pathlib.Path(sys.argv[1])
          usr=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          require(os.geteuid()!=0,'UID')
          for path in (p/'code',p/'inputs',p/'code/lab_native.py',p/'inputs/fm1-live',p/'inputs/input.fwsc'):
              require(path.stat().st_uid==0 and not os.access(path,os.W_OK),'protected roots')
          cg=pathlib.Path('/sys/fs/cgroup'+pathlib.Path('/proc/self/cgroup').read_text().strip().split('::',1)[1])
          def read(n): return (cg/n).read_text().strip()
          require(read('memory.max')=='1073741824' and read('memory.swap.max')=='0' and read('pids.max')=='64','cgroup')
          cpu=[int(a) for a in read('cpu.max').split()]
          require(cpu[0]==cpu[1],'CPU')
          v=os.statvfs(p)
          require(v.f_blocks*v.f_frsize==134217728 and v.f_files<=1024,'staging/output bounds')
          mountmap={'/code/'+n:p/'code'/n for n in ('lab_contract.py','lab_native.py','netguard.py')}
          mountmap.update({'/inputs/fm1-live':p/'inputs/fm1-live','/inputs/input.fwsc':p/'inputs/input.fwsc'})
          payload='''import hashlib, json, os, pathlib, sys
          sys.path.insert(0,"/code")
          from netguard import worker_probe
          def require(x,n):
              if not x: raise RuntimeError(n)
          probe=worker_probe(sys.argv[1])
          for path in ("/inputs/fm1-live","/inputs/input.fwsc","/code/lab_native.py"):
              require(os.statvfs(path).f_flag & os.ST_RDONLY,"read-only")
          require(not pathlib.Path("/dev/snd").exists() and not pathlib.Path("/dev/bus/usb").exists(),"devices")
          require(hashlib.file_digest(open("/inputs/fm1-live","rb"),"sha256").hexdigest()=="dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6","engine")
          require(hashlib.file_digest(open("/inputs/input.fwsc","rb"),"sha256").hexdigest()=="fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe","fw")
          print("ORIGINAL_SANDBOX_NEUTRAL_PASS",json.dumps({"interfaces":probe["interfaces"],"main_routes":probe["main_routes"],"external_route":probe["external_route"],"loopback":probe["loopback"],"firmware_executed":False}))
          '''
          args=lab_native.sandbox(p/'work',mountmap)
          # Exact read-only userspace substitution from the admitted historical public E06 recipe.
          pos=args.index('--ro-bind')
          require(args[pos+1:pos+3]==['/usr','/usr'],'original mount shape')
          require(not os.access(usr,os.W_OK) and usr.stat().st_uid==0,'protected userspace')
          uv=os.statvfs(usr)
          require(uv.f_blocks*uv.f_frsize==805306368 and uv.f_files<=65536,'userspace staging bounds')
          args[pos+1]=str(usr)
          # Only the original sandbox and innocuous Python are invoked, never worker/native_shot.
          with (p/'work'/'neutral.log').open('xb') as log:
              subprocess.run(args+['--','/usr/bin/python3','-B','-c',payload,netguard.namespace()],stdout=log,stderr=subprocess.STDOUT,timeout=30,check=True)
          raw=(p/'work'/'neutral.log').read_bytes()
          require(len(raw)<65536 and b'ORIGINAL_SANDBOX_NEUTRAL_PASS' in raw,'neutral evidence')
          # Original historical dynamic-loader dependency inspection; no application entrypoint.
          with (p/'work'/'loader.log').open('xb') as log:
              subprocess.run(args+['--','/lib64/ld-linux-x86-64.so.2','--list','/inputs/fm1-live'],stdout=log,stderr=subprocess.STDOUT,timeout=20,check=True)
          require((p/'work'/'loader.log').stat().st_size<65536,'dependency log')
          print('JOINT_NEUTRAL_PASS',json.dumps({'cpu_max':read('cpu.max'),'memory_max':read('memory.max'),'swap_max':read('memory.swap.max'),'pids_max':read('pids.max'),'bounded_bytes':v.f_blocks*v.f_frsize,'bounded_inodes':v.f_files,'network_readonly_fixture':'PASS','loader_list_only':'PASS','firmware_executed':False},sort_keys=True),flush=True)
          # One owner-admitted public event-free LCD boot, only after every gate above.
          import lab_contract, lab_dispatch
          original=lab_native.sandbox
          def sandbox_with_verified_usr(work,mounts):
              command=original(work,mounts)
              offset=command.index('--ro-bind')
              require(command[offset+1:offset+3]==['/usr','/usr'],'original mount shape')
              require(os.statvfs(usr).f_flag & os.ST_RDONLY,'frozen userspace')
              command[offset+1]=str(usr)
              return command
          lab_native.sandbox=sandbox_with_verified_usr
          request=lab_contract.example('native-felucca-184')
          require(request['duration_ms']==2800 and request['events']==[] and request['capabilities']==['lcd.ppm'] and request['mode']=='FULL_SYSTEM','specific approved public request')
          plan=lab_contract.plan(request)
          with (p/'work'/'single-attempt').open('x') as marker:
              marker.write(plan['request_sha256'])
          print('PILOT_ATTEMPT_STARTED',plan['request_sha256'],flush=True)
          result=lab_dispatch.dispatch(request,p/'work'/'pilot',p/'inputs'/'fm1-live',p/'inputs'/'input.fwsc',trusted_lab=True)
          require(result['status']=='CAPTURE_VERIFIED','native shot result '+str(result.get('reason','unknown')))
          verified=lab_dispatch.verify_receipt(p/'work'/'pilot',request)
          require(result==verified and verified['capabilities']['lcd.ppm']['status']=='CAPTURE_VERIFIED','original receipt verification')
          print('PILOT_CAPTURE_VERIFIED',json.dumps({'request_sha256':plan['request_sha256'],'status':result['status'],'lcd':result['capabilities']['lcd.ppm'],'firmware_executed':True},sort_keys=True),flush=True)
          PY
          sudo chmod 0444 "$root/code/"*.py "$root/inputs/input.fwsc" "$root/inputs/engine.tar.gz"
          sudo chmod 0555 "$root/code" "$root/inputs" "$root/inputs/fm1-live"
          pin_before="$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          py="$(find /opt/hostedtoolcache/Python -path '*/3.12.*/x64/bin/python3' -print | sort -V | tail -1)"
          test -x "$py"
          "$py" -B -c 'import hashlib; assert hasattr(hashlib,"file_digest")'
          rc=0
          timeout 75s sudo systemd-run --unit="$unit" --wait --pipe --collect --service-type=exec \
            --property=User=nobody --property=Group=nogroup --property=NoNewPrivileges=yes \
            --property=ProtectSystem=strict --property=ProtectHome=yes --property=PrivateDevices=yes \
            --property=PrivateNetwork=yes --property=ProtectControlGroups=yes \
            --property="ReadWritePaths=$root/work" \
            --property=CPUQuota=100% --property=MemoryMax=1G --property=MemorySwapMax=0 --property=TasksMax=64 \
            --property='TemporaryFileSystem=/tmp:rw,size=8388608,nr_inodes=128,mode=1777' \
            --property=RuntimeMaxSec=60s --property=TimeoutStopSec=3s --property=KillMode=control-group \
            "$py" -B "$root/code/joint.py" "$root" "$usrroot/base/usr" 2>&1 | sudo tee "$root/return/joint-status.log" >/dev/null || rc=$?
          sudo tail -n 25 "$root/return/joint-status.log"
          if [ "$rc" -ne 0 ]; then
            sudo tail -c 8192 "$root/work/neutral.log" 2>/dev/null || true
            sudo tail -c 8192 "$root/work/loader.log" 2>/dev/null || true
            exit "$rc"
          fi
          test "$pin_before" = "$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          group="/sys/fs/cgroup/system.slice/$unit"
          if [ -e "$group/cgroup.events" ]; then grep -qx 'populated 0' "$group/cgroup.events"; fi
          sudo grep -q '^JOINT_NEUTRAL_PASS ' "$root/return/joint-status.log"
          sudo grep -q '^PILOT_CAPTURE_VERIFIED ' "$root/return/joint-status.log"
          sudo python3 - "$root" "$GITHUB_RUN_ID" "$GITHUB_SHA" <<'PY'
          import base64, hashlib, json, pathlib, sys, zipfile
          p=pathlib.Path(sys.argv[1])
          base=p/'work'/'pilot'
          def require(x,label):
              if not x: raise RuntimeError(label)
          def h(data): return hashlib.sha256(data).hexdigest()
          request=(base/'request.json').read_bytes()
          receipt=(base/'receipt.json').read_bytes()
          r=json.loads(receipt); q=json.loads(request)
          canonical=json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
          require(q['events']==[] and q['capabilities']==['lcd.ppm'] and q['duration_ms']==2800,'scope')
          require(r['status']=='CAPTURE_VERIFIED' and r['request_sha256']==h(canonical),'receipt')
          require(r['engine_sha256']=='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6' and r['subject_sha256']=='fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe','input pins')
          lcdpath=base/'run'/'work'/'lcd.ppm'
          require(lcdpath.is_file() and not lcdpath.is_symlink() and lcdpath.resolve().is_relative_to((base/'run').resolve()),'LCD path')
          lcd=lcdpath.read_bytes()
          cap=r['capabilities']['lcd.ppm']; require(cap['status']=='CAPTURE_VERIFIED' and cap['artifact']['sha256']==h(lcd) and cap['artifact']['bytes']==len(lcd),'LCD receipt')
          require(len(lcd)==172815 and lcd.startswith(b'P6\n240 240\n255\n'),'LCD P6 240x240')
          contents={'request.json':request,'receipt.json':receipt,'lcd.ppm':lcd}
          manifest={'schema':'fm1.dotjav.public.pilot/v1','classification':'PUBLIC_EVENT_FREE_LCD_ONLY','operator_scope':'DOTJAV_OWNER_AUTHORIZED_ONE_OFF','admission_comment':8073232405,'run_id':sys.argv[2],'commit':sys.argv[3],'request_sha256':h(canonical),'receipt_sha256':h(receipt),'firmware_executed':True,'files':{n:{'bytes':len(b),'sha256':h(b)} for n,b in contents.items()}}
          out=p/'return'/'felucca-public-lcd.zip'
          with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
              for n,b in contents.items(): z.writestr(n,b)
              z.writestr('manifest.json',json.dumps(manifest,sort_keys=True,separators=(',',':')))
          with zipfile.ZipFile(out) as z:
              require(z.testzip() is None and set(z.namelist())==set(contents)|{'manifest.json'},'ZIP CRC')
              require(all(z.read(n)==b for n,b in contents.items()),'ZIP readback')
          raw=out.read_bytes()
          require(len(raw)<=262144,'return bound')
          print('PILOT_PUBLIC_EXPORT',json.dumps({'bytes':len(raw),'sha256':h(raw),'lcd_sha256':h(lcd),'receipt_sha256':h(receipt)},sort_keys=True))
          encoded=base64.b64encode(raw).decode('ascii')
          chunks=[encoded[i:i+2048] for i in range(0,len(encoded),2048)]
          for i,chunk in enumerate(chunks): print('PILOT_RETURN_CHUNK',i,len(chunks),chunk)
          PY
          echo 'PUBLIC_PILOT_ONE_ATTEMPT_CAPTURE_VERIFIED'
#L283-L291) no root, servicio 60 s, parada 3 s, envolvente 75 s, grupo vacío al cierre. 1 CPU, 1 GiB RAM, swap 0, 64 tareas, staging 768 MiB/65536 inodos, trabajo y retorno 128 MiB/1024, tmp exterior 8 MiB/128. Cada proceso motor admite 30 s y el worker 45 s. Dos máximos no caben garantizados en 60 s con verificaciones. Aplicar plazo global, sin ampliación ni retry. No iniciar B si no queda margen suficiente para worker y cierre. Fallo de A detiene B.
- **Capacidad.** A tasa nominal, 3000 ms dan 529200 B PCM por toma. Dos crudos y dos WAV de cabecera mínima sumarían 2116888 B. Estimación sin logs, no una cota del worker. El límite de 64 MiB por fichero no garantiza el agregado. Vigilar cuota común, cerrar y descartar al primer exceso.
- **H04.** Preservar sandbox, guardia de red, loader, sólo loopback sin rutas externas, entradas RO, sin dispositivos físicos, directorios A/B nuevos disjuntos y sin compartir estado. Sin persistencia, secretos ni servicios adicionales.
- **H05 · BLOQUEO.** El [guard original](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/cf7d4b682255e3855c18d14c7a2b6c2874e19190/name: FM1 DOTJAV Felucca public single boot pilot
on:
  push:
    branches: [test/dotjav-gha-public-felucca-pilot-001-final]
    paths: ['.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml']
permissions: {}
concurrency:
  group: fm1-dotjav-public-felucca-pilot-001-final
  cancel-in-progress: false
jobs:
  provision:
    if: github.run_attempt == 1
    runs-on: ubuntu-22.04
    timeout-minutes: 10
    steps:
      - name: Validate admission gates in this VM and execute one public LCD boot
        shell: bash
        run: |
          set -euo pipefail
          test "$GITHUB_REPOSITORY" = 'josxtm/FM1-USB-MULTIBOOT-'
          test "$GITHUB_REF" = 'refs/heads/test/dotjav-gha-public-felucca-pilot-001-final'
          test "$GITHUB_ACTOR" = 'javiermansoloredo'
          test "$GITHUB_ACTOR_ID" = '365654905'
          test "$GITHUB_EVENT_NAME" = push
          test "$GITHUB_RUN_ATTEMPT" = 1
          python3 - <<'PY'
          import json, os, re, urllib.request
          e=json.load(open(os.environ['GITHUB_EVENT_PATH']))
          before,after=e['before'],e['after']
          if not (e['ref']==os.environ['GITHUB_REF'] and after==os.environ['GITHUB_SHA'] and not e.get('forced') and not e.get('deleted') and all(re.fullmatch(r'[0-9a-f]{40}',x) and x!='0'*40 for x in (before,after))):
              raise SystemExit('admission trigger')
          url='https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-/compare/'+before+'...'+after
          with urllib.request.urlopen(url,timeout=20) as f:
              result=json.loads(f.read(2097153))
          files=result['files']
          if not (result['status']=='ahead' and result['ahead_by']==1 and len(files)==1 and files[0]['status']=='added' and files[0]['filename']=='.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml'):
              raise SystemExit('one distinct approved pilot file required')
          print('PILOT_OWNER_ADMISSION_8073232405_TRIGGER_PASS')
          PY
          test "$(uname -m)" = x86_64
          test "$(id -u)" -ne 0
          test -f /sys/fs/cgroup/cgroup.controllers
          test "$(ps -p 1 -o comm=)" = systemd
          sudo apt-get update -qq
          sudo apt-get install -y --no-install-recommends bubblewrap
          /usr/bin/bwrap --version
          root="$(sudo mktemp -d /run/fm1-v2-work.XXXXXX)"
          usrroot="$(sudo mktemp -d /run/fm1-v2-userspace.XXXXXX)"
          cname="fm1-dj-usr-v2-${GITHUB_RUN_ID}"
          basec="${cname}-base"
          unit="fm1-dj-final-joint-${GITHUB_RUN_ID}.service"
          mounted=0
          usr_mounted=0
          cleanup() {
            sudo systemctl stop "$unit" >/dev/null 2>&1 || true
            docker rm -f "$cname" "$basec" >/dev/null 2>&1 || true
            if [ "$usr_mounted" -eq 1 ]; then sudo umount "$usrroot"; fi
            if [ "$mounted" -eq 1 ]; then sudo umount "$root"; fi
            sudo rmdir "$usrroot" "$root"
          }
          trap cleanup EXIT
          sudo mount -t tmpfs -o size=134217728,nr_inodes=1024,nosuid,nodev,mode=0755 tmpfs "$root"
          mounted=1
          sudo mount -t tmpfs -o size=805306368,nr_inodes=65536,nosuid,nodev,mode=0755 tmpfs "$usrroot"
          usr_mounted=1
          sudo install -d -m 0755 "$usrroot/base"
          sudo install -d -m 0700 "$root/logs"
          image='ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391'
          timeout 90s docker pull --platform linux/amd64 "$image" 2>&1 | sudo tee "$root/logs/pull.log" >/dev/null
          docker create --name "$basec" --platform linux/amd64 --read-only "$image" /bin/true >/dev/null
          timeout 60s docker export "$basec" | sudo tar -xf - -C "$usrroot/base" --no-same-owner
          docker rm "$basec" >/dev/null
          sudo install -d -m 0755 "$usrroot/base/dev"
          for n in null zero random urandom; do
            test ! -e "$usrroot/base/dev/$n"
            sudo touch "$usrroot/base/dev/$n"
          done
          # Whole writable staging root is bounded and separate from the read-only outer container.
          # Only four standard virtual kernel devices are available in the staging chroot.
          rc=0
          timeout 180s docker run -i --name "$cname" --platform linux/amd64 --read-only \
            --memory=1g --memory-swap=1g --pids-limit=64 --cpus=1 --log-driver none \
            --mount "type=bind,src=$usrroot/base,dst=/mnt/fmroot" \
            --mount type=bind,src=/dev/null,dst=/mnt/fmroot/dev/null \
            --mount type=bind,src=/dev/zero,dst=/mnt/fmroot/dev/zero,readonly \
            --mount type=bind,src=/dev/random,dst=/mnt/fmroot/dev/random,readonly \
            --mount type=bind,src=/dev/urandom,dst=/mnt/fmroot/dev/urandom,readonly \
            --tmpfs /tmp:rw,size=8388608,nr_inodes=1024,mode=1777 \
            --tmpfs /run:rw,size=8388608,nr_inodes=1024 \
            "$image" /bin/bash -se 2>&1 <<'SH' | sudo tee "$root/logs/provision.log" >/dev/null || rc=$?
          set -euo pipefail
          dest=/mnt/fmroot
          test -d "$dest/usr" && test -d "$dest/var/lib/dpkg"
          test "$(stat -c '%F' "$dest/dev/null")" = 'character special file'
          test ! -e "$dest/dev/snd" && test ! -e "$dest/dev/bus/usb"
          cp --remove-destination /etc/resolv.conf "$dest/etc/resolv.conf"
          if [ ! -x "$dest/usr/sbin/policy-rc.d" ]; then
            printf '#!/bin/sh\nexit 101\n' > "$dest/usr/sbin/policy-rc.d"
            chmod 0755 "$dest/usr/sbin/policy-rc.d"
          fi
          chroot "$dest" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C DEBIAN_FRONTEND=noninteractive /bin/bash -ec '
            apt-get update -qq
            apt-get install -y --no-install-recommends iproute2=6.1.0-1ubuntu6.4
            test "$(dpkg-query -W -f="\${Version}" iproute2)" = "6.1.0-1ubuntu6.4"
            echo FIXED_IPROUTE2_PASS
            apt-get install -y --no-install-recommends python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1
            dpkg --audit > /var/lib/fm1-dpkg-audit.txt
            test ! -s /var/lib/fm1-dpkg-audit.txt
            dpkg-query -W -f="\${binary:Package}\t\${Version}\t\${Architecture}\n" | LC_ALL=C sort > /var/lib/fm1-package-inventory.tsv
            apt-get clean
            echo FULL_DEPENDENCIES_PASS
          '
          SH
          # Exact causal output, if any, remains bounded; no alternate retry.
          if [ "$rc" -ne 0 ]; then
            sudo grep -Ein -C 5 'dpkg: error|read-only file|unable to|no space left|not permitted|sub-process|cannot |failed|FIXED_IPROUTE2_PASS' "$root/logs/provision.log" | tail -n 100 || true
            sudo tail -n 20 "$root/logs/provision.log"
            exit "$rc"
          fi
          sudo grep -qx FIXED_IPROUTE2_PASS "$root/logs/provision.log"
          sudo grep -qx FULL_DEPENDENCIES_PASS "$root/logs/provision.log"
          docker rm "$cname" >/dev/null
          # Staging is no longer writable after the custodian completes installation.
          sudo mount -o remount,ro,nosuid,nodev "$usrroot"
          sudo python3 - "$usrroot/base" "$root/logs" <<'PY'
          import hashlib, json, os, pathlib, stat, sys
          base=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          def digest(path):
              h=hashlib.sha256()
              with path.open('rb') as f:
                  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
              return h.hexdigest()
          require(os.statvfs(base).f_flag & os.ST_RDONLY,'frozen stage')
          require((base/'var/lib/fm1-dpkg-audit.txt').stat().st_size==0,'dpkg audit')
          pkg=base/'var/lib/fm1-package-inventory.tsv'
          packages=pkg.read_text().splitlines()
          inventory={}
          for line in packages:
              name,version,arch=line.split('\t')
              require(bool(name and version and arch),'inventory fields')
              inventory[name.split(':')[0]]=version
          deps='python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1'.split()
          require(all(n in inventory for n in deps) and inventory['iproute2']=='6.1.0-1ubuntu6.4','all packages')
          usr=base/'usr'
          def manifest():
              rows=[]
              counts={'regular':0,'symlink':0,'directory':0,'regular_bytes':0}
              for root,dirs,files in os.walk(usr,followlinks=False):
                  for n in sorted(dirs+files):
                      p=pathlib.Path(root)/n; st=p.lstat()
                      e={'path':p.relative_to(usr).as_posix(),'mode':stat.S_IMODE(st.st_mode),'uid':st.st_uid,'gid':st.st_gid}
                      if p.is_symlink(): e.update(type='symlink',target=os.readlink(p)); counts['symlink']+=1
                      elif stat.S_ISREG(st.st_mode):
                          e.update(type='regular',bytes=st.st_size,sha256=digest(p)); counts['regular']+=1; counts['regular_bytes']+=st.st_size
                      elif stat.S_ISDIR(st.st_mode): e.update(type='directory'); counts['directory']+=1
                      else: raise RuntimeError('unexpected userspace member')
                      rows.append(e)
              raw=b''.join((json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode() for x in sorted(rows,key=lambda x:x['path']))
              return raw,counts
          raw,counts=manifest()
          require(len(raw)<=32*1024*1024,'manifest size')
          (out/'usr-manifest.jsonl').write_bytes(raw)
          reread,again=manifest()
          require(raw==reread and counts==again,'independent reread parity')
          require(digest(pkg)=='6843fa3298e3484924cf6d88cfc71f063677b6c0ac37b5b0bf1dbcd063c1db6d','accepted package inventory drift')
          require(hashlib.sha256(raw).hexdigest()=='cb2c0fa5db5c6b7977d05ded373b15e5946bedd0f8d2862cc2fb75db252e1d50','accepted userspace manifest drift')
          print('FIXED_IPROUTE2_PASS')
          print('FULL_DEPENDENCIES_PASS',json.dumps({n:inventory[n] for n in deps},sort_keys=True))
          print('PACKAGE_INVENTORY_SHA256',digest(pkg),'rows',len(packages),'bytes',pkg.stat().st_size)
          for line in packages: print('PACKAGE',line)
          print('USR_MANIFEST_SHA256',hashlib.sha256(raw).hexdigest(),'bytes',len(raw),json.dumps(counts,sort_keys=True))
          print('READ_ONLY_INTEGRITY_PASS',json.dumps({'rootfs_bytes':os.statvfs(base).f_blocks*os.statvfs(base).f_frsize,'rootfs_inodes':os.statvfs(base).f_files,'firmware_executed':False,'engine_downloaded':False},sort_keys=True))
          PY
          sudo install -d -m 0755 "$root/code" "$root/inputs"
          sudo install -d -o nobody -g nogroup -m 0700 "$root/work"
          sudo install -d -m 0700 "$root/return"
          fetch() {
            sudo curl --fail --silent --show-error --location --max-time 40 --max-filesize "$2" --proto '=https' --proto-redir '=https' "$1" -o "$3"
            test "$(sudo stat -c '%s' "$3")" = "$2"
            printf '%s  %s\n' "$4" "$3" | sudo sha256sum -c -
          }
          base='https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless'
          fetch "$base/lab_contract.py" 8833 "$root/code/lab_contract.py" c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15
          fetch "$base/lab_native.py" 5528 "$root/code/lab_native.py" 724fd5064847a34db6af4ceba218a8624a03637f5c00a02fbc1567689d9952fb
          fetch "$base/netguard.py" 3944 "$root/code/netguard.py" 15aca258b792d0a6cb024bf6b249c9fdeeb2b089274ba2395bfe750f4490deb5
          fetch "$base/lab_dispatch.py" 14879 "$root/code/lab_dispatch.py" ccf670c48f2588685a5e7c178ed63f1aedb06e46f8f5a93443734ebc2812e77e
          fetch "$base/pcm_capture.py" 3028 "$root/code/pcm_capture.py" 566d5cb625ed3b2065c4ad3a63817a11e5c61ebf39e2a38a3590d67fd4a012fd
          fetch "$base/verify_pcm24.py" 9951 "$root/code/verify_pcm24.py" 900f596a57e2e5b8a81b51eeb57d6d548541dd28fd13fecff5480318fdf208e0
          fetch 'https://github.com/joakimeriksson/fm1-emu/releases/download/v0.6.0/fm1-emu-0.6.0-linux-x86_64.tar.gz' 3039602 "$root/inputs/engine.tar.gz" 68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0
          fetch 'https://github.com/hugelton/Felucca/releases/download/v1.8.4/felucca-1.8.4.fwsc' 610286 "$root/inputs/input.fwsc" fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe
          sudo python3 - "$root" <<'PY'
          import hashlib, pathlib, sys, tarfile
          root=pathlib.Path(sys.argv[1])
          with tarfile.open(root/'inputs/engine.tar.gz','r:gz') as t:
              m=t.getmember('fm1-emu-0.6.0-linux-x86_64/fm1-live')
              if not m.isfile() or not 0<m.size<16000000: raise SystemExit('engine member')
              data=t.extractfile(m).read()
          if hashlib.sha256(data).hexdigest()!='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6': raise SystemExit('engine pin')
          (root/'inputs/fm1-live').write_bytes(data)
          PY
          sudo tee "$root/code/joint.py" >/dev/null <<'PY'
          import hashlib, json, os, pathlib, subprocess, sys
          import lab_native, netguard
          p=pathlib.Path(sys.argv[1])
          usr=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          require(os.geteuid()!=0,'UID')
          for path in (p/'code',p/'inputs',p/'code/lab_native.py',p/'inputs/fm1-live',p/'inputs/input.fwsc'):
              require(path.stat().st_uid==0 and not os.access(path,os.W_OK),'protected roots')
          cg=pathlib.Path('/sys/fs/cgroup'+pathlib.Path('/proc/self/cgroup').read_text().strip().split('::',1)[1])
          def read(n): return (cg/n).read_text().strip()
          require(read('memory.max')=='1073741824' and read('memory.swap.max')=='0' and read('pids.max')=='64','cgroup')
          cpu=[int(a) for a in read('cpu.max').split()]
          require(cpu[0]==cpu[1],'CPU')
          v=os.statvfs(p)
          require(v.f_blocks*v.f_frsize==134217728 and v.f_files<=1024,'staging/output bounds')
          mountmap={'/code/'+n:p/'code'/n for n in ('lab_contract.py','lab_native.py','netguard.py')}
          mountmap.update({'/inputs/fm1-live':p/'inputs/fm1-live','/inputs/input.fwsc':p/'inputs/input.fwsc'})
          payload='''import hashlib, json, os, pathlib, sys
          sys.path.insert(0,"/code")
          from netguard import worker_probe
          def require(x,n):
              if not x: raise RuntimeError(n)
          probe=worker_probe(sys.argv[1])
          for path in ("/inputs/fm1-live","/inputs/input.fwsc","/code/lab_native.py"):
              require(os.statvfs(path).f_flag & os.ST_RDONLY,"read-only")
          require(not pathlib.Path("/dev/snd").exists() and not pathlib.Path("/dev/bus/usb").exists(),"devices")
          require(hashlib.file_digest(open("/inputs/fm1-live","rb"),"sha256").hexdigest()=="dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6","engine")
          require(hashlib.file_digest(open("/inputs/input.fwsc","rb"),"sha256").hexdigest()=="fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe","fw")
          print("ORIGINAL_SANDBOX_NEUTRAL_PASS",json.dumps({"interfaces":probe["interfaces"],"main_routes":probe["main_routes"],"external_route":probe["external_route"],"loopback":probe["loopback"],"firmware_executed":False}))
          '''
          args=lab_native.sandbox(p/'work',mountmap)
          # Exact read-only userspace substitution from the admitted historical public E06 recipe.
          pos=args.index('--ro-bind')
          require(args[pos+1:pos+3]==['/usr','/usr'],'original mount shape')
          require(not os.access(usr,os.W_OK) and usr.stat().st_uid==0,'protected userspace')
          uv=os.statvfs(usr)
          require(uv.f_blocks*uv.f_frsize==805306368 and uv.f_files<=65536,'userspace staging bounds')
          args[pos+1]=str(usr)
          # Only the original sandbox and innocuous Python are invoked, never worker/native_shot.
          with (p/'work'/'neutral.log').open('xb') as log:
              subprocess.run(args+['--','/usr/bin/python3','-B','-c',payload,netguard.namespace()],stdout=log,stderr=subprocess.STDOUT,timeout=30,check=True)
          raw=(p/'work'/'neutral.log').read_bytes()
          require(len(raw)<65536 and b'ORIGINAL_SANDBOX_NEUTRAL_PASS' in raw,'neutral evidence')
          # Original historical dynamic-loader dependency inspection; no application entrypoint.
          with (p/'work'/'loader.log').open('xb') as log:
              subprocess.run(args+['--','/lib64/ld-linux-x86-64.so.2','--list','/inputs/fm1-live'],stdout=log,stderr=subprocess.STDOUT,timeout=20,check=True)
          require((p/'work'/'loader.log').stat().st_size<65536,'dependency log')
          print('JOINT_NEUTRAL_PASS',json.dumps({'cpu_max':read('cpu.max'),'memory_max':read('memory.max'),'swap_max':read('memory.swap.max'),'pids_max':read('pids.max'),'bounded_bytes':v.f_blocks*v.f_frsize,'bounded_inodes':v.f_files,'network_readonly_fixture':'PASS','loader_list_only':'PASS','firmware_executed':False},sort_keys=True),flush=True)
          # One owner-admitted public event-free LCD boot, only after every gate above.
          import lab_contract, lab_dispatch
          original=lab_native.sandbox
          def sandbox_with_verified_usr(work,mounts):
              command=original(work,mounts)
              offset=command.index('--ro-bind')
              require(command[offset+1:offset+3]==['/usr','/usr'],'original mount shape')
              require(os.statvfs(usr).f_flag & os.ST_RDONLY,'frozen userspace')
              command[offset+1]=str(usr)
              return command
          lab_native.sandbox=sandbox_with_verified_usr
          request=lab_contract.example('native-felucca-184')
          require(request['duration_ms']==2800 and request['events']==[] and request['capabilities']==['lcd.ppm'] and request['mode']=='FULL_SYSTEM','specific approved public request')
          plan=lab_contract.plan(request)
          with (p/'work'/'single-attempt').open('x') as marker:
              marker.write(plan['request_sha256'])
          print('PILOT_ATTEMPT_STARTED',plan['request_sha256'],flush=True)
          result=lab_dispatch.dispatch(request,p/'work'/'pilot',p/'inputs'/'fm1-live',p/'inputs'/'input.fwsc',trusted_lab=True)
          require(result['status']=='CAPTURE_VERIFIED','native shot result '+str(result.get('reason','unknown')))
          verified=lab_dispatch.verify_receipt(p/'work'/'pilot',request)
          require(result==verified and verified['capabilities']['lcd.ppm']['status']=='CAPTURE_VERIFIED','original receipt verification')
          print('PILOT_CAPTURE_VERIFIED',json.dumps({'request_sha256':plan['request_sha256'],'status':result['status'],'lcd':result['capabilities']['lcd.ppm'],'firmware_executed':True},sort_keys=True),flush=True)
          PY
          sudo chmod 0444 "$root/code/"*.py "$root/inputs/input.fwsc" "$root/inputs/engine.tar.gz"
          sudo chmod 0555 "$root/code" "$root/inputs" "$root/inputs/fm1-live"
          pin_before="$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          py="$(find /opt/hostedtoolcache/Python -path '*/3.12.*/x64/bin/python3' -print | sort -V | tail -1)"
          test -x "$py"
          "$py" -B -c 'import hashlib; assert hasattr(hashlib,"file_digest")'
          rc=0
          timeout 75s sudo systemd-run --unit="$unit" --wait --pipe --collect --service-type=exec \
            --property=User=nobody --property=Group=nogroup --property=NoNewPrivileges=yes \
            --property=ProtectSystem=strict --property=ProtectHome=yes --property=PrivateDevices=yes \
            --property=PrivateNetwork=yes --property=ProtectControlGroups=yes \
            --property="ReadWritePaths=$root/work" \
            --property=CPUQuota=100% --property=MemoryMax=1G --property=MemorySwapMax=0 --property=TasksMax=64 \
            --property='TemporaryFileSystem=/tmp:rw,size=8388608,nr_inodes=128,mode=1777' \
            --property=RuntimeMaxSec=60s --property=TimeoutStopSec=3s --property=KillMode=control-group \
            "$py" -B "$root/code/joint.py" "$root" "$usrroot/base/usr" 2>&1 | sudo tee "$root/return/joint-status.log" >/dev/null || rc=$?
          sudo tail -n 25 "$root/return/joint-status.log"
          if [ "$rc" -ne 0 ]; then
            sudo tail -c 8192 "$root/work/neutral.log" 2>/dev/null || true
            sudo tail -c 8192 "$root/work/loader.log" 2>/dev/null || true
            exit "$rc"
          fi
          test "$pin_before" = "$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          group="/sys/fs/cgroup/system.slice/$unit"
          if [ -e "$group/cgroup.events" ]; then grep -qx 'populated 0' "$group/cgroup.events"; fi
          sudo grep -q '^JOINT_NEUTRAL_PASS ' "$root/return/joint-status.log"
          sudo grep -q '^PILOT_CAPTURE_VERIFIED ' "$root/return/joint-status.log"
          sudo python3 - "$root" "$GITHUB_RUN_ID" "$GITHUB_SHA" <<'PY'
          import base64, hashlib, json, pathlib, sys, zipfile
          p=pathlib.Path(sys.argv[1])
          base=p/'work'/'pilot'
          def require(x,label):
              if not x: raise RuntimeError(label)
          def h(data): return hashlib.sha256(data).hexdigest()
          request=(base/'request.json').read_bytes()
          receipt=(base/'receipt.json').read_bytes()
          r=json.loads(receipt); q=json.loads(request)
          canonical=json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
          require(q['events']==[] and q['capabilities']==['lcd.ppm'] and q['duration_ms']==2800,'scope')
          require(r['status']=='CAPTURE_VERIFIED' and r['request_sha256']==h(canonical),'receipt')
          require(r['engine_sha256']=='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6' and r['subject_sha256']=='fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe','input pins')
          lcdpath=base/'run'/'work'/'lcd.ppm'
          require(lcdpath.is_file() and not lcdpath.is_symlink() and lcdpath.resolve().is_relative_to((base/'run').resolve()),'LCD path')
          lcd=lcdpath.read_bytes()
          cap=r['capabilities']['lcd.ppm']; require(cap['status']=='CAPTURE_VERIFIED' and cap['artifact']['sha256']==h(lcd) and cap['artifact']['bytes']==len(lcd),'LCD receipt')
          require(len(lcd)==172815 and lcd.startswith(b'P6\n240 240\n255\n'),'LCD P6 240x240')
          contents={'request.json':request,'receipt.json':receipt,'lcd.ppm':lcd}
          manifest={'schema':'fm1.dotjav.public.pilot/v1','classification':'PUBLIC_EVENT_FREE_LCD_ONLY','operator_scope':'DOTJAV_OWNER_AUTHORIZED_ONE_OFF','admission_comment':8073232405,'run_id':sys.argv[2],'commit':sys.argv[3],'request_sha256':h(canonical),'receipt_sha256':h(receipt),'firmware_executed':True,'files':{n:{'bytes':len(b),'sha256':h(b)} for n,b in contents.items()}}
          out=p/'return'/'felucca-public-lcd.zip'
          with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
              for n,b in contents.items(): z.writestr(n,b)
              z.writestr('manifest.json',json.dumps(manifest,sort_keys=True,separators=(',',':')))
          with zipfile.ZipFile(out) as z:
              require(z.testzip() is None and set(z.namelist())==set(contents)|{'manifest.json'},'ZIP CRC')
              require(all(z.read(n)==b for n,b in contents.items()),'ZIP readback')
          raw=out.read_bytes()
          require(len(raw)<=262144,'return bound')
          print('PILOT_PUBLIC_EXPORT',json.dumps({'bytes':len(raw),'sha256':h(raw),'lcd_sha256':h(lcd),'receipt_sha256':h(receipt)},sort_keys=True))
          encoded=base64.b64encode(raw).decode('ascii')
          chunks=[encoded[i:i+2048] for i in range(0,len(encoded),2048)]
          for i,chunk in enumerate(chunks): print('PILOT_RETURN_CHUNK',i,len(chunks),chunk)
          PY
          echo 'PUBLIC_PILOT_ONE_ATTEMPT_CAPTURE_VERIFIED'
#L264-L274) impone 2800 ms, cero eventos y sólo LCD. El [retorno](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/cf7d4b682255e3855c18d14c7a2b6c2874e19190/name: FM1 DOTJAV Felucca public single boot pilot
on:
  push:
    branches: [test/dotjav-gha-public-felucca-pilot-001-final]
    paths: ['.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml']
permissions: {}
concurrency:
  group: fm1-dotjav-public-felucca-pilot-001-final
  cancel-in-progress: false
jobs:
  provision:
    if: github.run_attempt == 1
    runs-on: ubuntu-22.04
    timeout-minutes: 10
    steps:
      - name: Validate admission gates in this VM and execute one public LCD boot
        shell: bash
        run: |
          set -euo pipefail
          test "$GITHUB_REPOSITORY" = 'josxtm/FM1-USB-MULTIBOOT-'
          test "$GITHUB_REF" = 'refs/heads/test/dotjav-gha-public-felucca-pilot-001-final'
          test "$GITHUB_ACTOR" = 'javiermansoloredo'
          test "$GITHUB_ACTOR_ID" = '365654905'
          test "$GITHUB_EVENT_NAME" = push
          test "$GITHUB_RUN_ATTEMPT" = 1
          python3 - <<'PY'
          import json, os, re, urllib.request
          e=json.load(open(os.environ['GITHUB_EVENT_PATH']))
          before,after=e['before'],e['after']
          if not (e['ref']==os.environ['GITHUB_REF'] and after==os.environ['GITHUB_SHA'] and not e.get('forced') and not e.get('deleted') and all(re.fullmatch(r'[0-9a-f]{40}',x) and x!='0'*40 for x in (before,after))):
              raise SystemExit('admission trigger')
          url='https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-/compare/'+before+'...'+after
          with urllib.request.urlopen(url,timeout=20) as f:
              result=json.loads(f.read(2097153))
          files=result['files']
          if not (result['status']=='ahead' and result['ahead_by']==1 and len(files)==1 and files[0]['status']=='added' and files[0]['filename']=='.github/workflows/fm1-dotjav-public-felucca-pilot-001-final.yml'):
              raise SystemExit('one distinct approved pilot file required')
          print('PILOT_OWNER_ADMISSION_8073232405_TRIGGER_PASS')
          PY
          test "$(uname -m)" = x86_64
          test "$(id -u)" -ne 0
          test -f /sys/fs/cgroup/cgroup.controllers
          test "$(ps -p 1 -o comm=)" = systemd
          sudo apt-get update -qq
          sudo apt-get install -y --no-install-recommends bubblewrap
          /usr/bin/bwrap --version
          root="$(sudo mktemp -d /run/fm1-v2-work.XXXXXX)"
          usrroot="$(sudo mktemp -d /run/fm1-v2-userspace.XXXXXX)"
          cname="fm1-dj-usr-v2-${GITHUB_RUN_ID}"
          basec="${cname}-base"
          unit="fm1-dj-final-joint-${GITHUB_RUN_ID}.service"
          mounted=0
          usr_mounted=0
          cleanup() {
            sudo systemctl stop "$unit" >/dev/null 2>&1 || true
            docker rm -f "$cname" "$basec" >/dev/null 2>&1 || true
            if [ "$usr_mounted" -eq 1 ]; then sudo umount "$usrroot"; fi
            if [ "$mounted" -eq 1 ]; then sudo umount "$root"; fi
            sudo rmdir "$usrroot" "$root"
          }
          trap cleanup EXIT
          sudo mount -t tmpfs -o size=134217728,nr_inodes=1024,nosuid,nodev,mode=0755 tmpfs "$root"
          mounted=1
          sudo mount -t tmpfs -o size=805306368,nr_inodes=65536,nosuid,nodev,mode=0755 tmpfs "$usrroot"
          usr_mounted=1
          sudo install -d -m 0755 "$usrroot/base"
          sudo install -d -m 0700 "$root/logs"
          image='ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391'
          timeout 90s docker pull --platform linux/amd64 "$image" 2>&1 | sudo tee "$root/logs/pull.log" >/dev/null
          docker create --name "$basec" --platform linux/amd64 --read-only "$image" /bin/true >/dev/null
          timeout 60s docker export "$basec" | sudo tar -xf - -C "$usrroot/base" --no-same-owner
          docker rm "$basec" >/dev/null
          sudo install -d -m 0755 "$usrroot/base/dev"
          for n in null zero random urandom; do
            test ! -e "$usrroot/base/dev/$n"
            sudo touch "$usrroot/base/dev/$n"
          done
          # Whole writable staging root is bounded and separate from the read-only outer container.
          # Only four standard virtual kernel devices are available in the staging chroot.
          rc=0
          timeout 180s docker run -i --name "$cname" --platform linux/amd64 --read-only \
            --memory=1g --memory-swap=1g --pids-limit=64 --cpus=1 --log-driver none \
            --mount "type=bind,src=$usrroot/base,dst=/mnt/fmroot" \
            --mount type=bind,src=/dev/null,dst=/mnt/fmroot/dev/null \
            --mount type=bind,src=/dev/zero,dst=/mnt/fmroot/dev/zero,readonly \
            --mount type=bind,src=/dev/random,dst=/mnt/fmroot/dev/random,readonly \
            --mount type=bind,src=/dev/urandom,dst=/mnt/fmroot/dev/urandom,readonly \
            --tmpfs /tmp:rw,size=8388608,nr_inodes=1024,mode=1777 \
            --tmpfs /run:rw,size=8388608,nr_inodes=1024 \
            "$image" /bin/bash -se 2>&1 <<'SH' | sudo tee "$root/logs/provision.log" >/dev/null || rc=$?
          set -euo pipefail
          dest=/mnt/fmroot
          test -d "$dest/usr" && test -d "$dest/var/lib/dpkg"
          test "$(stat -c '%F' "$dest/dev/null")" = 'character special file'
          test ! -e "$dest/dev/snd" && test ! -e "$dest/dev/bus/usb"
          cp --remove-destination /etc/resolv.conf "$dest/etc/resolv.conf"
          if [ ! -x "$dest/usr/sbin/policy-rc.d" ]; then
            printf '#!/bin/sh\nexit 101\n' > "$dest/usr/sbin/policy-rc.d"
            chmod 0755 "$dest/usr/sbin/policy-rc.d"
          fi
          chroot "$dest" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C DEBIAN_FRONTEND=noninteractive /bin/bash -ec '
            apt-get update -qq
            apt-get install -y --no-install-recommends iproute2=6.1.0-1ubuntu6.4
            test "$(dpkg-query -W -f="\${Version}" iproute2)" = "6.1.0-1ubuntu6.4"
            echo FIXED_IPROUTE2_PASS
            apt-get install -y --no-install-recommends python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1
            dpkg --audit > /var/lib/fm1-dpkg-audit.txt
            test ! -s /var/lib/fm1-dpkg-audit.txt
            dpkg-query -W -f="\${binary:Package}\t\${Version}\t\${Architecture}\n" | LC_ALL=C sort > /var/lib/fm1-package-inventory.tsv
            apt-get clean
            echo FULL_DEPENDENCIES_PASS
          '
          SH
          # Exact causal output, if any, remains bounded; no alternate retry.
          if [ "$rc" -ne 0 ]; then
            sudo grep -Ein -C 5 'dpkg: error|read-only file|unable to|no space left|not permitted|sub-process|cannot |failed|FIXED_IPROUTE2_PASS' "$root/logs/provision.log" | tail -n 100 || true
            sudo tail -n 20 "$root/logs/provision.log"
            exit "$rc"
          fi
          sudo grep -qx FIXED_IPROUTE2_PASS "$root/logs/provision.log"
          sudo grep -qx FULL_DEPENDENCIES_PASS "$root/logs/provision.log"
          docker rm "$cname" >/dev/null
          # Staging is no longer writable after the custodian completes installation.
          sudo mount -o remount,ro,nosuid,nodev "$usrroot"
          sudo python3 - "$usrroot/base" "$root/logs" <<'PY'
          import hashlib, json, os, pathlib, stat, sys
          base=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          def digest(path):
              h=hashlib.sha256()
              with path.open('rb') as f:
                  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
              return h.hexdigest()
          require(os.statvfs(base).f_flag & os.ST_RDONLY,'frozen stage')
          require((base/'var/lib/fm1-dpkg-audit.txt').stat().st_size==0,'dpkg audit')
          pkg=base/'var/lib/fm1-package-inventory.tsv'
          packages=pkg.read_text().splitlines()
          inventory={}
          for line in packages:
              name,version,arch=line.split('\t')
              require(bool(name and version and arch),'inventory fields')
              inventory[name.split(':')[0]]=version
          deps='python3 iproute2 util-linux libasound2t64 libx11-6 libxkbcommon0 libxcursor1 libxrandr2 libxi6 libudev1 libgl1 libxext6 libxinerama1'.split()
          require(all(n in inventory for n in deps) and inventory['iproute2']=='6.1.0-1ubuntu6.4','all packages')
          usr=base/'usr'
          def manifest():
              rows=[]
              counts={'regular':0,'symlink':0,'directory':0,'regular_bytes':0}
              for root,dirs,files in os.walk(usr,followlinks=False):
                  for n in sorted(dirs+files):
                      p=pathlib.Path(root)/n; st=p.lstat()
                      e={'path':p.relative_to(usr).as_posix(),'mode':stat.S_IMODE(st.st_mode),'uid':st.st_uid,'gid':st.st_gid}
                      if p.is_symlink(): e.update(type='symlink',target=os.readlink(p)); counts['symlink']+=1
                      elif stat.S_ISREG(st.st_mode):
                          e.update(type='regular',bytes=st.st_size,sha256=digest(p)); counts['regular']+=1; counts['regular_bytes']+=st.st_size
                      elif stat.S_ISDIR(st.st_mode): e.update(type='directory'); counts['directory']+=1
                      else: raise RuntimeError('unexpected userspace member')
                      rows.append(e)
              raw=b''.join((json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode() for x in sorted(rows,key=lambda x:x['path']))
              return raw,counts
          raw,counts=manifest()
          require(len(raw)<=32*1024*1024,'manifest size')
          (out/'usr-manifest.jsonl').write_bytes(raw)
          reread,again=manifest()
          require(raw==reread and counts==again,'independent reread parity')
          require(digest(pkg)=='6843fa3298e3484924cf6d88cfc71f063677b6c0ac37b5b0bf1dbcd063c1db6d','accepted package inventory drift')
          require(hashlib.sha256(raw).hexdigest()=='cb2c0fa5db5c6b7977d05ded373b15e5946bedd0f8d2862cc2fb75db252e1d50','accepted userspace manifest drift')
          print('FIXED_IPROUTE2_PASS')
          print('FULL_DEPENDENCIES_PASS',json.dumps({n:inventory[n] for n in deps},sort_keys=True))
          print('PACKAGE_INVENTORY_SHA256',digest(pkg),'rows',len(packages),'bytes',pkg.stat().st_size)
          for line in packages: print('PACKAGE',line)
          print('USR_MANIFEST_SHA256',hashlib.sha256(raw).hexdigest(),'bytes',len(raw),json.dumps(counts,sort_keys=True))
          print('READ_ONLY_INTEGRITY_PASS',json.dumps({'rootfs_bytes':os.statvfs(base).f_blocks*os.statvfs(base).f_frsize,'rootfs_inodes':os.statvfs(base).f_files,'firmware_executed':False,'engine_downloaded':False},sort_keys=True))
          PY
          sudo install -d -m 0755 "$root/code" "$root/inputs"
          sudo install -d -o nobody -g nogroup -m 0700 "$root/work"
          sudo install -d -m 0700 "$root/return"
          fetch() {
            sudo curl --fail --silent --show-error --location --max-time 40 --max-filesize "$2" --proto '=https' --proto-redir '=https' "$1" -o "$3"
            test "$(sudo stat -c '%s' "$3")" = "$2"
            printf '%s  %s\n' "$4" "$3" | sudo sha256sum -c -
          }
          base='https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/c86e7376dcfc55b1f08a5616231648d2db8c4be0/fm1-practice/knowledge-base/emulator/headless'
          fetch "$base/lab_contract.py" 8833 "$root/code/lab_contract.py" c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15
          fetch "$base/lab_native.py" 5528 "$root/code/lab_native.py" 724fd5064847a34db6af4ceba218a8624a03637f5c00a02fbc1567689d9952fb
          fetch "$base/netguard.py" 3944 "$root/code/netguard.py" 15aca258b792d0a6cb024bf6b249c9fdeeb2b089274ba2395bfe750f4490deb5
          fetch "$base/lab_dispatch.py" 14879 "$root/code/lab_dispatch.py" ccf670c48f2588685a5e7c178ed63f1aedb06e46f8f5a93443734ebc2812e77e
          fetch "$base/pcm_capture.py" 3028 "$root/code/pcm_capture.py" 566d5cb625ed3b2065c4ad3a63817a11e5c61ebf39e2a38a3590d67fd4a012fd
          fetch "$base/verify_pcm24.py" 9951 "$root/code/verify_pcm24.py" 900f596a57e2e5b8a81b51eeb57d6d548541dd28fd13fecff5480318fdf208e0
          fetch 'https://github.com/joakimeriksson/fm1-emu/releases/download/v0.6.0/fm1-emu-0.6.0-linux-x86_64.tar.gz' 3039602 "$root/inputs/engine.tar.gz" 68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0
          fetch 'https://github.com/hugelton/Felucca/releases/download/v1.8.4/felucca-1.8.4.fwsc' 610286 "$root/inputs/input.fwsc" fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe
          sudo python3 - "$root" <<'PY'
          import hashlib, pathlib, sys, tarfile
          root=pathlib.Path(sys.argv[1])
          with tarfile.open(root/'inputs/engine.tar.gz','r:gz') as t:
              m=t.getmember('fm1-emu-0.6.0-linux-x86_64/fm1-live')
              if not m.isfile() or not 0<m.size<16000000: raise SystemExit('engine member')
              data=t.extractfile(m).read()
          if hashlib.sha256(data).hexdigest()!='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6': raise SystemExit('engine pin')
          (root/'inputs/fm1-live').write_bytes(data)
          PY
          sudo tee "$root/code/joint.py" >/dev/null <<'PY'
          import hashlib, json, os, pathlib, subprocess, sys
          import lab_native, netguard
          p=pathlib.Path(sys.argv[1])
          usr=pathlib.Path(sys.argv[2])
          def require(x,label):
              if not x: raise RuntimeError(label)
          require(os.geteuid()!=0,'UID')
          for path in (p/'code',p/'inputs',p/'code/lab_native.py',p/'inputs/fm1-live',p/'inputs/input.fwsc'):
              require(path.stat().st_uid==0 and not os.access(path,os.W_OK),'protected roots')
          cg=pathlib.Path('/sys/fs/cgroup'+pathlib.Path('/proc/self/cgroup').read_text().strip().split('::',1)[1])
          def read(n): return (cg/n).read_text().strip()
          require(read('memory.max')=='1073741824' and read('memory.swap.max')=='0' and read('pids.max')=='64','cgroup')
          cpu=[int(a) for a in read('cpu.max').split()]
          require(cpu[0]==cpu[1],'CPU')
          v=os.statvfs(p)
          require(v.f_blocks*v.f_frsize==134217728 and v.f_files<=1024,'staging/output bounds')
          mountmap={'/code/'+n:p/'code'/n for n in ('lab_contract.py','lab_native.py','netguard.py')}
          mountmap.update({'/inputs/fm1-live':p/'inputs/fm1-live','/inputs/input.fwsc':p/'inputs/input.fwsc'})
          payload='''import hashlib, json, os, pathlib, sys
          sys.path.insert(0,"/code")
          from netguard import worker_probe
          def require(x,n):
              if not x: raise RuntimeError(n)
          probe=worker_probe(sys.argv[1])
          for path in ("/inputs/fm1-live","/inputs/input.fwsc","/code/lab_native.py"):
              require(os.statvfs(path).f_flag & os.ST_RDONLY,"read-only")
          require(not pathlib.Path("/dev/snd").exists() and not pathlib.Path("/dev/bus/usb").exists(),"devices")
          require(hashlib.file_digest(open("/inputs/fm1-live","rb"),"sha256").hexdigest()=="dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6","engine")
          require(hashlib.file_digest(open("/inputs/input.fwsc","rb"),"sha256").hexdigest()=="fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe","fw")
          print("ORIGINAL_SANDBOX_NEUTRAL_PASS",json.dumps({"interfaces":probe["interfaces"],"main_routes":probe["main_routes"],"external_route":probe["external_route"],"loopback":probe["loopback"],"firmware_executed":False}))
          '''
          args=lab_native.sandbox(p/'work',mountmap)
          # Exact read-only userspace substitution from the admitted historical public E06 recipe.
          pos=args.index('--ro-bind')
          require(args[pos+1:pos+3]==['/usr','/usr'],'original mount shape')
          require(not os.access(usr,os.W_OK) and usr.stat().st_uid==0,'protected userspace')
          uv=os.statvfs(usr)
          require(uv.f_blocks*uv.f_frsize==805306368 and uv.f_files<=65536,'userspace staging bounds')
          args[pos+1]=str(usr)
          # Only the original sandbox and innocuous Python are invoked, never worker/native_shot.
          with (p/'work'/'neutral.log').open('xb') as log:
              subprocess.run(args+['--','/usr/bin/python3','-B','-c',payload,netguard.namespace()],stdout=log,stderr=subprocess.STDOUT,timeout=30,check=True)
          raw=(p/'work'/'neutral.log').read_bytes()
          require(len(raw)<65536 and b'ORIGINAL_SANDBOX_NEUTRAL_PASS' in raw,'neutral evidence')
          # Original historical dynamic-loader dependency inspection; no application entrypoint.
          with (p/'work'/'loader.log').open('xb') as log:
              subprocess.run(args+['--','/lib64/ld-linux-x86-64.so.2','--list','/inputs/fm1-live'],stdout=log,stderr=subprocess.STDOUT,timeout=20,check=True)
          require((p/'work'/'loader.log').stat().st_size<65536,'dependency log')
          print('JOINT_NEUTRAL_PASS',json.dumps({'cpu_max':read('cpu.max'),'memory_max':read('memory.max'),'swap_max':read('memory.swap.max'),'pids_max':read('pids.max'),'bounded_bytes':v.f_blocks*v.f_frsize,'bounded_inodes':v.f_files,'network_readonly_fixture':'PASS','loader_list_only':'PASS','firmware_executed':False},sort_keys=True),flush=True)
          # One owner-admitted public event-free LCD boot, only after every gate above.
          import lab_contract, lab_dispatch
          original=lab_native.sandbox
          def sandbox_with_verified_usr(work,mounts):
              command=original(work,mounts)
              offset=command.index('--ro-bind')
              require(command[offset+1:offset+3]==['/usr','/usr'],'original mount shape')
              require(os.statvfs(usr).f_flag & os.ST_RDONLY,'frozen userspace')
              command[offset+1]=str(usr)
              return command
          lab_native.sandbox=sandbox_with_verified_usr
          request=lab_contract.example('native-felucca-184')
          require(request['duration_ms']==2800 and request['events']==[] and request['capabilities']==['lcd.ppm'] and request['mode']=='FULL_SYSTEM','specific approved public request')
          plan=lab_contract.plan(request)
          with (p/'work'/'single-attempt').open('x') as marker:
              marker.write(plan['request_sha256'])
          print('PILOT_ATTEMPT_STARTED',plan['request_sha256'],flush=True)
          result=lab_dispatch.dispatch(request,p/'work'/'pilot',p/'inputs'/'fm1-live',p/'inputs'/'input.fwsc',trusted_lab=True)
          require(result['status']=='CAPTURE_VERIFIED','native shot result '+str(result.get('reason','unknown')))
          verified=lab_dispatch.verify_receipt(p/'work'/'pilot',request)
          require(result==verified and verified['capabilities']['lcd.ppm']['status']=='CAPTURE_VERIFIED','original receipt verification')
          print('PILOT_CAPTURE_VERIFIED',json.dumps({'request_sha256':plan['request_sha256'],'status':result['status'],'lcd':result['capabilities']['lcd.ppm'],'firmware_executed':True},sort_keys=True),flush=True)
          PY
          sudo chmod 0444 "$root/code/"*.py "$root/inputs/input.fwsc" "$root/inputs/engine.tar.gz"
          sudo chmod 0555 "$root/code" "$root/inputs" "$root/inputs/fm1-live"
          pin_before="$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          py="$(find /opt/hostedtoolcache/Python -path '*/3.12.*/x64/bin/python3' -print | sort -V | tail -1)"
          test -x "$py"
          "$py" -B -c 'import hashlib; assert hasattr(hashlib,"file_digest")'
          rc=0
          timeout 75s sudo systemd-run --unit="$unit" --wait --pipe --collect --service-type=exec \
            --property=User=nobody --property=Group=nogroup --property=NoNewPrivileges=yes \
            --property=ProtectSystem=strict --property=ProtectHome=yes --property=PrivateDevices=yes \
            --property=PrivateNetwork=yes --property=ProtectControlGroups=yes \
            --property="ReadWritePaths=$root/work" \
            --property=CPUQuota=100% --property=MemoryMax=1G --property=MemorySwapMax=0 --property=TasksMax=64 \
            --property='TemporaryFileSystem=/tmp:rw,size=8388608,nr_inodes=128,mode=1777' \
            --property=RuntimeMaxSec=60s --property=TimeoutStopSec=3s --property=KillMode=control-group \
            "$py" -B "$root/code/joint.py" "$root" "$usrroot/base/usr" 2>&1 | sudo tee "$root/return/joint-status.log" >/dev/null || rc=$?
          sudo tail -n 25 "$root/return/joint-status.log"
          if [ "$rc" -ne 0 ]; then
            sudo tail -c 8192 "$root/work/neutral.log" 2>/dev/null || true
            sudo tail -c 8192 "$root/work/loader.log" 2>/dev/null || true
            exit "$rc"
          fi
          test "$pin_before" = "$(sudo sha256sum "$root/code/"*.py "$root/inputs/"*)"
          group="/sys/fs/cgroup/system.slice/$unit"
          if [ -e "$group/cgroup.events" ]; then grep -qx 'populated 0' "$group/cgroup.events"; fi
          sudo grep -q '^JOINT_NEUTRAL_PASS ' "$root/return/joint-status.log"
          sudo grep -q '^PILOT_CAPTURE_VERIFIED ' "$root/return/joint-status.log"
          sudo python3 - "$root" "$GITHUB_RUN_ID" "$GITHUB_SHA" <<'PY'
          import base64, hashlib, json, pathlib, sys, zipfile
          p=pathlib.Path(sys.argv[1])
          base=p/'work'/'pilot'
          def require(x,label):
              if not x: raise RuntimeError(label)
          def h(data): return hashlib.sha256(data).hexdigest()
          request=(base/'request.json').read_bytes()
          receipt=(base/'receipt.json').read_bytes()
          r=json.loads(receipt); q=json.loads(request)
          canonical=json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
          require(q['events']==[] and q['capabilities']==['lcd.ppm'] and q['duration_ms']==2800,'scope')
          require(r['status']=='CAPTURE_VERIFIED' and r['request_sha256']==h(canonical),'receipt')
          require(r['engine_sha256']=='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6' and r['subject_sha256']=='fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe','input pins')
          lcdpath=base/'run'/'work'/'lcd.ppm'
          require(lcdpath.is_file() and not lcdpath.is_symlink() and lcdpath.resolve().is_relative_to((base/'run').resolve()),'LCD path')
          lcd=lcdpath.read_bytes()
          cap=r['capabilities']['lcd.ppm']; require(cap['status']=='CAPTURE_VERIFIED' and cap['artifact']['sha256']==h(lcd) and cap['artifact']['bytes']==len(lcd),'LCD receipt')
          require(len(lcd)==172815 and lcd.startswith(b'P6\n240 240\n255\n'),'LCD P6 240x240')
          contents={'request.json':request,'receipt.json':receipt,'lcd.ppm':lcd}
          manifest={'schema':'fm1.dotjav.public.pilot/v1','classification':'PUBLIC_EVENT_FREE_LCD_ONLY','operator_scope':'DOTJAV_OWNER_AUTHORIZED_ONE_OFF','admission_comment':8073232405,'run_id':sys.argv[2],'commit':sys.argv[3],'request_sha256':h(canonical),'receipt_sha256':h(receipt),'firmware_executed':True,'files':{n:{'bytes':len(b),'sha256':h(b)} for n,b in contents.items()}}
          out=p/'return'/'felucca-public-lcd.zip'
          with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
              for n,b in contents.items(): z.writestr(n,b)
              z.writestr('manifest.json',json.dumps(manifest,sort_keys=True,separators=(',',':')))
          with zipfile.ZipFile(out) as z:
              require(z.testzip() is None and set(z.namelist())==set(contents)|{'manifest.json'},'ZIP CRC')
              require(all(z.read(n)==b for n,b in contents.items()),'ZIP readback')
          raw=out.read_bytes()
          require(len(raw)<=262144,'return bound')
          print('PILOT_PUBLIC_EXPORT',json.dumps({'bytes':len(raw),'sha256':h(raw),'lcd_sha256':h(lcd),'receipt_sha256':h(receipt)},sort_keys=True))
          encoded=base64.b64encode(raw).decode('ascii')
          chunks=[encoded[i:i+2048] for i in range(0,len(encoded),2048)]
          for i,chunk in enumerate(chunks): print('PILOT_RETURN_CHUNK',i,len(chunks),chunk)
          PY
          echo 'PUBLIC_PILOT_ONE_ATTEMPT_CAPTURE_VERIFIED'
#L292-L333) incluye diagnóstico de logs y ZIP de LCD. No reactivarlo. Falta una envoltura separada revisada que verifique y descarte WAV/PCM dentro de la VM y limite toda salida, incluso de error. Conservar infraestructura y dispatcher. Sin publicación de archivos, excepciones, registros, muestras, base64 ni artefactos. Sólo dos objetos A/B con métricas numéricas finitas y hashes hexadecimales de la lista cerrada del manifiesto, máximo conjunto 32768 B. Rechazar claves extra, duplicados y tipos incorrectos antes de emitir. Limpiar el espacio efímero también en fallo.
- **H06 · PENDIENTE.** Un intento, una VM estándar pública gratuita, dos procesos secuenciales, coste 0 €. La preparación no autoriza la ejecución. Tras auditar la envoltura y fijar su SHA, solicitar por separado al propietario la admisión de estos dos hashes, salida restringida y alineación inconclusa. Sin aceptación expresa, detener.

## 5. Criterios de decisión del piloto futuro

1. Releer recibos y verificar hashes, 44100 Hz, 2 canales, 16 bits, B bytes positivos divisibles por 4, B/4 cuadros, cero underruns y vacíos explicados. Sin envíos en A, dos paquetes reconocidos en B, nota cerrada. Fallo de integridad implica rechazo.
2. En la VM, envolver usb.raw como RIFF PCM sin cambiar muestras. Verificar longitud 44+B, data idéntico byte a byte tras reapertura y SHA-256 por separado. Descartar ambos. No emitir el recibo.
3. Aplicar criterios R1 por canal en ventanas comparables de 200 ms, búsqueda ±100 ms, RMS activo ≥12 dB por encima del mayor entre reposo, fondo previo y −90 dBFS, pico <−1 dBFS y cero saturaciones. Registrar DC y cola. Sin ventanas justificables, sólo métricas globales e integridad, respuesta temporal inconclusa. Ningún dictamen de fidelidad o determinismo.

**Cierre.** Preparación estática entregada. Faltan la revisión del mecanismo de retorno exclusivo y su presupuesto temporal antes de plantear H06. No se propone repetir la validación LCD ni sustituir STOCK.
