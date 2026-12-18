import streamlit as st

from market_data import (
    DATA_SIMULASI,
    get_selected_prices,
    indexed_prices,
    price_chart_spec,
)

st.header("Ringkasan pasar", icon=":material/space_dashboard:")
st.caption(
    "Bandingkan perubahan relatif emas, IHSG, dan nilai tukar rupiah terhadap dolar."
)

prices = get_selected_prices()
first = prices.iloc[0]
latest = prices.iloc[-1]
previous = prices.iloc[-2]
frequency = st.session_state.get("frequency", "Monthly")
st.badge(f"{prices.index.min():%d %b %Y} — {prices.index.max():%d %b %Y}", icon=":material/calendar_month:")
st.badge(f"Frekuensi: {frequency}", icon=":material/schedule:")

columns = st.columns(len(prices.columns))
for column, asset in zip(columns, prices.columns):
    change = (latest[asset] / previous[asset] - 1) * 100
    if asset.startswith("Emas"):
        value = f"Rp{latest[asset]:,.0f}/gram"
    elif asset.startswith("IHSG"):
        value = f"{latest[asset]:,.0f} poin"
    else:
        value = f"Rp{latest[asset]:,.0f}/USD"
    column.metric(
        asset,
        value,
        f"{change:+.2f}% dari periode sebelumnya",
        border=True,
        help=f"Perubahan dari observasi {frequency} sebelumnya.",
    )

indexed = indexed_prices(prices)
returns = latest / first - 1
best_asset = returns.idxmax()
with st.container(border=True):
    st.subheader("Perbandingan kinerja", icon=":material/show_chart:")
    st.caption(
        "Setiap seri dimulai dari indeks 100 agar persentase perubahan dapat "
        "dibandingkan meskipun satuan harga aset berbeda."
    )
    st.echarts_chart(
        price_chart_spec(indexed),
        height=430,
        alt="Kinerja relatif aset sejak semua seri dimulai pada indeks 100",
    )

st.info(
    f"**Insight periode:** {best_asset} mencatat kinerja relatif tertinggi "
    f"({returns[best_asset] * 100:+.2f}%). Hasil historis bukan jaminan "
    "kinerja di masa depan.",
    icon=":material/lightbulb:",
)

if st.session_state.get("data_source", DATA_SIMULASI) == DATA_SIMULASI:
    st.warning(
        "Grafik ini memakai data simulasi untuk latihan, bukan harga pasar aktual.",
        icon=":material/science:",
    )

