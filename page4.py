import streamlit as st

from market_data import DATA_SIMULASI, DATA_YAHOO

st.header("Metodologi dan sumber data")

st.subheader("Aset yang dibandingkan")
st.markdown(
    """
- **Emas:** harga futures emas (GC=F), dikonversi ke rupiah per gram
  menggunakan kurs USD/IDR. Nilai USD per troy ounce dibagi 31,1034768
  untuk mendapatkan harga per gram.
- **Saham:** Indeks Harga Saham Gabungan (IHSG, ^JKSE), dalam poin indeks.
- **Dolar:** kurs rupiah per dolar AS (USD/IDR); kenaikan nilai berarti rupiah
  melemah terhadap dolar.
"""
)

st.subheader("Cara membaca analisis")
st.markdown(
    """
1. Harga setiap seri dinormalisasi ke **indeks 100** pada observasi pertama.
   Ini membandingkan persentase perubahan, bukan nilai nominal atau risiko.
2. Data harian dapat diringkas menjadi mingguan atau bulanan dengan
   mengambil harga penutupan terakhir pada setiap periode.
3. Return adalah perubahan persentase harga dibandingkan observasi sebelumnya.
   Volatilitas tahunan dihitung dari simpangan baku return, disesuaikan dengan
   frekuensi observasi (252 hari, 52 minggu, atau 12 bulan).
4. Korelasi Pearson dihitung dari return pada frekuensi terpilih. Korelasi tidak
   membuktikan sebab-akibat.
5. Harga emas dikonversi dari USD per troy ounce ke rupiah per gram;
   kurs yang digunakan sama dengan seri USD/IDR yang ditampilkan.
"""
)

st.subheader("Sumber dan batasan")
st.markdown(
    f"""
- **{DATA_SIMULASI}:** data acak ber-seed tetap untuk demonstrasi. Data ini
  bukan harga historis atau rekomendasi investasi.
- **{DATA_YAHOO}:** data harian Yahoo Finance yang dimuat melalui `yfinance`;
  memerlukan koneksi internet dan ketersediaannya dapat berubah.
- IHSG adalah indeks harga, bukan portofolio yang dapat dibeli langsung; analisis
  ini tidak memasukkan biaya transaksi, pajak, atau semua faktor imbal hasil.
- Data mingguan dan bulanan menghaluskan fluktuasi jangka pendek.
  Data historis tidak menjamin kinerja masa depan.
"""
)

st.info(
    "Tujuan proyek ini adalah latihan pengolahan dan visualisasi data, bukan "
    "memberi saran untuk membeli atau menjual aset.",
    icon=":material/school:",
)

