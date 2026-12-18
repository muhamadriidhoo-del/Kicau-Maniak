from __future__ import annotations

from typing import Literal

import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

DATA_SIMULASI = "Simulasi edukasi (offline)"
DATA_YAHOO = "Yahoo Finance (online)"
TIME_RANGE_YEARS = {
    "1 tahun": 1,
    "3 tahun": 3,
    "5 tahun": 5,
    "Sejak 2020": None,
}

GOLD = "Emas (Rp/gram)"
STOCK = "IHSG (poin)"
USD = "USD/IDR (Rp per USD)"
ASSET_COLUMNS = [GOLD, STOCK, USD]
TROY_OUNCE_TO_GRAM = 31.1034768

TICKERS = {
    "gold": "GC=F",
    "stock": "^JKSE",
    "usd": "USDIDR=X",
}


def _range_start(time_range: str) -> pd.Timestamp:
    if time_range == "Sejak 2020":
        return pd.Timestamp("2020-01-01")
    years = TIME_RANGE_YEARS.get(time_range)
    if years is None:
        raise ValueError("Rentang waktu tidak dikenal.")
    return pd.Timestamp.today().normalize() - pd.DateOffset(years=years)


def _simulate_prices(time_range: str) -> pd.DataFrame:
    dates = pd.bdate_range(
        start=_range_start(time_range),
        end=pd.Timestamp.today().normalize(),
    )
    rng = np.random.default_rng(42)
    gold_returns = rng.normal(0.0003, 0.008, len(dates) - 1)
    stock_returns = rng.normal(0.0003, 0.012, len(dates) - 1)
    usd_returns = rng.normal(0.00005, 0.0045, len(dates) - 1)

    gold_usd = 1_950 * np.concatenate(([1.0], np.cumprod(1 + gold_returns)))
    stock = 7_000 * np.concatenate(([1.0], np.cumprod(1 + stock_returns)))
    usd_idr = 15_500 * np.concatenate(([1.0], np.cumprod(1 + usd_returns)))

    return pd.DataFrame(
        {
            GOLD: gold_usd * usd_idr / TROY_OUNCE_TO_GRAM,
            STOCK: stock,
            USD: usd_idr,
        },
        index=dates,
    )


def _close_series(data: pd.DataFrame, ticker: str) -> pd.Series:
    if isinstance(data.columns, pd.MultiIndex):
        for column in data.columns:
            parts = {str(part).casefold() for part in column}
            if ticker.casefold() in parts and "close" in parts:
                return data[column]
    elif "Close" in data.columns:
        return data["Close"]

    raise ValueError(f"Data harga penutupan untuk {ticker} tidak tersedia.")


@st.cache_data(ttl="1h")
def load_market_data(source: str, time_range: str) -> pd.DataFrame:
    if time_range not in TIME_RANGE_YEARS:
        raise ValueError("Rentang waktu tidak dikenal.")

    start_date = _range_start(time_range)
    if source == DATA_SIMULASI:
        prices = _simulate_prices(time_range)
    elif source == DATA_YAHOO:
        raw = yf.download(
            tickers=list(TICKERS.values()),
            start=start_date.date().isoformat(),
            end=(pd.Timestamp.today().normalize() + pd.Timedelta(days=1))
            .date()
            .isoformat(),
            interval="1d",
            auto_adjust=True,
            progress=False,
            threads=False,
        )
        if raw.empty:
            raise ValueError(
                "Yahoo Finance tidak mengembalikan data. Periksa koneksi internet "
                "atau coba lagi nanti."
            )

        downloaded: dict[str, pd.Series] = {}
        missing: list[str] = []
        for name, ticker in TICKERS.items():
            try:
                downloaded[name] = _close_series(raw, ticker)
            except ValueError:
                missing.append(ticker)

        if missing:
            raise ValueError(
                "Data tidak tersedia untuk: "
                + ", ".join(missing)
                + ". Coba lagi nanti atau gunakan data simulasi."
            )

        prices = pd.DataFrame(downloaded).rename_axis("Tanggal").sort_index()
        prices.index = pd.to_datetime(prices.index)
        if prices.index.tz is not None:
            prices.index = prices.index.tz_localize(None)
        prices = prices.apply(pd.to_numeric, errors="coerce")
        prices = prices.dropna(how="all").ffill().dropna()
        prices = prices.rename(
            columns={"stock": STOCK, "usd": USD}
        )
        prices[GOLD] = (
            prices["gold"] * prices[USD] / TROY_OUNCE_TO_GRAM
        )
        prices = prices[ASSET_COLUMNS]
    else:
        raise ValueError("Sumber data tidak dikenal.")

    prices = prices.sort_index().dropna(how="all").ffill().dropna()
    if len(prices) < 2:
        raise ValueError(
            "Diperlukan setidaknya dua titik data untuk menghitung perubahan."
        )
    return prices


def get_selected_prices() -> pd.DataFrame:
    source = st.session_state.get("data_source", DATA_SIMULASI)
    time_range = st.session_state.get("time_range", "3 tahun")
    frequency = st.session_state.get("frequency", "Daily")
    try:
        prices = load_market_data(source, time_range)
        prices = resample_prices(prices, frequency)
    except ValueError as error:
        st.error(str(error), icon=":material/error:")
        st.stop()
        raise

    date_range = st.session_state.get(
        date_range_key(source, time_range, frequency),
        (prices.index.min().date(), prices.index.max().date()),
    )
    if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
        st.error("Pilih tanggal mulai dan tanggal akhir untuk analisis.")
        st.stop()

    start_date, end_date = (pd.Timestamp(value) for value in date_range)
    prices = prices.loc[
        (prices.index >= start_date) & (prices.index <= end_date)
    ]

    selected_assets = st.session_state.get("selected_assets", ASSET_COLUMNS)
    if not selected_assets:
        st.error("Pilih setidaknya satu aset untuk ditampilkan.")
        st.stop()
    prices = prices[[asset for asset in ASSET_COLUMNS if asset in selected_assets]]

    if len(prices) < 2:
        st.error(
            "Rentang tanggal harus mencakup setidaknya dua observasi.",
            icon=":material/error:",
        )
        st.stop()
    return prices


def resample_prices(prices: pd.DataFrame, frequency: str) -> pd.DataFrame:
    rules = {
        "Daily": None,
        "Weekly": "W-FRI",
        "Monthly": "ME",
    }
    if frequency not in rules:
        raise ValueError("Frekuensi data tidak dikenal.")

    rule = rules[frequency]
    if rule is not None:
        resampled = prices.resample(rule).last().dropna(how="all")
        observation_dates = (
            pd.Series(prices.index, index=prices.index)
            .resample(rule)
            .last()
            .reindex(resampled.index)
        )
        resampled.index = pd.DatetimeIndex(observation_dates.to_numpy())
        prices = resampled
    prices = prices.copy()
    prices.index.name = "Tanggal"
    return prices


def date_range_key(source: str, time_range: str, frequency: str) -> str:
    source_key = "simulasi" if source == DATA_SIMULASI else "yahoo"
    period_key = time_range.split()[0]
    frequency_key = frequency.casefold()
    return f"analysis_dates_{source_key}_{period_key}_{frequency_key}"


def indexed_prices(prices: pd.DataFrame) -> pd.DataFrame:
    indexed = prices.div(prices.iloc[0]).mul(100)
    indexed.index.name = "Tanggal"
    return indexed.reset_index()


def period_returns(prices: pd.DataFrame) -> pd.DataFrame:
    returns = prices.pct_change(fill_method=None).mul(100).dropna(how="all")
    returns.index.name = "Tanggal"
    return returns.reset_index()


def annualized_volatility(prices: pd.DataFrame, frequency: str) -> pd.DataFrame:
    periods_per_year = {
        "Daily": 252,
        "Weekly": 52,
        "Monthly": 12,
    }
    if frequency not in periods_per_year:
        raise ValueError("Frekuensi data tidak dikenal.")

    returns = prices.pct_change(fill_method=None).dropna(how="all")
    volatility = returns.std(ddof=1).dropna()
    factor = np.sqrt(periods_per_year[frequency])
    return pd.DataFrame(
        {
            "Aset": volatility.index,
            "Volatilitas per periode (%)": volatility.to_numpy() * 100,
            "Volatilitas tahunan (%)": volatility.to_numpy() * factor * 100,
        }
    )


def _chart_series_type(
    chart_type: Literal["line", "area", "bar"],
) -> Literal["line", "bar"]:
    return "line" if chart_type == "area" else chart_type


def price_chart_spec(
    data: pd.DataFrame,
    chart_type: Literal["line", "area", "bar"] = "line",
) -> dict:
    columns = [column for column in data.columns if column != "Tanggal"]
    series = []
    for column in columns:
        item = {
            "type": _chart_series_type(chart_type),
            "name": column,
            "encode": {"x": "Tanggal", "y": column},
            "showSymbol": False,
            "connectNulls": True,
        }
        if chart_type == "area":
            item["areaStyle"] = {"opacity": 0.2}
        series.append(item)

    return {
        "tooltip": {"trigger": "axis"},
        "legend": {"top": 8},
        "dataset": {"source": data},
        "grid": {"left": 55, "right": 24, "top": 55, "bottom": 75},
        "xAxis": {"type": "category", "name": "Tanggal"},
        "yAxis": {"type": "value", "name": "Indeks (awal = 100)"},
        "dataZoom": [{"type": "inside"}, {"type": "slider", "bottom": 12}],
        "series": series,
    }


def returns_chart_spec(
    data: pd.DataFrame,
    chart_type: Literal["line", "area", "bar"] = "line",
) -> dict:
    columns = [column for column in data.columns if column != "Tanggal"]
    series = []
    for column in columns:
        item = {
            "type": _chart_series_type(chart_type),
            "name": column,
            "encode": {"x": "Tanggal", "y": column},
            "showSymbol": False,
            "connectNulls": True,
            "markLine": {
                "symbol": "none",
                "label": {"show": False},
                "data": [{"yAxis": 0}],
            },
        }
        if chart_type == "area":
            item["areaStyle"] = {"opacity": 0.2}
        series.append(item)

    return {
        "tooltip": {"trigger": "axis", "valueFormatter": "%.2f%%"},
        "legend": {"top": 8},
        "dataset": {"source": data},
        "grid": {"left": 55, "right": 24, "top": 55, "bottom": 75},
        "xAxis": {"type": "category", "name": "Tanggal"},
        "yAxis": {"type": "value", "name": "Perubahan (%)"},
        "dataZoom": [{"type": "inside"}, {"type": "slider", "bottom": 12}],
        "series": series,
    }
