# PRD Sistem Pendukung Keputusan (SPK) Skrining Risiko Jatuh Lansia DM (Versi Final – Mode Demonstrasi)

**Tanggal:** 3 Desember 2026

**Pemilik Produk:** @Fuad

**Status:** Final (Disesuaikan untuk Keperluan Demonstrasi & Akademik)

## 1. Ringkasan Eksekutif

Aplikasi web ini merupakan Sistem Pendukung Keputusan (SPK) berbasis web untuk menyaring risiko jatuh pada lansia dengan diabetes melitus (DM). Pengguna memasukkan 10 nilai kriteria klinis dan fisik satu lansia, lalu sistem menghitung skor **Weighted Product (**$V$**)**, probabilitas **Random Forest (**$P_{\text{RF}}$**)**, kategori akhir (**Risiko Tinggi** atau **Risiko Rendah**), serta peringkat dibandingkan dengan 412 data lansia pada dataset.

Dokumen ini disusun berdasarkan artikel *Sistem Pendukung Keputusan Skrining Risiko Jatuh pada Lansia dengan Diabetes Melitus Menggunakan Metode Weighted Product dan Random Forest* (Andinha, Masyrafiyah, & Fadhyah; Universitas Negeri Makassar) serta dataset `DATA_KUANTITATIF_ACAK_10fitur.csv`.

* **Konteks Penggunaan:** Sistem dirancang khusus untuk **demonstrasi akademik/penelitian**, terbuka langsung tanpa mekanisme autentikasi atau *login* pengguna.

* **Target Pengguna Demo:** Penguji, dosen, peneliti, dan tenaga kesehatan yang mensimulasikan skrining lansia.

* **Nilai Utama:** Skrining instan, transparansi bobot dan perhitungan matematis, serta pemeringkatan prioritas lansia secara *real-time*.

* **Arsitektur Produk:** Antarmuka web statis (HTML5, CSS3, JavaScript) dengan gaya visual **Flat Claymorphism (tanpa bayangan)** yang terhubung ke layanan *backend* ringan Python (FastAPI + scikit-learn) untuk menjamin hasil identik dengan model penelitian.

* **Batasan Klinis:** Sistem berfungsi murni sebagai **alat bantu demonstrasi dan pendukung keputusan**, bukan alat diagnosis medis.

## 2. Latar Belakang dan Masalah

Penilaian risiko jatuh pada lansia penderita DM umumnya dilakukan secara terpisah antara pengamatan klinis dan instrumen skrining manual, padahal DM berdampak langsung pada neuropati perifer, penurunan kekuatan otot, dan gangguan keseimbangan tubuh. Prevalensi DM di Indonesia sendiri mencapai 11,3% pada tahun 2023.

Penelitian rujukan menggabungkan metode **Random Forest (RF)** untuk menurunkan bobot objektif kriteria (*feature importance*) dan **Weighted Product (WP)** untuk menghasilkan skor serta peringkat risiko.

**Masalah yang diselesaikan pada demonstrasi sistem:**

1. Mengintegrasikan 10 indikator klinis dan fisik ke dalam satu alur perhitungan otomatis.

2. Menyajikan transparansi alasan prediksi melalui bobot kriteria dan perbandingan nilai terskala.

3. Menyediakan daftar peringkat prioritas dari 412 lansia berdasarkan tingkat risiko tertinggi.

4. Meminimalkan risiko terlewatnya lansia berisiko tinggi (*false negative*) menggunakan aturan gabungan logika OR antara WP dan RF.

## 3. Tujuan, Keputusan Teknis, dan Metrik Keberhasilan

### Keputusan Arsitektur & Lingkup (Terkunci untuk Demo)

* **Tanpa Login & Tanpa Penyimpanan Sesi Pasien:** Seluruh halaman dan fitur dapat diakses langsung saat aplikasi dibuka. Data input simulasi diproses secara *stateless* (tidak disimpan ke basis data permanen).

* **Metode Utama:** Menggunakan **WP dengan bobot Random Forest (**$\theta = 0{,}4126$**)** sebagai skema utama sesuai judul dan kontribusi utama artikel, sambil tetap menampilkan perbandingan dengan RF mandiri dan WP bobot sama rata ($\theta = 0{,}4016$).

* **Ambang Klasifikasi RF:** Menggunakan probabilitas mayoritas standar $P_{\text{RF}} \ge 0{,}5$ (minimal 25 dari 50 pohon memilih Risiko Tinggi).

* **Arsitektur Sistem:** HTML/CSS/JS + API Python (FastAPI) agar eksekusi `RandomForestClassifier` menggunakan pustaka `scikit-learn` yang persis sama dengan tahap pelatihan.

* **Konsep Visual UI:** Menerapkan gaya **Claymorphism** (sudut membulat besar, bentuk elemen empuk/tactile, dan kontras permukaan berlapis) dengan **palet warna pastel lembut (soft colors)** serta **tanpa menggunakan efek bayang-bayangan (`box-shadow: none` / `text-shadow: none`)** agar tampilan bersih, ringan, dan ramah mata.

### Metrik Keberhasilan

| Tujuan | Metrik | Target | 
| ----- | ----- | ----- | 
| **Reproduksibilitas Kasus Ekstrem (Tinggi)** | Hasil hitung profil data ke-301 | $V = 0{,}2802$, $P_{\text{RF}} = 98{,}6\%$, Risiko Tinggi, peringkat 1 (toleransi $V \pm 0{,}0001$) | 
| **Reproduksibilitas Kasus Ekstrem (Rendah)** | Hasil hitung profil data ke-397 | $V = 0{,}7198$, $P_{\text{RF}} = 0{,}5\%$, Risiko Rendah, peringkat 412 | 
| **Reproduksibilitas Kasus Tipikal** | Hasil hitung nilai median seluruh kriteria | $V = 0{,}4618$, $P_{\text{RF}} = 6{,}4\%$, Risiko Rendah | 
| **Sensitivitas Deteksi (Recall)** | *Recall* kelas Risiko Tinggi pada 83 data uji | $\ge 82{,}35\%$ pada aturan gabungan (WP atau RF) | 
| **Validasi Input** | Penolakan input kosong atau di luar rentang min–maks | 100% skenario *black-box* lulus dengan pesan spesifik per kriteria | 
| **Kecepatan Respon** | Waktu dari klik tombol **Hitung** hingga hasil tampil | $\le 2$ detik | 

**Di luar cakupan (Out of Scope):** Sistem *login*/manajemen akun, penyimpanan rekam medis pasien, integrasi sensor perangkat keras (IMU), serta fitur *retraining* model mandiri melalui antarmuka web.

## 4. Aktor dan Skenario Demonstrasi

Karena tidak menggunakan sistem *login*, seluruh fitur tersedia terbuka melalui bilah navigasi utama:

1. **Simulasi Skrining Individu (Halaman Perhitungan):** Pengguna mengisi 10 parameter lansia secara manual atau menekan tombol **Isi Contoh** (Data ke-301, Data ke-397, atau Nilai Median) untuk mendemonstrasikan respons sistem secara cepat. Sistem memvalidasi rentang, menskalakan nilai ke rentang 1–5, lalu menampilkan kategori akhir, skor $V$, probabilitas $P_{\text{RF}}$, dan posisi peringkat dibandingkan 412 data.

2. **Eksplorasi Dataset (Halaman Data Lengkap):** Pengguna memuat 412 data lansia dari basis data SQLite, mencari baris tertentu, mengurutkan kolom, serta melihat lencana kategori risikonya.

3. **Evaluasi Metode & Prioritas (Halaman WP & Random Forest):** Pengguna meninjau bobot *feature importance*, membandingkan performa 3 konfigurasi metode (*confusion matrix*, akurasi, *precision*, *recall*, *F1-score*), dan memfilter daftar peringkat prioritas lansia.

## 5. Spesifikasi Dataset dan Kriteria

Dataset terdiri atas **412 baris data lansia** tanpa nilai kosong maupun duplikat, mencakup **10 kriteria numerik (C1–C10)**. Rentang minimum dan maksimum di bawah ini digunakan sebagai batas validasi formulir:

| Kode | Nama Kriteria (CSV) | Jenis | Bobot RF ($w_j$) | Min | Median | Maks | Satuan / Keterangan | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| **C1** | `Age` | Cost | 0,1422 | 60 | 66 | 82 | Tahun | 
| **C2** | `FES_I` | Cost | 0,0558 | 7 | 11 | 24 | Skor ketakutan jatuh (7–28) | 
| **C3** | `Duration_DM` | Cost | 0,1389 | 5 | 8 | 20 | Tahun menderita DM | 
| **C4** | `HBA1C` | Cost | 0,0479 | 4,2 | 7,7 | 12,7 | Kadar HbA1c (%) | 
| **C5** | `Numb_falling` | Cost | 0,0476 | 0 | 1 | 3 | Frekuensi jatuh (kali) | 
| **C6** | `pain_NRS` | Cost | 0,0666 | 4 | 6 | 8 | Skala nyeri numerik (0–10) | 
| **C7** | `DPN_level` | Cost | 0,1124 | 0 | 2 | 4,5 | Tingkat neuropati perifer | 
| **C8** | `Muscle_strength` | Benefit | 0,0408 | 10,1 | 15,28 | 26 | Skor kekuatan otot | 
| **C9** | `TUG` | Cost | 0,1902 | 8,76 | 14,39 | 24,64 | Detik (*Timed Up and Go*) | 
| **C10** | `CTSIB_TOT` | Benefit | 0,1575 | 51,6 | 85,2 | 116,62 | Skor keseimbangan sensorik | 

* **Arah Kriteria:** 8 kriteria bertipe **Cost** (semakin tinggi nilai, semakin tinggi risiko jatuh) dan 2 kriteria bertipe **Benefit** (`Muscle_strength` dan `CTSIB_TOT`, semakin tinggi nilai, semakin baik kondisi fisik).

* **Pembentukan Label Awal:** Karena dataset CSV tidak memiliki label bawaan, skrip pelatihan membentuk label menggunakan rata-rata *z-score* seluruh 10 kriteria (disesuaikan arah *cost/benefit*), lalu menetapkan 20% terburuk (83 lansia) sebagai **Risiko Tinggi (1)** dan 329 lansia lainnya sebagai **Risiko Rendah (0)**.

## 6. Logika Matematis SPK

### Tahap Pelatihan Offline (`train.py`)

1. **Pembagian Data:** Stratified split 80:20 (`random_state=42`) menghasilkan 329 data latih (66 Risiko Tinggi) dan 83 data uji (17 Risiko Tinggi, 66 Risiko Rendah). Nilai $x_{\min,j}$ dan $x_{\max,j}$ dikunci dari data latih.

2. **Model Random Forest:** Dilatih menggunakan *stratified 5-fold cross-validation* dengan `class_weight='balanced'`, menghasilkan konfigurasi optimal: `n_estimators=50`, `max_depth=None`, `min_samples_leaf=3` (rata-rata F1 CV = 0,777).

3. **Ekstraksi Bobot & Ambang (**$\theta$**):** Nilai *feature importance* Gini dinormalisasi menjadi $w_j$ ($\sum w_j = 1$). Pencarian ambang pada data latih menghasilkan $\theta = 0{,}4126$ untuk WP bobot RF dan $\theta = 0{,}4016$ untuk WP bobot sama rata ($w_j = 1/10$).

### Tahap Inferensi Skrining (Real-Time)

1. **Penskalaan Min-Max ke Rentang** $[1, 5]$**:**
   

   $$
   x'_{ij} = 1 + 4 \times \frac{x_{ij} - x_{\min,j}}{x_{\max,j} - x_{\min,j}}
   $$

   
   Nilai yang berada di luar batas data latih dipotong (*clipping*) ke batas minimum 1 atau maksimum 5.

2. **Perhitungan Vektor** $S_i$ **(Weighted Product):**
   

   $$
   S_i = \prod_{j=1}^{10} \left(x'_{ij}\right)^{s_j \cdot w_j}
   $$

   
   dengan $s_j = +1$ untuk kriteria *Benefit* (C8, C10) dan $s_j = -1$ untuk kriteria *Cost* (C1–C7, C9).

3. **Normalisasi Skor Akhir** $V_i$**:**
   

   $$
   V_i = \frac{S_i}{S_{\max}}, \qquad S_{\max} = 5^{\,w_8 + w_{10}} = 1{,}3759
   $$

   
   Nilai $V_i$ berada di kisaran $0{,}2$ hingga $1{,}0$. Semakin kecil nilai $V_i$, semakin tinggi risiko jatuh. Peringkat dihitung dengan menyisipkan nilai $V_i$ lansia ke dalam daftar 412 skor $V$ terurut menaik (peringkat 1 = $V$ terkecil).

4. **Probabilitas Random Forest (**$P_{\text{RF}}$**):**
   

   $$
   P_{\text{RF}}(x) = \frac{1}{50} \sum_{t=1}^{50} h_t(x)
   $$

   
   yang merepresentasikan proporsi pohon keputusan yang memprediksi kelas Risiko Tinggi.

5. **Aturan Keputusan Gabungan:**
   

   $$
   \text{Kategori Akhir} = \begin{cases} \text{Risiko Tinggi}, & \text{jika } V_i < 0{,}4126 \text{ atau } P_{\text{RF}} \ge 0{,}50 \\ \text{Risiko Rendah}, & \text{selainnya} \end{cases}
   $$

## 7. Kebutuhan Fungsional (Disesuaikan untuk Demonstrasi)

| ID | Kebutuhan Fungsional | Prioritas | Catatan Implementasi Demo | 
| ----- | ----- | ----- | ----- | 
| **F1** | Formulir input 10 kriteria (C1–C10) lengkap dengan satuan dan rentang valid | **P0** | Mendukung input desimal titik maupun koma | 
| **F2** | Validasi input sisi klien & server (menolak kolom kosong/di luar rentang) | **P0** | Menampilkan pesan galat spesifik di bawah kolom terkait | 
| **F3** | Mesin hitung skala 1–5, skor $S$, skor $V$, $P_{\text{RF}}$, kategori, dan peringkat | **P0** | Modul tunggal agar konsisten dengan pelatihan | 
| **F4** | Kartu hasil skrining: lencana kategori, $V$, $\theta$, $P_{\text{RF}}$, peringkat "ke-X dari 413", dan rincian tabel per kriteria | **P0** | Menyertakan penjelasan jika hasil WP dan RF berbeda | 
| **F5** | Tombol isi otomatis profil contoh (**Data ke-301**, **Data ke-397**, **Nilai Median**) | **P0** | Dinaikkan ke **P0** untuk mempercepat skenario demo | 
| **F6** | Halaman **Data Lengkap**: tabel 412 lansia dengan pencarian, pengurutan kolom, paginasi, dan tombol **Muat data dari database** | **P0** | Mengambil data dari SQLite (`spk.db`) | 
| **F7** | Halaman **WP & Random Forest**: tabel bobot, tabel perbandingan metrik 3 konfigurasi, dan peringkat 412 lansia | **P0** | Menampilkan *confusion matrix* dan metrik uji | 
| **F8** | Filter peringkat: *Semua*, *Hanya Risiko Tinggi (*$V < \theta$*)*, dan *Hanya Risiko Rendah (*$V \ge \theta$*)* | **P0** | Memperbaiki salah ketik artikel ("V < 0" menjadi "V < $\theta$") | 
| **F9** | Visualisasi grafik batang bobot kriteria dan grafik sebaran skor $V$ dengan garis batas $\theta$ | **P1** | Menggunakan Chart.js dengan palet warna pastel | 
| **F10** | Penjelasan 3 kriteria teratas yang paling memperburuk skor risiko lansia | **P1** | Dihitung dari kontribusi pangkat kriteria individual | 
| **F11** | Ekspor hasil peringkat ke CSV dan tombol cetak hasil skrining | **P1** | Tanpa menyimpan data ke server | 
| **F12** | Halaman **Metodologi**: ringkasan rumus, parameter model (`model_config.json`), keterbatasan dataset, dan peringatan non-diagnosis | **P1** | Transparansi akademik untuk penguji | 

*(Catatan: Fitur penyimpanan riwayat pasien, login pengguna, dan unggah CSV retraining dihapus sepenuhnya dari cakupan).*

## 8. Antarmuka Pengguna (UI), Gaya Visual, dan Struktur Proyek

### Spesifikasi Desain Visual: Flat Claymorphism (Soft & Shadowless)
Untuk menciptakan tampilan aplikasi kesehatan yang ramah, menenangkan, dan modern selama demonstrasi, seluruh antarmuka wajib mengikuti pedoman gaya **Claymorphism tanpa bayangan**:

* **Bentuk & Geometri Clay (Tactile & Rounded):**
  * Menggunakan sudut membulat ekstra besar (*pill* dan *super-rounded corners*): `border-radius: 24px` hingga `32px` pada kartu kontainer utama, `16px` pada kolom input, dan `999px` (kapsul) pada tombol aksi serta lencana status.
  * Memberikan kesan volume/kedalaman *clay* murni melalui **perbedaan warna lapisan (color layering)** dan **garis tepi lembut tebal (`border: 2px` hingga `3px` solid berwarna pastel senada yang sedikit lebih gelap/terang)**, bukan dari efek bayangan.
* **Larangan Efek Bayangan (Zero Shadow Rule):**
  * Seluruh elemen UI **tidak boleh menggunakan `box-shadow`, `drop-shadow`, maupun `text-shadow`** (`box-shadow: none !important`). Pemisahan antar elemen mengandalkan kontras warna latar belakang dan ketebalan garis tepi yang halus.
* **Palet Warna Soft Pastel:**
  * **Latar Belakang Utama (Canvas):** Putih gading lembut / *Soft Alabaster* (`#F7F9FC`) atau biru sangat muda (`#F0F4F8`).
  * **Permukaan Kartu (Clay Surface):** Putih hangat (`#FFFFFF`) dengan tepi biru-abu lembut (`#DCE5F2`).
  * **Aksen Utama (Primary Action):** Biru pastel lembut / *Soft Periwinkle* (`#6C8EEF`) dengan teks putih (`#FFFFFF`) dan tepi `#5A7CE0`.
  * **Aksen Sekunder / Preset:** Ungu lavender muda (`#EFEBFD` dengan teks `#5B4B9E`) dan biru langit pucat (`#E6F0FD` dengan teks `#2B5B9E`).
  * **Status Risiko Tinggi:** Merah koral pastel lembut (`#FFE5E8` untuk latar lencana/kartu, tepi `#FFB8C1`, dan teks merah tua `#A61B2B` agar tetap kontras dan mudah dibaca).
  * **Status Risiko Rendah:** Hijau mint pastel lembut (`#E2F6EC` untuk latar lencana/kartu, tepi `#AEE5CA`, dan teks hijau tua `#146C43`).
  * **Teks Utama & Sekunder:** Abu-abu arang lembut (`#2D3748`) untuk teks utama dan abu-abu batu (`#64748B`) untuk label pendukung (menghindari hitam pekat `#000000` agar selaras dengan nuansa *soft*).
* **Interaksi Mikro (Micro-interactions):**
  * Efek *hover* dan *focus* pada tombol maupun kolom input diwujudkan melalui transisi perubahan warna latar yang lebih cerah/pekat serta penebalan garis tepi (`border-color`), disertai skala transisi halus (`transform: scale(0.99)` saat diklik) tanpa memunculkan bayangan.

### Halaman Web (Tanpa Halaman Login)

Navigasi atas berbentuk kapsul mengambang (*floating pill navbar* tanpa bayangan) yang langsung mengarah ke 4 halaman statis:

1. **`index.html` (Perhitungan):** Tata letak dua kolom—formulir 10 kriteria + tombol preset contoh di kiri; kartu hasil kategori *clay*, indikator teknis ($V, \theta, P_{\text{RF}}$, peringkat), serta tabel rincian skala & bobot di kanan.

2. **`data.html` (Data Lengkap):** Tombol **Muat Data dari Database**, bilah pencarian kapsul, tabel 412 lansia dengan sudut membulat, paginasi, lencana warna pastel + teks (`Risiko Tinggi` merah lembut, `Risiko Rendah` hijau mint lembut), dan ekspor CSV.

3. **`wp-rf.html` (WP & Random Forest):** Grafik batang pastel dan tabel bobot C1–C10, tabel evaluasi 3 konfigurasi (WP+Bobot RF, Random Forest, WP Sama Rata), serta tabel peringkat prioritas dengan tombol filter kapsul.

4. **`about.html` (Metodologi):** Kartu-kartu *clay* terpisah yang menjelaskan alur penelitian, rumus matematis, parameter terlatih, serta catatan keterbatasan data demonstrasi.

### Aturan Tampilan & Aksesibilitas

* **Aksesibilitas Warna:** Status risiko tidak boleh hanya mengandalkan warna pastel; wajib disertai teks eksplisit **"Risiko Tinggi"** atau **"Risiko Rendah"** serta ikon indikator yang jelas.

* **Banner Demonstrasi:** Setiap halaman menampilkan catatan kaki/header ringkas dalam wadah *clay* berwarna kuning krem lembut (`#FFF8E6`) bahwa sistem merupakan purwarupa demonstrasi penelitian dan bukan alat diagnosis medis.

* **Penjelasan Konflik Metode:** Jika $V \ge \theta$ (WP Rendah) tetapi $P_{\text{RF}} \ge 0{,}5$ (RF Tinggi) atau sebaliknya, tampilkan kotak info pastel: *"Kategori akhir ditetapkan Risiko Tinggi karena salah satu metode mendeteksi risiko tinggi (aturan pencegahan false negative)."*

### Struktur Direktori & Endpoint API

```
spk-risiko-jatuh/
├── web/
│   ├── index.html          # Halaman utama Perhitungan & Simulasi
│   ├── data.html           # Halaman Data Lengkap (412 data)
│   ├── wp-rf.html          # Halaman Perbandingan Metode & Peringkat
│   ├── about.html          # Halaman Metodologi & Parameter
│   ├── css/style.css       # Gaya Flat Claymorphism (soft pastel, tanpa shadow)
│   └── js/
│       ├── api.js          # Komunikasi ke FastAPI
│       ├── validate.js     # Validasi rentang C1-C10 & preset contoh
│       └── charts.js       # Grafik bobot & distribusi V (Chart.js warna pastel)
├── api/
│   ├── main.py             # Aplikasi FastAPI (CORS aktif, tanpa auth)
│   ├── scoring.py          # Fungsi penskalaan, WP, dan inferensi RF
│   └── schemas.py          # Validasi Pydantic 10 fitur
├── training/
│   └── train.py            # Pembentukan label, split, CV, ekspor model & SQLite
├── data/
│   ├── DATA_KUANTITATIF_ACAK_10fitur.csv
│   └── spk.db              # Basis data SQLite berisi 412 baris & skor pra-hitung
├── model/
│   ├── rf_model.joblib     # Model Random Forest terlatih (50 pohon)
│   └── model_config.json   # x_min, x_max, bobot, theta, S_max, metrik uji
└── tests/
    ├── test_scoring.py     # Uji unit kesamaan dengan hasil artikel
    └── test_api.py         # Uji integrasi endpoint API
```

**Endpoint API Publik (Tanpa Token/Auth):**

* `POST /api/screen` — Menerima 10 nilai kriteria, mengembalikan nilai skala 1–5, skor $S$, skor $V$, $\theta$, $P_{\text{RF}}$, kategori akhir, 3 faktor dominan, dan peringkat dari 413 data.

* `GET /api/elderly?category=all|high|low` — Mengembalikan daftar 412 data lansia beserta skor $V$, $P_{\text{RF}}$, kategori, dan peringkat dari SQLite.

* `GET /api/model` — Mengembalikan isi `model_config.json` (bobot, $\theta$, $S_{\max}$, rentang kriteria, dan tabel perbandingan performa 3 konfigurasi).

## 9. Rencana Pengujian & Mitigasi Risiko Demonstrasi

### Skenario Uji Wajib (Black-Box & Otomatis)

1. **Uji Kasus Ekstrem & Tipikal:** Memverifikasi output API dan UI untuk **Data ke-301** ($V=0{,}2802$, $P_{\text{RF}}=98{,}6\%$, Peringkat 1), **Data ke-397** ($V=0{,}7198$, $P_{\text{RF}}=0{,}5\%$, Peringkat 412), dan **Nilai Median** ($V=0{,}4618$, $P_{\text{RF}}=6{,}4\%$, Risiko Rendah).

2. **Uji Validasi Formulir:** Mengosongkan satu kolom atau memasukkan angka di luar rentang (misalnya `Age = 50` atau `TUG = 30`) harus memblokir pengiriman dan memunculkan pesan galat di bawah kolom terkait.

3. **Uji Pembandingan Metode:** Memastikan angka pada halaman *WP & Random Forest* cocok dengan Tabel 4 artikel: WP+Bobot RF (F1 75,00%), Random Forest (F1 82,35%), dan WP Bobot Sama Rata (F1 87,50%).

4. **Uji Visual & Aksesibilitas UI:** Memastikan seluruh elemen antarmuka menggunakan sudut membulat khas *claymorphism*, palet warna pastel lembut yang kontrasnya terbaca jelas, serta bebas dari properti `box-shadow` atau `text-shadow` di seluruh resolusi layar.

### Catatan Keterbatasan untuk Dijelaskan Saat Demonstrasi

* **Label Sintetis Berbasis Z-Score:** Label risiko tinggi dibentuk dari skor komposit 10 kriteria pada dataset yang sama, bukan dari observasi kejadian jatuh klinis jangka panjang.

* **Performa Bobot Sama Rata vs Bobot RF:** WP bobot sama rata mencatat F1-score lebih tinggi (87,50%) dibanding WP bobot RF (75,00%) karena pembentukan label awal menggunakan pembobotan rata untuk seluruh fitur. Halaman perbandingan metode disiapkan khusus agar hal ini dapat dijelaskan secara transparan selama demonstrasi.