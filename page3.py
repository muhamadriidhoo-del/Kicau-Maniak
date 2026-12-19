import streamlit as st

from market_data import (
    DATA_YAHOO,
    GOLD,
    STOCK,
    USD,
    annualized_volatility,
    get_selected_prices,
    indexed_prices,
    period_returns,
    price_chart_spec,
    returns_chart_spec,
)

st.header("Analisis visual", icon=":material/analytics:")
prices = get_selected_prices()
if st.session_state.get("data_source") == DATA_YAHOO:
    source_urls = {
        GOLD: "[Emas (GC=F)](https://finance.yahoo.com/quote/GC=F/)",
        STOCK: "[IHSG (^JKSE)](https://finance.yahoo.com/quote/%5EJKSE/)",
        USD: "[USD/IDR](https://finance.yahoo.com/quote/USDIDR=X/)",
    }
    source_links = " · ".join(source_urls[asset] for asset in prices.columns)
    st.markdown(f"Sumber data: {source_links} — Yahoo Finance.")
else:
    st.caption(
        "Sumber data: simulasi edukasi offline; nilainya ilustratif, bukan "
        "harga historis pasar."
    )
frequency = st.session_state.get("frequency", "Monthly")
analysis_view = st.segmented_control(
    "Jenis analisis",
    ["Kinerja relatif", "Return", "Volatilitas", "Korelasi"],
    default="Kinerja relatif",
    key="analysis_view",
)
chart_type = "line"
if analysis_view in ("Kinerja relatif", "Return"):
    chart_form = st.segmented_control(
        "Bentuk grafik",
        ["Garis", "Area", "Batang"],
        default="Garis",
        key="chart_form",
        help="Pilih cara menampilkan seri data pada grafik.",
    )
    chart_type = {"Garis": "line", "Area": "area", "Batang": "bar"}[chart_form]

if analysis_view == "Kinerja relatif":
    st.subheader("Kinerja relatif", icon=":material/show_chart:")
    st.caption(
        "Sumbu X menunjukkan tanggal dan sumbu Y menunjukkan indeks kinerja. "
        "Setiap aset dimulai dari 100; nilai 110 berarti naik 10% sejak awal "
        "periode, bukan harga nominal. Indeks lebih tinggi berarti kenaikan "
        "relatif yang lebih besar."
    )
    with st.container(border=True):
        st.echarts_chart(
            price_chart_spec(indexed_prices(prices), chart_type=chart_type),
            height=430,
            alt="Perbandingan kinerja relatif aset dengan titik awal indeks 100",
        )
elif analysis_view == "Return":
    st.subheader(f"Return · {frequency}", icon=":material/trending_up:")
    st.caption(
        "Grafik menunjukkan perubahan persentase dibanding observasi sebelumnya. "
        "Di atas garis 0 berarti naik dan di bawahnya berarti turun; untuk "
        "USD/IDR, return positif berarti rupiah melemah terhadap dolar."
    )
    returns = period_returns(prices)
    if returns.empty:
        st.info("Belum cukup observasi untuk menghitung return.")
    else:
        with st.container(border=True):
            st.echarts_chart(
                returns_chart_spec(returns, chart_type=chart_type),
                height=430,
                alt="Perubahan persentase aset per periode terpilih",
            )
elif analysis_view == "Volatilitas":
    st.subheader("Volatilitas return", icon=":material/waves:")
    if len(prices) < 3:
        st.info("Perlu setidaknya tiga observasi harga untuk menghitung volatilitas.")
    else:
        volatility = annualized_volatility(prices, frequency)
        st.caption(
            f"Tinggi batang menunjukkan besar-kecilnya fluktuasi return tahunan "
            f"(simpangan baku return {frequency} yang disetahunkan). Batang "
            "lebih tinggi berarti perubahan historis lebih berfluktuasi, bukan "
            "menunjukkan arah kenaikan atau penurunan."
        )
        with st.container(border=True):
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis", "valueFormatter": "%.2f%%"},
                    "dataset": {"source": volatility},
                    "grid": {"left": 65, "right": 24, "top": 30, "bottom": 55},
                    "xAxis": {"type": "category", "name": "Aset"},
                    "yAxis": {
                        "type": "value",
                        "name": "Volatilitas tahunan (%)",
                        "axisLabel": {"formatter": "%.0f%%"},
                    },
                    "series": [
                        {
                            "type": "bar",
                            "encode": {
                                "x": "Aset",
                                "y": "Volatilitas tahunan (%)",
                            },
                            "label": {
                                "show": True,
                                "position": "top",
                                "formatter": "{c}%",
                            },
                        },
                    ],
                },
                height=360,
                alt="Perbandingan volatilitas tahunan return untuk aset terpilih",
            )
        st.dataframe(
            volatility,
            hide_index=True,
            column_config={
                "Volatilitas per periode (%)": st.column_config.NumberColumn(
                    "Volatilitas per periode (%)", format="%.2f%%"
                ),
                "Volatilitas tahunan (%)": st.column_config.NumberColumn(
                    "Volatilitas tahunan (%)", format="%.2f%%"
                ),
            },
            alt="Tabel volatilitas per periode dan tahunan untuk setiap aset",
        )
elif analysis_view == "Korelasi":
    st.subheader("Korelasi return", icon=":material/grid_on:")
    returns = prices.pct_change(fill_method=None).dropna(how="all")
    if len(prices.columns) < 2:
        st.info("Pilih setidaknya dua aset untuk membandingkan korelasi.")
    elif len(returns) < 2:
        st.info("Belum cukup observasi untuk menghitung korelasi return.")
    else:
        correlation = returns.corr().round(2)
        st.caption(
            f"Setiap kotak membandingkan return dua aset pada frekuensi "
            f"{frequency}. Warna merah dan nilai mendekati +1 berarti gerak "
            "cenderung searah; biru dan nilai mendekati -1 berarti cenderung "
            "berlawanan; warna netral mendekati 0 berarti hubungan linear lemah."
        )
        st.echarts_chart(
            {
                "tooltip": {"position": "top"},
                "dataset": {
                    "source": correlation.rename_axis("Aset 1")
                    .reset_index()
                    .melt(
                        id_vars="Aset 1",
                        var_name="Aset 2",
                        value_name="Korelasi",
                    )
                },
                "grid": {"left": 145, "right": 30, "top": 20, "bottom": 90},
                "xAxis": {
                    "type": "category",
                    "name": "Aset",
                    "splitArea": {"show": True},
                },
                "yAxis": {
                    "type": "category",
                    "name": "Aset",
                    "splitArea": {"show": True},
                },
                "visualMap": {
                    "min": -1,
                    "max": 1,
                    "calculable": False,
                    "orient": "horizontal",
                    "left": "center",
                    "bottom": 10,
                    "inRange": {"color": ["#5470c6", "#f7f7f7", "#ee6666"]},
                },
                "series": [
                    {
                        "type": "heatmap",
                        "encode": {
                            "x": "Aset 2",
                            "y": "Aset 1",
                            "value": "Korelasi",
                            "tooltip": ["Korelasi"],
                        },
                        "label": {
                            "show": True,
                            "formatter": "{@Korelasi}",
                        },
                    }
                ],
            },
            height=390,
            alt="Heatmap korelasi return antara aset yang dipilih",
        )
        st.dataframe(
            correlation,
            column_config={
                column: st.column_config.NumberColumn(column, format="%.2f")
                for column in correlation.columns
            },
            alt="Matriks korelasi return antar-aset",
        )
        st.caption("Korelasi tidak membuktikan hubungan sebab-akibat.")

