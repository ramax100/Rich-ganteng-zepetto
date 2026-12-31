#!/usr/bin/env python3
"""
Patcher EXE loader V5gkJBe0Wn.exe (LOADER V3) -> versi tanpa key/HWID.
Byte-patch berdasarkan alamat virtual (ImageBase 0x400000), dengan verifikasi
byte asli sebelum menulis. Tidak mengubah ukuran file.

Kelompok patch:
  - Gerbang lisensi dipaksa true (0x457a20, 0x457e5e)
  - VerifyWorker: semua gerbang error dibuang, jalur sukses dipaksa
  - Injector: blok mutex & cek nama proses dilewati
  - Launch handler: langsung direct injector spawn
  - Auto-update: jalur update asli dinonaktifkan total (je di-NOP,
    handler return 1, flag selesai = 1) -> exe TIDAK akan menimpa dirinya
  - Toast "HWID Tidak Valid" di UI loader dimatikan
  - Flag .data lisensi/update-selesai = 1

Pakai: python3 apply_loader_patch.py <exe_asli> <exe_hasil>
"""
import struct, sys, hashlib

# (VA, bytes_asli_hex, bytes_patch_hex, keterangan)
PATCHES = [(4553248, '558bec', 'b001c3', 'license gate per-game -> selalu true'), (4554334, '0f94c0', 'b00190', 'flag setter -> selalu true'), (4625348, '0f85b5010000', 'e9b601000090', 'injector: lewati blok mutex -> token privileges'), (4626245, '0f85ee030000', '909090909090', 'injector: lewati cek nama proses'), (4661376, '0f85d1000000', 'e9d200000090', 'VerifyWorker: paksa jalur sukses'), (4662103, '0f856d100000', '909090909090', 'VerifyWorker: buang gerbang error 1'), (4662115, '0f8461100000', '909090909090', 'VerifyWorker: buang gerbang error 2'), (4665713, '0f8446010000', '909090909090', 'VerifyWorker: gerbang final 1'), (4665725, '0f843a010000', '909090909090', 'VerifyWorker: gerbang final 2'), (4681780, '0f84ec000000', '909090909090', 'auto-update: je ke jalur update asli di-NOP (selalu jalur debug-disabled)'), (4708160, '558bec', 'b001c3', 'auto-update: handler langsung return 1'), (4709290, '01', '00', 'di dalam handler update (bagian dari patch handler)'), (4709522, '01', '00', 'di dalam handler update'), (4709544, '00', '01', 'di dalam handler update'), (4849872, '7563', '9090', 'launch handler: buang cabang PB-thread'), (4849893, '0f8cd8020000', 'e9d902000090', 'launch handler: paksa direct injector spawn'), (4854837, '0f848d000000', 'e98e00000090', 'toast HWID loader: matikan'), (4891434, '0f8410010000', 'e91101000090', 'toast HWID loader: paksa keluar'), (6678694, '0000', '0101', '.data flag lisensi = 1'), (6678700, '00000000', '01010001', '.data flag lisensi = 1')]

def va2off(raw, va):
    e = struct.unpack_from('<I', raw, 0x3c)[0]
    n = struct.unpack_from('<H', raw, e+6)[0]
    osz = struct.unpack_from('<H', raw, e+20)[0]
    base = struct.unpack_from('<I', raw, e+24+28)[0]
    for i in range(n):
        o = e+24+osz+i*40
        vsz, sva, rsz, rptr = struct.unpack_from('<IIII', raw, o+8)
        if sva <= va-base < sva+vsz:
            return rptr + (va-base-sva)
    raise ValueError(f"VA {va:#x} di luar section manapun")

def main():
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    src, dst = sys.argv[1], sys.argv[2]
    raw = bytearray(open(src, 'rb').read())
    for va, orig_hex, new_hex, note in PATCHES:
        orig = bytes.fromhex(orig_hex); new = bytes.fromhex(new_hex)
        off = va2off(raw, va)
        if bytes(raw[off:off+len(orig)]) != orig:
            raise SystemExit(f"FAIL di VA {va:#x}: byte asli tidak cocok "
                             f"(dapat {bytes(raw[off:off+len(orig)]).hex()}, "
                             f"harap {orig_hex})\n-- {note}")
        raw[off:off+len(new)] = new
    open(dst, 'wb').write(raw)
    print(f"OK: {len(PATCHES)} patch diterapkan -> {dst}")
    print("SHA256:", hashlib.sha256(bytes(raw)).hexdigest())

if __name__ == '__main__':
    main()
