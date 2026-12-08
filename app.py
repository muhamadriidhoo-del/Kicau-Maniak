import streamlit as st

from market_data import (
    ASSET_COLUMNS,
    DATA_SIMULASI,
    DATA_YAHOO,
    date_range_key,
    load_market_data,
    resample_prices,
)

st.set_page_config(
    page_title="Emas vs Saham vs Dolar",
    page_icon=":material/monitoring:",
    layout="wide",
)

st.title("Emas vs saham vs dolar", icon=":material/monitoring:", anchor=False)
st.caption("Dashboard pasar Indonesia · bandingkan tren, return, dan risiko aset.")

with st.sidebar:
    st.header("Pengaturan analisis")
    st.selectbox(
        "Sumber data",
        [DATA_SIMULASI, DATA_YAHOO],
        key="data_source",
    )
    st.segmented_control(
        "Rentang waktu",
        ["1 tahun", "3 tahun", "5 tahun", "Sejak 2020"],
        default="Sejak 2020",
        key="time_range",
    )
    st.segmented_control(
        "Frekuensi data",
        ["Daily", "Weekly", "Monthly"],
        default="Monthly",
        key="frequency",
    )
    st.pills(
        "Aset yang ditampilkan",
        ASSET_COLUMNS,
        selection_mode="multi",
        default=ASSET_COLUMNS,
        key="selected_assets",
    )

    source = st.session_state["data_source"]
    time_range = st.session_state["time_range"]
    frequency = st.session_state["frequency"]
    try:
        available_prices = resample_prices(
            load_market_data(source, time_range),
            frequency,
        )
    except ValueError as error:
        st.error(str(error), icon=":material/error:")
        st.stop()

    minimum_date = available_prices.index.min().date()
    maximum_date = available_prices.index.max().date()
    st.date_input(
        "Rentang tanggal",
        value=(minimum_date, maximum_date),
        min_value=minimum_date,
        max_value=maximum_date,
        key=date_range_key(source, time_range, frequency),
        format="DD/MM/YYYY",
    )
    st.caption(
        "Data simulasi dibuat untuk latihan. Pilih Yahoo Finance untuk mencoba "
        "data pasar historis melalui internet. Rentang 'Sejak 2020' dimulai "
        "pada 1 Januari 2020."
    )

page = st.navigation(
    [
        st.Page(
            "page1.py",
            title="Ringkasan",
            icon=":material/home:",
            help="Lihat indikator utama dan perbandingan kinerja aset dalam rentang tanggal terpilih.",
        ),
        st.Page(
            "page2.py",
            title="Data",
            icon=":material/table_view:",
            help="Jelajahi harga dan perubahan pada frekuensi terpilih, lalu unduh data CSV.",
        ),
        st.Page(
            "page3.py",
            title="Visualisasi",
            icon=":material/monitoring:",
            help="Bandingkan tren, return, volatilitas, dan korelasi aset yang dipilih.",
        ),
        st.Page(
            "page4.py",
            title="Metodologi",
            icon=":material/info:",
            help="Pelajari sumber data, perhitungan, asumsi, dan batasan analisis.",
        ),
    ],
    position="sidebar",
    expanded=True,
)

page.run()
