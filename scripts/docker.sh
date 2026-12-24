#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p .local-build
if [ "$#" -eq 0 ]; then set -- left pmw3610; fi
cache=()
if docker volume inspect torabotsuki-zmk-v03 >/dev/null 2>&1; then
  cache=(-v torabotsuki-zmk-v03:/cache:ro)
fi
docker run --rm -v "$PWD:/repo:ro" -v "$PWD/.local-build:/out" -v mona2-west:/work "${cache[@]}" -w /work "$(cat scripts/zmk-build-image.txt)" sh -ec '
cp -R /repo/config/. /work/config/
if ! test -d .west; then west init -l config; fi
if ! cmp -s config/west.yml .manifest; then
 if test -L modules && test -d /cache/modules; then
  west update --fetch-opt=--filter=tree:0 zmk zmk-mouse-gesture zmk-module-settings-rpc zmk-module-runtime-input-processor zmk-behavior-runtime-sensor-rotate zmk-pmw3610-driver zmk-driver-paw3222 zmk-rgbled-widget zmk-input-processor-keybind
 else
  west update --fetch-opt=--filter=tree:0
 fi
 cp config/west.yml .manifest
fi
west zephyr-export
for target in "$@"; do
 case "$target" in
 left) side=l; opts="" ;;
 pmw3610) side=r; opts="-DSNIPPET=studio-rpc-usb-uart" ;;
 paw3222) side=r; opts="-DSNIPPET=studio-rpc-usb-uart -DEXTRA_CONF_FILE=/work/config/paw3222.conf" ;;
 *) exit 2;;
 esac
 west build -s zmk/app -d build/$target -p always -b seeeduino_xiao_ble -- -DZMK_CONFIG=/work/config -DZMK_EXTRA_MODULES=/repo -DSHIELD="mona2_$side rgbled_adapter" $opts
 cp build/$target/zephyr/zmk.uf2 /out/mona2_$target.uf2
done
' sh "$@"

mkdir -p firmware
for target in "$@"; do
 case "$target" in
 left) cp .local-build/mona2_left.uf2 firmware/mona2_left.uf2 ;;
 pmw3610) cp .local-build/mona2_pmw3610.uf2 firmware/mona2_right_COROPIT.uf2 ;;
 esac
done
