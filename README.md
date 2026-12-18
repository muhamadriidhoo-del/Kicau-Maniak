# Emas vs saham vs dolar

[Aplikasi Streamlit](https://kicau-maniak-mgnvjf6cmftterm2b2mse2.streamlit.app) ini membandingkan harga emas, IHSG, dan kurs USD/IDR, serta 
menampilkan kinerja relatif, return, volatilitas, dan korelasi.

## Anggota kelompok

1. [Muhamad Ridho](https://www.instagram.com/mhmdrdho0_?gwpx=MXFpd21sNzloaDQxbA==)
2. [Rasya Carissa Adara] (https://www.instagram.com/rsyacarissa?knvt=azJhMDB1bXhtejg0&utm_source=qr)
3. ....

## Menjalankan aplikasi

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Di sidebar, pilih rentang waktu dan sumber data:

- Rentang tersedia dari **1, 3, atau 5 tahun terakhir**, atau **Sejak 2020**
  (dimulai pada 1 Januari 2020).
- **Simulasi edukasi (offline)** bekerja tanpa koneksi internet. Angkanya
  ilustratif dan bukan harga historis.
- **Yahoo Finance (online)** mengambil harga harian GC=F, ^JKSE, dan USD/IDR
  melalui `yfinance`; pilihan ini memerlukan koneksi internet.

Analisis dapat dibatasi dengan rentang tanggal dan frekuensi **Daily**, **Weekly**,
atau **Monthly**. Pilih satu atau lebih aset untuk ditampilkan.

## Isi analisis

- Ringkasan perubahan terakhir dan kinerja kumulatif ternormalisasi ke indeks 100.
- Tabel harga serta return pada frekuensi terpilih, dengan unduhan CSV.
- Visualisasi kinerja relatif, return, volatilitas tahunan, dan korelasi.
- Pilihan bentuk grafik garis, area, atau batang untuk kinerja relatif dan return.
- Halaman metodologi yang menjelaskan konversi harga emas ke rupiah dan batasan
  interpretasi.

Harga emas Yahoo Finance dalam USD per troy ounce dikalikan dengan kurs USD/IDR
lalu dibagi 31,1034768 untuk mendapatkan estimasi rupiah per gram. Data frekuensi lebih rendah
dibentuk dari harga penutupan terakhir pada setiap periode. Nilai mentah emas,
IHSG, dan kurs memakai satuan berbeda, sehingga perbandingan kinerjanya memakai
persentase perubahan, bukan membandingkan nominal secara langsung.
