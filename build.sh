#!/usr/bin/env bash
# Build ulang LOADER_V3_NOKEY9.zip dari nol:
#   exe asli --(apply_loader_patch.py)--> exe terpatch
#   payload .enc asli --(patch_payloads.py)--> Release/*.enc terpatch
#   assets + exe + Release --(make_package.py)--> dist/LOADER_V3_NOKEY9.zip
#
# Butuh: python3, openssl.
# Pakai: ./build.sh
set -euo pipefail
cd "$(dirname "$0")"

mkdir -p dist/Release
python3 patches/apply_loader_patch.py original/V5gkJBe0Wn.exe dist/V5gkJBe0Wn.exe
python3 patches/patch_payloads.py original/payloads dist/Release
python3 patches/make_package.py dist assets dist/LOADER_V3_NOKEY9.zip
echo "OK -> dist/LOADER_V3_NOKEY9.zip"
