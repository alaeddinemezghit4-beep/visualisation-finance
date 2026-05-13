import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf
from bs4 import BeautifulSoup


st.set_page_config(page_title="Visualisations Finance", page_icon="VF", layout="wide")

COLORS = {
    "blue": "#2563eb",
    "green": "#16a34a",
    "red": "#dc2626",
    "amber": "#d97706",
    "purple": "#7c3aed",
    "teal": "#0f766e",
    "ink": "#111827",
    "muted": "#64748b",
    "line": "#e5e7eb",
    "soft": "#f8fafc",
}

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1500px;
        padding-top: 1.6rem;
        padding-bottom: 1.6rem;
    }
    [data-testid="stSidebar"] {
        background: #f8fafc;
    }
    .stPlotlyChart {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: .35rem;
        background: #ffffff;
    }
    .dashboard-title {
        color: #111827;
        font-size: 2.25rem;
        font-weight: 800;
        line-height: 1.15;
        margin: 0 0 .25rem 0;
    }
    .dashboard-subtitle {
        color: #64748b;
        font-size: 1.08rem;
        margin: 0;
    }
    .dashboard-header {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-left: 6px solid #2563eb;
        border-radius: 8px;
        padding: 1rem 1.15rem;
        margin: .35rem 0 1rem 0;
    }
    .section-label {
        color: #111827;
        font-size: 1rem;
        font-weight: 800;
        margin: .95rem 0 .4rem 0;
        padding-top: .65rem;
        border-top: 1px solid #e5e7eb;
    }
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: .8rem .9rem;
        min-height: 96px;
    }
    .kpi-label {
        color: #64748b;
        font-size: .82rem;
        font-weight: 650;
        margin-bottom: .3rem;
    }
    .kpi-value {
        color: #111827;
        font-size: 1.35rem;
        font-weight: 850;
        line-height: 1.15;
    }
    .kpi-delta {
        font-size: .86rem;
        font-weight: 700;
        margin-top: .35rem;
    }
    @media (max-width: 900px) {
        .kpi-value {
            font-size: 1.15rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def clean_series(data: pd.DataFrame, column: str) -> pd.Series:
    selected = data[column]
    if isinstance(selected, pd.DataFrame):
        selected = selected.iloc[:, 0]
    return pd.to_numeric(selected, errors="coerce")


def scrape_news() -> list[str]:
    url = "https://finance.yahoo.com/news/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    headlines: list[str] = []
    for item in soup.select("h1, h2, h3, a"):
        text = " ".join(item.get_text(" ", strip=True).split())
        if 24 <= len(text) <= 180 and text not in headlines:
            headlines.append(text)
        if len(headlines) >= 25:
            break
    return headlines


def sentiment_score(headlines: list[str]) -> float:
    if not headlines:
        return 0.0

    positive_words = {
        "beat",
        "beats",
        "bullish",
        "buy",
        "gain",
        "gains",
        "growth",
        "higher",
        "positive",
        "profit",
        "rally",
        "record",
        "rise",
        "rises",
        "strong",
        "surge",
        "up",
        "upgrade",
    }
    negative_words = {
        "bearish",
        "cut",
        "decline",
        "downgrade",
        "drop",
        "falls",
        "fear",
        "loss",
        "lower",
        "miss",
        "negative",
        "plunge",
        "risk",
        "sell",
        "slump",
        "weak",
        "warning",
    }

    total = 0
    for headline in headlines:
        words = {word.strip(".,:;!?()[]{}\"'").lower() for word in headline.split()}
        total += len(words & positive_words) - len(words & negative_words)
    return clamp(total / max(len(headlines), 1), -1, 1)


@st.cache_data(ttl=900, show_spinner=False)
def load_market_data(symbol: str, period: str) -> pd.DataFrame:
    data = yf.download(symbol, period=period, interval="1d", auto_adjust=False, progress=False)
    if data.empty:
        return pd.DataFrame()

    df = pd.DataFrame(index=pd.to_datetime(data.index))
    df["Open"] = clean_series(data, "Open")
    df["High"] = clean_series(data, "High")
    df["Low"] = clean_series(data, "Low")
    df["Close"] = clean_series(data, "Close")
    df["Volume"] = clean_series(data, "Volume")
    return df.dropna(subset=["Close"])


@st.cache_data(ttl=1800, show_spinner=False)
def load_news() -> list[str]:
    return scrape_news()


def add_indicators(data: pd.DataFrame) -> pd.DataFrame:
    df = data.copy()
    df["Return"] = df["Close"].pct_change()
    df["Cumulative"] = (1 + df["Return"]).cumprod() - 1
    df["Peak"] = df["Close"].cummax()
    df["Drawdown"] = (df["Close"] / df["Peak"]) - 1
    df["RollingVolatility"] = df["Return"].rolling(20).std() * np.sqrt(252)
    df["MA20"] = df["Close"].rolling(20).mean()
    df["MA50"] = df["Close"].rolling(50).mean()
    df["EMA12"] = df["Close"].ewm(span=12, adjust=False).mean()
    df["EMA26"] = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"] = df["EMA12"] - df["EMA26"]
    df["MACD_SIGNAL"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_HIST"] = df["MACD"] - df["MACD_SIGNAL"]

    delta = df["Close"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / (loss + 1e-9)
    df["RSI"] = 100 - (100 / (1 + rs))
    return df.dropna()


def clamp(value: float, lower: float = -1.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))


def compute_signals(df: pd.DataFrame, sentiment: float) -> dict[str, float]:
    last = df.iloc[-1]
    previous = df.iloc[-2]
    trend = ((last["MA20"] - last["MA50"]) / last["MA50"]) * 10
    momentum = ((last["Close"] - previous["Close"]) / previous["Close"]) * 20
    macd_signal = (last["MACD"] - last["MACD_SIGNAL"]) / max(abs(last["Close"]), 1) * 20
    rsi_balance = (50 - abs(last["RSI"] - 50)) / 50
    rsi_signal = rsi_balance if last["RSI"] < 70 else -abs(rsi_balance)
    technical = (clamp(macd_signal) + clamp(rsi_signal)) / 2
    score = 0.35 * clamp(trend) + 0.20 * clamp(momentum) + 0.30 * clamp(technical) + 0.15 * clamp(sentiment)
    return {
        "Tendance": clamp(trend),
        "Momentum": clamp(momentum),
        "Technique": clamp(technical),
        "Sentiment": clamp(sentiment),
        "Score": clamp(score),
    }


def money(value: float) -> str:
    return f"${value:,.2f}"


def pct(value: float) -> str:
    return f"{value:.2%}"


def decision_color(score: float) -> tuple[str, str]:
    if score >= 0.2:
        return "ACHAT", COLORS["green"]
    if score <= -0.2:
        return "VENTE", COLORS["red"]
    return "CONSERVER", COLORS["amber"]


def kpi_card(label: str, value: str, delta: str = "", color: str = COLORS["muted"]) -> None:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-delta" style="color:{color};">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def layout(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=30, r=24, t=58, b=36),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=12),
        ),
        title=dict(font=dict(size=18)),
        font=dict(color=COLORS["ink"], size=12),
    )
    fig.update_xaxes(showgrid=False, tickfont=dict(size=11), title_font=dict(size=13))
    fig.update_yaxes(gridcolor=COLORS["line"], tickfont=dict(size=11), title_font=dict(size=13))
    return fig


def price_overview_chart(df: pd.DataFrame, symbol: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["Close"],
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.10)",
            name=symbol,
            line=dict(color=COLORS["blue"], width=4),
        )
    )
    fig.add_trace(go.Scatter(x=df.index, y=df["MA20"], name="MA20", line=dict(color=COLORS["teal"], width=3)))
    fig.add_trace(go.Scatter(x=df.index, y=df["MA50"], name="MA50", line=dict(color=COLORS["purple"], width=3)))
    fig.update_layout(title="Prix et moyennes mobiles", yaxis_title="Prix")
    return layout(fig, 500)


def volume_chart(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df["Volume"],
            marker_color=np.where(df["Return"].fillna(0) >= 0, COLORS["green"], COLORS["red"]),
            opacity=0.72,
            name="Volume journalier",
        )
    )
    fig.add_trace(go.Scatter(x=df.index, y=df["Volume"].rolling(20).mean(), name="Moyenne 20j", line=dict(color=COLORS["blue"], width=3)))
    fig.update_layout(title="Volume", yaxis_title="Volume")
    return layout(fig, 330)


def gauge_chart(score: float, decision: str, color: str) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            title={"text": decision, "font": {"size": 22}},
            number={"font": {"size": 48, "color": color}},
            gauge={
                "axis": {"range": [-1, 1]},
                "bar": {"color": color},
                "steps": [
                    {"range": [-1, -0.2], "color": "#fee2e2"},
                    {"range": [-0.2, 0.2], "color": "#fef3c7"},
                    {"range": [0.2, 1], "color": "#dcfce7"},
                ],
            },
        )
    )
    return layout(fig, 390)


def score_bar_chart(signals: dict[str, float]) -> go.Figure:
    names = ["Tendance", "Momentum", "Technique", "Sentiment"]
    values = [signals[name] for name in names]
    fig = go.Figure(
        go.Bar(
            x=values,
            y=names,
            orientation="h",
            marker_color=[COLORS["green"] if value >= 0 else COLORS["red"] for value in values],
            text=[f"{value:.2f}" for value in values],
            textposition="outside",
            textfont=dict(size=13),
        )
    )
    fig.add_vline(x=0, line_color=COLORS["ink"])
    fig.update_layout(title="Contribution des signaux", xaxis_range=[-1.1, 1.1], yaxis=dict(autorange="reversed"))
    return layout(fig, 390)


def score_radar_chart(signals: dict[str, float]) -> go.Figure:
    names = ["Tendance", "Momentum", "Technique", "Sentiment"]
    values = [signals[name] for name in names]
    closed_names = names + [names[0]]
    closed_values = values + [values[0]]
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=closed_values,
            theta=closed_names,
            fill="toself",
            name="Score",
            line=dict(color=COLORS["blue"], width=3),
            fillcolor="rgba(37, 99, 235, 0.18)",
        )
    )
    fig.update_layout(title="Profil du signal", polar=dict(radialaxis=dict(range=[-1, 1], tickfont=dict(size=11))))
    return layout(fig, 390)


def rsi_chart(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI", line=dict(color=COLORS["amber"], width=4)))
    fig.add_hrect(y0=70, y1=100, fillcolor=COLORS["red"], opacity=0.10, line_width=0)
    fig.add_hrect(y0=0, y1=30, fillcolor=COLORS["green"], opacity=0.10, line_width=0)
    fig.add_hline(y=70, line_dash="dash", line_color=COLORS["red"])
    fig.add_hline(y=30, line_dash="dash", line_color=COLORS["green"])
    fig.update_layout(title="RSI", yaxis_range=[0, 100])
    return layout(fig, 360)


def macd_chart(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df["MACD_HIST"],
            name="Histogramme",
            marker_color=np.where(df["MACD_HIST"] >= 0, COLORS["green"], COLORS["red"]),
            opacity=0.70,
        )
    )
    fig.add_trace(go.Scatter(x=df.index, y=df["MACD"], name="MACD", line=dict(color=COLORS["blue"], width=3)))
    fig.add_trace(go.Scatter(x=df.index, y=df["MACD_SIGNAL"], name="Signal", line=dict(color=COLORS["red"], width=3)))
    fig.add_hline(y=0, line_color=COLORS["muted"])
    fig.update_layout(title="MACD")
    return layout(fig, 360)


def performance_chart(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["Cumulative"] * 100, fill="tozeroy", line=dict(color=COLORS["green"], width=4), name="Performance"))
    fig.add_hline(y=0, line_color=COLORS["muted"])
    fig.update_layout(title="Performance cumulee", yaxis_title="%")
    return layout(fig, 360)


def distribution_chart(df: pd.DataFrame) -> go.Figure:
    returns = df["Return"].dropna() * 100
    fig = px.histogram(returns, nbins=34, title="Distribution des rendements", labels={"value": "%", "count": ""}, color_discrete_sequence=[COLORS["blue"]])
    fig.update_traces(marker_line_color="white", marker_line_width=1.2, opacity=0.88)
    fig.add_vline(x=returns.mean(), line_color=COLORS["red"], line_width=3)
    return layout(fig, 360)


def drawdown_chart(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["Drawdown"] * 100, fill="tozeroy", line=dict(color=COLORS["red"], width=3), name="Drawdown"))
    fig.update_layout(title="Drawdown", yaxis_title="%")
    return layout(fig, 350)


def volatility_chart(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["RollingVolatility"] * 100, line=dict(color=COLORS["purple"], width=4), name="Volatilite"))
    fig.update_layout(title="Volatilite mobile 20 jours", yaxis_title="%")
    return layout(fig, 350)


def monthly_heatmap(df: pd.DataFrame) -> go.Figure:
    monthly = df["Close"].resample("ME").last().pct_change().dropna() * 100
    heatmap_df = monthly.to_frame("Return")
    heatmap_df["Year"] = heatmap_df.index.year
    heatmap_df["Month"] = heatmap_df.index.strftime("%b")
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    pivot = heatmap_df.pivot(index="Year", columns="Month", values="Return").reindex(columns=months)
    fig = px.imshow(pivot, text_auto=".1f", aspect="auto", color_continuous_scale="RdYlGn", title="Rendements mensuels (%)")
    fig.update_traces(textfont=dict(size=13))
    return layout(fig, 390)


def sentiment_chart(sentiment: float) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=[sentiment],
            y=["Sentiment"],
            orientation="h",
            marker_color=COLORS["green"] if sentiment >= 0 else COLORS["red"],
            text=[f"{sentiment:.2f}"],
            textposition="outside",
        )
    )
    fig.add_vline(x=0, line_color=COLORS["ink"])
    fig.update_layout(title="Sentiment", xaxis_range=[-1, 1])
    return layout(fig, 260)


with st.sidebar:
    symbol = st.text_input("Ticker", value="AAPL").strip().upper()
    period = st.selectbox("Periode", ["6mo", "1y", "2y", "5y"], index=1)

raw = load_market_data(symbol, period)
if raw.empty or len(raw) < 60:
    st.stop()

df = add_indicators(raw)
sentiment = sentiment_score(load_news())
signals = compute_signals(df, sentiment)
decision, color = decision_color(signals["Score"])
latest = df.iloc[-1]
daily_change = df["Close"].pct_change().iloc[-1]
period_change = (latest["Close"] / df["Close"].iloc[0]) - 1
volatility = df["Return"].std() * np.sqrt(252)
max_drawdown = df["Drawdown"].min()

st.markdown(
    f"""
    <div class="dashboard-header">
        <div class="dashboard-title">Tableau de bord financier - {symbol}</div>
        <div class="dashboard-subtitle">Prix, performance, risque et indicateurs techniques</div>
    </div>
    """,
    unsafe_allow_html=True,
)

kpi_cols = st.columns(6)
with kpi_cols[0]:
    kpi_card("Prix actuel", money(latest["Close"]), pct(daily_change), COLORS["green"] if daily_change >= 0 else COLORS["red"])
with kpi_cols[1]:
    kpi_card("Performance", pct(period_change), period, COLORS["green"] if period_change >= 0 else COLORS["red"])
with kpi_cols[2]:
    kpi_card("Volatilite", pct(volatility), "annualisee", COLORS["purple"])
with kpi_cols[3]:
    kpi_card("Drawdown max", pct(max_drawdown), "risque observe", COLORS["red"])
with kpi_cols[4]:
    kpi_card("Score", f"{signals['Score']:.2f}", "normalise", color)
with kpi_cols[5]:
    kpi_card("Decision", decision, "signal final", color)

st.markdown('<div class="section-label">1. Vue generale du prix</div>', unsafe_allow_html=True)
st.plotly_chart(price_overview_chart(df, symbol), width="stretch", config={"displayModeBar": True})

overview_left, overview_right = st.columns([1, 1])
with overview_left:
    st.plotly_chart(volume_chart(df), width="stretch", config={"displayModeBar": True})
with overview_right:
    st.plotly_chart(performance_chart(df), width="stretch", config={"displayModeBar": True})

st.markdown('<div class="section-label">2. Score et decision</div>', unsafe_allow_html=True)
score_left, score_mid, score_right = st.columns([0.9, 1.05, 1.05])
with score_left:
    st.plotly_chart(gauge_chart(signals["Score"], decision, color), width="stretch", config={"displayModeBar": True})
with score_mid:
    st.plotly_chart(score_bar_chart(signals), width="stretch", config={"displayModeBar": True})
with score_right:
    st.plotly_chart(score_radar_chart(signals), width="stretch", config={"displayModeBar": True})

st.markdown('<div class="section-label">3. Indicateurs techniques</div>', unsafe_allow_html=True)
tech_left, tech_right = st.columns([1, 1])
with tech_left:
    st.plotly_chart(rsi_chart(df), width="stretch", config={"displayModeBar": True})
with tech_right:
    st.plotly_chart(macd_chart(df), width="stretch", config={"displayModeBar": True})

st.markdown('<div class="section-label">4. Risque et rendement</div>', unsafe_allow_html=True)
risk_left, risk_right = st.columns([1, 1])
with risk_left:
    st.plotly_chart(drawdown_chart(df), width="stretch", config={"displayModeBar": True})
with risk_right:
    st.plotly_chart(volatility_chart(df), width="stretch", config={"displayModeBar": True})

dist_left, dist_right = st.columns([1, 1])
with dist_left:
    st.plotly_chart(distribution_chart(df), width="stretch", config={"displayModeBar": True})
with dist_right:
    st.plotly_chart(monthly_heatmap(df), width="stretch", config={"displayModeBar": True})

st.markdown('<div class="section-label">5. Signal externe</div>', unsafe_allow_html=True)
st.plotly_chart(sentiment_chart(signals["Sentiment"]), width="stretch", config={"displayModeBar": True})
