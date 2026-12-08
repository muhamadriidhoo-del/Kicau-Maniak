import streamlit as st

from market_data import (
    DATA_SIMULASI,
    get_selected_prices,
    period_returns,
)

frequency = st.session_state.get("frequency", "Monthly")
st.header(f"Data harga · {frequency}", icon=":material/table_chart:")
st.caption("Jelajahi data harga dan perubahan untuk aset serta tanggal terpilih.")

prices = get_selected_prices()
st.caption(
    f"{len(prices)} observasi {frequency} · "
    f"{prices.index.min():%d %b %Y} sampai {prices.index.max():%d %b %Y}"
)

price_data = prices.rename_axis("Tanggal").reset_index()
return_data = period_returns(prices)
date_format = "MMM YYYY" if frequency == "Monthly" else "DD MMM YYYY"

with st.container(border=True):
    st.subheader("Harga penutupan", icon=":material/price_change:")
    st.dataframe(
        price_data,
        hide_index=True,
        column_config={
            "Tanggal": st.column_config.DateColumn("Tanggal", format=date_format),
            **{
                asset: st.column_config.NumberColumn(
                    asset,
                    format=(
                        "Rp %.0f"
                        if asset.startswith("Emas")
                        else "Rp %.2f" if asset.startswith("USD/IDR") else "%.2f"
                    ),
                )
                for asset in prices.columns
            },
        },
        alt=f"Harga {', '.join(prices.columns)} pada frekuensi {frequency}",
    )
    st.download_button(
        "Unduh harga (CSV)",
        price_data.to_csv(index=False).encode("utf-8-sig"),
        file_name="data_harga_emas_ihsg_usdidr.csv",
        mime="text/csv",
        icon=":material/download:",
    )

with st.container(border=True):
    st.subheader(f"Return · {frequency}", icon=":material/trending_up:")
    st.dataframe(
        return_data,
        hide_index=True,
        column_config={
            "Tanggal": st.column_config.DateColumn("Tanggal", format=date_format),
            **{
                asset: st.column_config.NumberColumn(asset, format="%.2f%%")
                for asset in return_data.columns
                if asset != "Tanggal"
            },
        },
        alt=f"Persentase perubahan {frequency} setiap aset yang dipilih",
    )
    st.download_button(
        "Unduh return (CSV)",
        return_data.to_csv(index=False).encode("utf-8-sig"),
        file_name="return_emas_ihsg_usdidr.csv",
        mime="text/csv",
        icon=":material/download:",
    )

if st.session_state.get("data_source", DATA_SIMULASI) == DATA_SIMULASI:
    st.warning(
        "Dataset simulasi bersifat ilustratif dan bukan data historis pasar.",
        icon=":material/science:",
    )

