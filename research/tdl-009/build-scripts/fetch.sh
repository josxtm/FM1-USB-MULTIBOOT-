# Usar en directorio de trabajo nuevo.
set -euo pipefail
mkdir -p logs tmp bin
fetch_pin(){
 git init -q "$2"
 git -C "$2" fetch -q "https://github.com/$1" "$3"
 git -C "$2" checkout -q --detach FETCH_HEAD
 test "$(git -C "$2" rev-parse HEAD)" = "$3"
}
fetch_pin noerdk/fm1-brick brick 88614f9d30561dc1f02aac48f57cbe15934163e0
fetch_pin joakimeriksson/fm1-emu upstream 80943d68cb508865701e057a755be468e51d8837
git -C upstream fetch -q https://github.com/joakimeriksson/fm1-emu 59842cab93571ad73a763165e5e730c0c946f928
fetch_pin jvitkauskas/m-flasher m-flasher 874217e6e756a56beee45a18d43da1eece3a6449
fetch_pin jvitkauskas/m-bootloader m-bootloader f71b87f2ff37ac857344f54b6c887e8ac5827985
curl -fsSL https://github.com/jvitkauskas/m-bootloader/releases/download/v3.1/SHA256SUMS -o loader.sums
