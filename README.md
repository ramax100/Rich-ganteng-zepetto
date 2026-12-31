# Rich Ganteng Zepetto — PC Loader

Loader Windows (LOADER V3) untuk **Point Blank (Zepetto) / Rules Of Survival /
Blood Strike / CS2** — sudah di-patch **tanpa key dan tanpa HWID**, termasuk
payload di dalam gamenya. Repo ini berisi paket jadi **dan projek patch-nya**
sehingga loader bisa **di-build ulang dari nol**.

## 📥 Download

- Folder [`loader/`](loader/): **`LOADER_V3_NOKEY9.zip`** (versi terbaru, siap pakai)

## 🚀 Cara pakai

1. **Extract ZIP utuh** — folder `Release\` di dalamnya harus tetap berada di
   samping `V5gkJBe0Wn.exe`. Jangan pindahkan exe keluar dari folder hasil extract.
2. Jalankan `V5gkJBe0Wn.exe`.
3. Pilih game (Point Blank / Rules Of Survival / Blood Strike / CS2), lalu **Launch**.
4. Tidak perlu memasukkan key/HWID apa pun.

## 📁 Isi repo

| Path | Keterangan |
|---|---|
| `loader/LOADER_V3_NOKEY9.zip` | Paket jadi siap pakai (exe terpatch + `Release/` berisi 4 payload terpatch) |
| `original/V5gkJBe0Wn.exe` | Exe loader asli (bahan baku build) |
| `original/payloads/*.enc` | Payload `.enc` asli per game (bahan baku build) |
| `patches/apply_loader_patch.py` | Patch exe loader: daftar `PATCHES` (VA, byte asli → byte patch) + verifikasi |
| `patches/patch_payloads.py` | Dekripsi AES → patch DLL payload → enkripsi ulang |
| `patches/make_package.py` | Merakit `dist/LOADER_V3_NOKEY9.zip` dari hasil build |
| `assets/` | Folder promo + txt dari paket asli (dipakai ulang saat packaging) |
| `build.sh` | Build ulang satu perintah |

## 🔨 Build ulang

Butuh **Python 3** dan **OpenSSL** di `PATH`.

```bash
chmod +x build.sh
./build.sh
```

Hasilnya ada di `dist/LOADER_V3_NOKEY9.zip` — isinya identik dengan paket di
`loader/` (SHA256 exe dan payload terverifikasi sama).

Alur build:

1. `apply_loader_patch.py` — byte-patch exe asli:
   - Gerbang lisensi (`0x457a20`, `0x457e5e`) dipaksa selalu `true`.
   - VerifyWorker: semua gerbang error dibuang, jalur sukses dipaksa.
   - Injector: blok mutex & cek nama proses dilewati; launch langsung spawn.
   - **Auto-update dinonaktifkan total** (jalur `version.txt`/`MiddleMan.enc`
     di-NOP, handler langsung `return 1`, flag selesai = 1) — exe tidak akan
     menimpa dirinya sendiri.
   - Toast "HWID Tidak Valid" di UI loader dimatikan.
2. `patch_payloads.py` — payload `.enc` didekripsi AES-256-CBC (key & IV statis
   dari `.rdata` loader), gerbang lisensi di dalam DLL dipaksa valid
   (state `2`), lalu dienkripsi ulang. Ukuran file tidak berubah.

## 📝 Catatan

- Khusus **Windows PC** (payload yang di-inject adalah DLL Windows).
- Payload dimuat loader dari folder `Release\` di samping exe — selama folder
  itu ada, loader tidak mengunduh payload dari internet.
- Pesan `[AUTH] Failed (No License)` di dalam game sudah dinonaktifkan di
  payload-nya, jadi menu langsung aktif.
- File di `original/` adalah bahan baku patch apa adanya (exe dari paket
  LOADER V3; payload `.enc` dari release upstream
  `valtebus-tech/mylearningguthib`).
