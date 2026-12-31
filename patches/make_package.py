#!/usr/bin/env python3
"""
Rakit paket LOADER_V3_NOKEY9.zip dari hasil build:
  assets/ (folder promo + txt dari paket asli) + exe terpatch + Release/*.enc

Pakai: python3 make_package.py <folder_dist> <folder_assets> <zip_output>
"""
import os, sys, zipfile

def main():
    if len(sys.argv) != 4:
        print(__doc__); sys.exit(1)
    dist_dir, assets_dir, out_zip = sys.argv[1], sys.argv[2], sys.argv[3]
    exe = os.path.join(dist_dir, "V5gkJBe0Wn.exe")
    rel_dir = os.path.join(dist_dir, "Release")
    if not os.path.exists(exe):
        raise SystemExit(f"exe hasil patch tidak ada: {exe}")
    if not os.path.isdir(rel_dir):
        raise SystemExit(f"folder Release hasil build tidak ada: {rel_dir}")
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(assets_dir):
            dirs.sort()
            rel_root = os.path.relpath(root, assets_dir)
            if rel_root != ".":
                z.writestr(rel_root.replace(os.sep, "/") + "/", "")
            for f in sorted(files):
                full = os.path.join(root, f)
                arc = os.path.relpath(full, assets_dir)
                z.write(full, arc)
        z.write(exe, "V5gkJBe0Wn.exe")
        for f in sorted(os.listdir(rel_dir)):
            if f.endswith(".enc"):
                z.write(os.path.join(rel_dir, f), f"Release/{f}")
    print(f"OK: {out_zip} ({os.path.getsize(out_zip)} bytes)")

if __name__ == "__main__":
    main()
