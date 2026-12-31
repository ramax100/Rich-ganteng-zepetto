#!/usr/bin/env python3
"""
Patcher payload game (.enc) -> versi tanpa lisensi.

Alur: dekripsi AES-256-CBC (key & IV statis tertanam di loader, diambil dari
.rdata loader) -> patch gerbang lisensi di dalam DLL -> enkripsi ulang.

Patch per payload:
  lohyah.enc         (PB x86)  : fail-set state 3->2; sentinel lisensi 999->2
  rose.enc           (ROS x64) : 2 fail-set state 3->2; sentinel status 8->2
  ambloodstrike.enc  (BS x64)  : semua pembaca state dipaksa 2; fail-writer->2;
                                 sentinel lisensi 999->2 (2 lokasi)
  cs2.enc            (CS2 x64) : semua pembaca state dipaksa 2; fail-writer->2

Butuh: openssl di PATH (atau env OPENSSL=path/to/openssl).

Pakai: python3 patch_payloads.py <folder_enc_asli> <folder_output_Release>
"""
import os, subprocess, sys, hashlib

KEY = "2b7e151628aed2a6abf7158809cf4f3c762e7160f38b4da56a784d9045190723"
IV  = "000102030405060708090a0b0c0d0e0f"
OPENSSL = os.environ.get("OPENSSL", "openssl")

# nama file -> (VA awal .text, [(VA, orig_hex, patch_hex), ...])
PAYLOADS = {'lohyah.enc': (268439552, [(268798339, 'be03000000', 'be02000000'), (268928633, 'c70534481c10e7030000', 'c70534481c1002000000')]), 'rose.enc': (6442455040, [(6442806792, 'bb03000000', 'bb02000000'), (6442908172, 'b903000000', 'b902000000'), (6442891061, 'c705796a070008000000', 'c705796a070002000000')]), 'ambloodstrike.enc': (6442455040, [(6442521108, '8b05c63d0a00', 'b80200000090'), (6442544464, '8b058ae20900', 'b80200000090'), (6442545152, '8b05dadf0900', 'b80200000090'), (6442606972, '8b055eee0800', 'b80200000090'), (6442606987, '8b054fee0800', 'b80200000090'), (6442608460, '418bc7', '6a0258'), (6442608570, '8b0520e80800', 'b80200000090'), (6442608727, '418bc7', '6a0258'), (6442613529, '8b05c1d40800', 'b80200000090'), (6442630116, '8b05f6930800', 'b80200000090'), (6442961616, 'c781200a0000e7030000', 'c781200a000002000000'), (6442967749, 'c781400a0000e7030000', 'c781400a000002000000')]), 'cs2.enc': (5368713216, [(5368815167, '8b05db300700', 'b80200000090'), (5368815182, '8b05cc300700', 'b80200000090'), (5368817036, '418bc4', '6a0258'), (5368817146, '8b0520290700', 'b80200000090'), (5368817303, '418bc4', '6a0258'), (5368818140, '8b053e250700', 'b80200000090'), (5368818945, '8b0519220700', 'b80200000090'), (5368819101, '8b057d210700', 'b80200000090'), (5368819121, '8b0569210700', 'b80200000090')])}

def openssl_crypt(args, fin, fout):
    r = subprocess.run([OPENSSL, "enc", "-aes-256-cbc", *args,
                        "-K", KEY, "-iv", IV, "-in", fin, "-out", fout],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"openssl gagal: {r.stderr.strip()}")

def text_off(raw_size_ok, va, text_va):
    # semua payload: .text file offset mulai 0x400
    return 0x400 + (va - text_va)

def process(name, src_dir, dst_dir):
    text_va, patches = PAYLOADS[name]
    src = os.path.join(src_dir, name)
    dec = src + ".tmp.dec"
    openssl_crypt(["-d"], src, dec)
    raw = bytearray(open(dec, "rb").read())
    if raw[:2] != b"MZ":
        raise SystemExit(f"{name}: hasil dekripsi bukan PE yang valid")
    for va, orig_hex, new_hex in patches:
        orig = bytes.fromhex(orig_hex); new = bytes.fromhex(new_hex)
        off = text_off(len(raw), va, text_va)
        if bytes(raw[off:off+len(orig)]) != orig:
            raise SystemExit(f"{name} FAIL di VA {va:#x}: byte asli tidak cocok "
                             f"(dapat {bytes(raw[off:off+len(orig)]).hex()}, harap {orig_hex})")
        raw[off:off+len(new)] = new
    open(dec, "wb").write(raw)
    dst = os.path.join(dst_dir, name)
    openssl_crypt([], dec, dst)
    os.remove(dec)
    sz0, sz1 = os.path.getsize(src), os.path.getsize(dst)
    print(f"{name}: {len(patches)} patch OK, ukuran {sz0} -> {sz1} "
          f"sha256={hashlib.sha256(open(dst,'rb').read()).hexdigest()[:12]}")
    if sz0 != sz1:
        raise SystemExit(f"{name}: ukuran berubah! ({sz0} -> {sz1})")

def main():
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    src_dir, dst_dir = sys.argv[1], sys.argv[2]
    os.makedirs(dst_dir, exist_ok=True)
    for name in PAYLOADS:
        process(name, src_dir, dst_dir)

if __name__ == '__main__':
    main()
