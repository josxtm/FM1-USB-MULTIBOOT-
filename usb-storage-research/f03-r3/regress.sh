set -e
inc=vendor/fm1-usb-stick/src
cc -std=c11 -shared -fPIC -O2 -Wall -Wextra -Werror -I"$inc" -If02-r3 f02-r2/msc.c "$inc/fat_ro.c" f02-r4/fat_bridge.c -o /tmp/libbridge.so
python f02-r4/test_fat_bridge.py /tmp/libbridge.so -v
python -O f02-r4/test_fat_bridge.py /tmp/libbridge.so -q
cc -std=c11 -shared -fPIC -O1 -g -fsanitize=undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -I"$inc" -If02-r3 f02-r2/msc.c "$inc/fat_ro.c" f02-r4/fat_bridge.c -o /tmp/libbridge-ubsan.so
python f02-r4/test_fat_bridge.py /tmp/libbridge-ubsan.so -q
python f03-host/test_usb_host.py /tmp/libbridge.so -v
python -O f03-host/test_usb_host.py /tmp/libbridge.so -q
python f03-host/test_usb_host.py /tmp/libbridge-ubsan.so -q
python f03-sie/test_sie.py /tmp/libbridge.so -q
python -O f03-sie/test_sie.py /tmp/libbridge.so -q
python f03-sie/test_sie.py /tmp/libbridge-ubsan.so -q
sha256sum /tmp/libbridge*.so
