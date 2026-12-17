<div align="center">

<img src="logo-256.png" alt="Logo Enjhine" width="120" height="120">

# Enjhine Learn

**Pusat belajar Enjhine: tutorial, panduan, cheat sheet, lab, dan playground dalam satu situs statis yang cepat dan ringan.**

[Kunjungi Situs](https://learn.enjhine.xyz) &nbsp;|&nbsp; [Beranda Enjhine](https://enjhine.xyz) &nbsp;|&nbsp; [Dokumentasi](https://docs.enjhine.xyz) &nbsp;|&nbsp; [Komunitas](https://learn.enjhine.xyz/community.html)

</div>

---

## Daftar Isi

- [Tentang Proyek](#tentang-proyek)
- [Fitur Utama](#fitur-utama)
- [Halaman Situs](#halaman-situs)
- [Struktur Repositori](#struktur-repositori)
- [Menjalankan di Komputer Lokal](#menjalankan-di-komputer-lokal)
- [Membangun Ulang Konten](#membangun-ulang-konten)
- [Deploy](#deploy)
- [SEO, Feed, dan Verifikasi Situs](#seo-feed-dan-verifikasi-situs)
- [Media Information](#media-information)
- [Akses Site](#akses-site)
- [Kontribusi](#kontribusi)
- [Lisensi](#lisensi)

---

## Tentang Proyek

**Enjhine Learn** adalah situs pembelajaran di bawah ekosistem [Enjhine](https://enjhine.xyz). Situs ini menyajikan materi belajar dalam bentuk **tutorial**, **panduan (guides)**, **cheat sheet**, **lab**, dan **playground** interaktif, serta halaman komunitas dan pencarian.

Repositori ini berisi seluruh berkas situs yang siap dipublikasikan sebagai **situs statis** (HTML, aset, dan berkas pendukung SEO), beserta skrip Python (`build.py` dan `data.py`) untuk menyusun konten.

## Fitur Utama

- **Situs statis**: tanpa server aplikasi, mudah di-host di layanan hosting statis mana pun.
- **Beragam format belajar**: tutorial, guides, cheat sheet, labs, dan playgrounds.
- **Pencarian** konten melalui halaman `search.html`.
- **Siap SEO**: `sitemap.xml`, `sitemap.txt`, `sitemap.html`, `robots.txt`, serta feed `rss.xml` dan `atom.xml`.
- **Progressive Web App (PWA)**: `site.webmanifest` dan set ikon lengkap (favicon, Android Chrome, Apple Touch, maskable).
- **Header keamanan & caching** melalui berkas `_headers`.
- **Halaman 404** khusus.
- **Dukungan iklan dan verifikasi webmaster** (`ads.txt`, Google, Bing, Yandex).

## Halaman Situs

| Halaman | Berkas | Keterangan |
|---|---|---|
| Beranda | `index.html` | Halaman utama Enjhine Learn |
| Belajar | `learn.html` | Jalur belajar (konten di folder `learn/`) |
| Tutorial | `tutorials.html` | Tutorial langkah demi langkah |
| Panduan | `guides.html` | Panduan mendalam (konten di folder `guides/`) |
| Cheat Sheet | `cheatsheets.html` | Ringkasan cepat untuk dicontek |
| Labs | `labs.html` | Latihan praktik terarah |
| Playgrounds | `playgrounds.html` | Area bereksperimen langsung |
| Komunitas | `community.html` | Tempat bergabung dan berdiskusi |
| Cari | `search.html` | Pencarian konten |
| Tentang | `about.html` | Tentang Enjhine Learn |
| Kontak | `contact.html` | Hubungi tim |
| Privasi | `privacy.html` | Kebijakan privasi |
| Ketentuan | `terms.html` | Syarat dan ketentuan |
| Disclaimer | `disclaimer.html` | Penafian |
| Peta Situs | `sitemap.html` | Peta situs untuk pengunjung |
| Error 404 | `404.html` | Halaman tidak ditemukan |

## Struktur Repositori

```text
enjhine-learn/
├── assets/                  # Aset situs (gambar, CSS, JS, dan sejenisnya)
├── guides/                  # Konten halaman panduan
├── learn/                   # Konten halaman belajar
├── src/                     # Sumber / bahan untuk proses build
│
├── build.py                 # Skrip Python untuk membangun halaman
├── data.py                  # Data konten yang dipakai build.py
│
├── index.html               # Beranda
├── learn.html               # Belajar
├── tutorials.html           # Tutorial
├── guides.html              # Panduan
├── cheatsheets.html         # Cheat sheet
├── labs.html                # Labs
├── playgrounds.html         # Playgrounds
├── community.html           # Komunitas
├── search.html              # Pencarian
├── about.html               # Tentang
├── contact.html             # Kontak
├── privacy.html             # Kebijakan privasi
├── terms.html               # Syarat & ketentuan
├── disclaimer.html          # Disclaimer
├── sitemap.html             # Peta situs (HTML)
├── 404.html                 # Halaman 404
│
├── _headers                 # Aturan header HTTP (keamanan & cache)
├── robots.txt               # Aturan crawler
├── sitemap.xml              # Peta situs (XML)
├── sitemap.txt              # Peta situs (teks)
├── rss.xml                  # Feed RSS
├── atom.xml                 # Feed Atom
├── ads.txt                  # Otorisasi penjual iklan
├── BingSiteAuth.xml         # Verifikasi Bing Webmaster
├── google510371859970acbf.html   # Verifikasi Google Search Console
├── yandex_288ee8070dd8330c.html  # Verifikasi Yandex Webmaster
│
├── site.webmanifest         # Manifest PWA
├── favicon.ico  favicon.png  favicon-16.png  favicon-32.png
├── apple-touch-icon.png
├── android-chrome-192.png   android-chrome-512.png
├── maskable-512.png
├── logo.png                 logo-256.png
└── og-image.png             # Gambar pratinjau untuk berbagi di media sosial
```

## Menjalankan di Komputer Lokal

Situs ini statis, jadi cukup disajikan lewat server HTTP sederhana.

```bash
# 1. Kloning repositori
git clone https://github.com/enjhine/enjhine-learn.git
cd enjhine-learn

# 2. Jalankan server lokal (pilih salah satu)
python3 -m http.server 8080
# atau
npx serve .
```

Lalu buka <http://localhost:8080> di browser.

> **Prasyarat:** Git, dan Python 3 (atau Node.js) untuk server lokal.

## Membangun Ulang Konten

Konten halaman disusun oleh skrip Python di root repositori:

- `data.py` menyimpan data konten.
- `build.py` membaca data dan sumber di folder `src/`, lalu menghasilkan halaman.

```bash
python3 build.py
```

> **Catatan:** jalankan perintah ini dari root repositori. Sesuaikan langkah di atas bila `build.py` membutuhkan argumen atau dependensi tambahan.

Setelah build, periksa hasilnya secara lokal, lalu commit dan push perubahan.

## Deploy

Karena berupa situs statis, seluruh isi repositori dapat dipublikasikan langsung ke hosting statis, misalnya **Cloudflare Pages**, **GitHub Pages**, atau **Netlify**.

**Cloudflare Pages (contoh):**

1. Hubungkan repositori ini di dasbor Cloudflare Pages.
2. *Build command*: kosongkan (berkas sudah siap pakai).
3. *Build output directory*: `/` (root repositori).
4. Hubungkan domain kustom, misalnya `learn.enjhine.xyz`.

Berkas `_headers` otomatis dibaca oleh Cloudflare Pages dan Netlify untuk mengatur header keamanan dan cache.

## SEO, Feed, dan Verifikasi Situs

| Berkas | Fungsi |
|---|---|
| `robots.txt` | Mengatur akses crawler mesin pencari |
| `sitemap.xml` / `sitemap.txt` / `sitemap.html` | Peta situs untuk mesin pencari dan pengunjung |
| `rss.xml` / `atom.xml` | Feed pembaruan konten |
| `ads.txt` | Mendaftarkan penjual iklan yang diotorisasi |
| `BingSiteAuth.xml` | Verifikasi kepemilikan di Bing Webmaster Tools |
| `google510371859970acbf.html` | Verifikasi kepemilikan di Google Search Console |
| `yandex_288ee8070dd8330c.html` | Verifikasi kepemilikan di Yandex Webmaster |
| `site.webmanifest` | Manifest PWA (nama, ikon, warna tema) |
| `og-image.png` | Gambar pratinjau Open Graph |

> Jangan hapus atau ubah nama berkas verifikasi agar status kepemilikan situs tetap valid.

## Media Information

- [WAUMKM](https://www.waumkm.xyz) (waumkm.xyz)
- [AWDev](https://www.awdev.my.id) (awdev.my.id)
- [AWDev](https://www.awdev.eu.org) (awdev.eu.org)
- [Alhikmah](https://www.alhikmah.my.id) (alhikmah.my.id)
- [Alhikmah](https://www.alhikmah.eu.org) (alhikmah.eu.org)
- [Mikrodinet](https://www.mikrodinet.eu.org)
- [Fastsong](https://www.fastsong.eu.org)
- [Geturnet](https://geturnet.github.io)
- [Enjhine (GitHub)](https://enjhine.github.io)
- [Relmusic](https://relmusic.github.io)
- [Whellcolor](https://whellcolor.github.io)
- [Indoinves](https://indoinves.github.io)
- [Pawarta](https://pawarta.github.io)
- [Rumus Music](https://rumus-music.github.io)
- [AWDev Global Blog](https://awdevglobal.blogspot.com)

## Akses Site

| Layanan | Alamat |
|---|---|
| App | https://app.enjhine.xyz |
| CMS | https://cms.enjhine.xyz |
| Meta | https://meta.enjhine.xyz |
| Portal | https://portal.enjhine.xyz |
| Main site (www) | https://www.enjhine.xyz |
| AI | https://ai.enjhine.xyz |
| Blog | https://blog.enjhine.xyz |
| Docs | https://docs.enjhine.xyz |
| Home | https://enjhine.xyz |
| Link | https://link.enjhine.xyz |
| Shop | https://shop.enjhine.xyz |
| US | https://us.enjhine.xyz |
| Learn | https://learn.enjhine.xyz |
| Guide | https://guide.enjhine.xyz |
| Web | https://web.enjhine.xyz |
| Wiki | https://wiki.enjhine.xyz |
| Music | https://music.enjhine.xyz |
| Play | https://play.enjhine.xyz |
| Course | https://course.enjhine.xyz |
| Dev | https://dev.enjhine.xyz |
| Pages | https://pages.enjhine.xyz |

## Kontribusi

Saran, koreksi, dan perbaikan konten sangat diterima.

1. Fork repositori ini.
2. Buat cabang baru: `git checkout -b perbaikan-konten`
3. Lakukan perubahan, lalu commit: `git commit -m "Perbaiki materi ..."`
4. Push ke cabang Anda: `git push origin perbaikan-konten`
5. Buka Pull Request dengan deskripsi singkat perubahan Anda.

Untuk pertanyaan atau laporan masalah, gunakan [halaman kontak](https://learn.enjhine.xyz/contact.html) atau buka *Issue* di repositori ini.

## Lisensi

Hak cipta &copy; Enjhine. Seluruh hak dilindungi, kecuali dinyatakan lain pada halaman terkait.
Tambahkan berkas `LICENSE` bila Anda ingin menetapkan lisensi terbuka tertentu (misalnya MIT untuk kode dan CC BY 4.0 untuk konten).
