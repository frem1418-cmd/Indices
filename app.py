import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(layout="wide", page_title="Tableau de Bord Marché", page_icon="📈")

# --- FONCTIONS DE FORMATAGE DES UNITÉS ---
def format_billions(val):
    if pd.isna(val) or not isinstance(val, (int, float, np.number)): return "N/A"
    return f"{val / 1e9:.2f}B"

def format_smart_large_numbers(val):
    if pd.isna(val) or not isinstance(val, (int, float, np.number)): return "N/A"
    if val >= 1e9:
        return f"{val / 1e9:.2f}B"
    elif val >= 1e6:
        return f"{val / 1e6:.2f}M"
    return f"{val:.2f}"

def format_thousands_int(val):
    if pd.isna(val) or not isinstance(val, (int, float, np.number)): return "N/A"
    return f"{int(round(val / 1e3))}K"

def format_millions_int(val):
    if pd.isna(val) or not isinstance(val, (int, float, np.number)): return "N/A"
    return f"{int(round(val / 1e6))}M"

# --- 1. CONFIGURATION DE LA BARRE LATÉRALE ---
st.sidebar.title("📌 Configuration")
show_charts = st.sidebar.checkbox("Afficher les graphiques", value=False)

selected_index = st.sidebar.radio(
    "Indices disponibles :",
    [
        "NASDAQ 100 Tech Heavyweights",
        "CAC 40 (France)",
        "DAX (Allemagne)",
        "S&P 500 (USA)",
        "Nikkei 225 (Japon)",
        "EURO STOXX 50",
    ]
)

tickers_nasdaq = [
    "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "GOOG", "TSLA", "AVGO", "COST",
    "PEP", "NFLX", "AMD", "QCOM", "ADBE", "TMUS", "CSCO", "INTU", "AMAT", "CMCSA",
    "TXN", "AMGN", "ISRG", "HON", "MU", "LRCX", "BKNG", "VRTX", "ADP", "MDLZ",
    "REGN", "INTC", "ADI", "PANW", "SNPS", "KLAC", "CDNS", "MAR", "CTAS", "ORLY"
]

tickers_cac40 = [
    "MC.PA", "OR.PA", "RMS.PA", "TTE.PA", "SAN.PA", "AIR.PA", "SU.PA", "AI.PA",
    "BNP.PA", "DG.PA", "EL.PA", "SAF.PA", "SGO.PA", "STLA.PA", "DSY.PA", "CAP.PA",
    "ML.PA", "VIE.PA", "ORA.PA", "HO.PA", "ACA.PA", "GLE.PA", "KER.PA", "ENGI.PA",
    "PUB.PA", "VIV.PA", "RNO.PA", "EDEN.PA", "URW.PA", "EN.PA", "LR.PA", "WLN.PA"
]

# NOTE : compositions indicatives (hors S&P 500 complet à 500 lignes, non praticable
# en appels yfinance individuels). À ajuster si besoin.
tickers_dax = [
    "ADS.DE", "ALV.DE", "BAS.DE", "BAYN.DE", "BEI.DE", "BMW.DE", "BNR.DE", "CON.DE",
    "1COV.DE", "DBK.DE", "DB1.DE", "DHL.DE", "DTE.DE", "EOAN.DE", "FRE.DE", "HNR1.DE",
    "HEI.DE", "HEN3.DE", "IFX.DE", "MBG.DE", "MRK.DE", "MTX.DE", "MUV2.DE", "PAH3.DE",
    "P911.DE", "QIA.DE", "RHM.DE", "RWE.DE", "SAP.DE", "SRT3.DE", "SIE.DE", "ENR.DE",
    "SHL.DE", "SY1.DE", "VOW3.DE", "VNA.DE", "ZAL.DE"
]

tickers_sp500 = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "GOOG", "META", "BRK-B", "LLY", "AVGO",
    "JPM", "TSLA", "UNH", "V", "XOM", "MA", "JNJ", "PG", "HD", "MRK",
    "COST", "ABBV", "CVX", "PEP", "KO", "WMT", "BAC", "CRM", "ADBE", "MCD",
    "TMO", "CSCO", "ABT", "NFLX", "ACN", "LIN", "DHR", "PFE", "DIS", "WFC"
]

tickers_nikkei = [
    "7203.T", "6758.T", "9984.T", "6861.T", "8306.T", "6098.T", "9432.T", "6902.T",
    "7267.T", "4063.T", "8035.T", "6501.T", "6367.T", "4519.T", "9433.T", "7974.T",
    "8058.T", "8001.T", "8316.T", "4568.T", "6273.T", "6954.T", "9983.T", "4543.T",
    "7741.T", "6503.T", "5108.T", "8411.T", "7011.T", "4661.T"
]

tickers_eurostoxx50 = [
    "ASML.AS", "SAP.DE", "MC.PA", "TTE.PA", "SIE.DE", "ALV.DE", "AIR.PA", "SAN.PA",
    "IBE.MC", "OR.PA", "BAYN.DE", "SU.PA", "BAS.DE", "DTE.DE", "MBG.DE", "INGA.AS",
    "MUV2.DE", "ABI.BR", "ADYEN.AS", "BNP.PA", "ENEL.MI", "ENI.MI", "ISP.MI",
    "PHIA.AS", "VOW3.DE", "DB1.DE", "KER.PA", "NOKIA.HE", "VNA.DE", "RMS.PA",
    "DG.PA", "EL.PA", "BBVA.MC", "SAF.PA", "DHL.DE"
]

index_ticker_map = {
    "NASDAQ 100 Tech Heavyweights": tickers_nasdaq,
    "CAC 40 (France)": tickers_cac40,
    "DAX (Allemagne)": tickers_dax,
    "S&P 500 (USA)": tickers_sp500,
    "Nikkei 225 (Japon)": tickers_nikkei,
    "EURO STOXX 50": tickers_eurostoxx50,
}

# Symbole de l'indice lui-même (pour le graphique intraday agrégé)
symbol_map = {
    "NASDAQ 100 Tech Heavyweights": "^NDX",
    "CAC 40 (France)": "^FCHI",
    "DAX (Allemagne)": "^GDAXI",
    "S&P 500 (USA)": "^GSPC",
    "Nikkei 225 (Japon)": "^N225",
    "EURO STOXX 50": "^STOXX50E",
}

current_tickers = index_ticker_map[selected_index]


@st.cache_data(ttl=60)  # Rafraîchissement toutes les minutes pour l'intraday
def get_intraday_data(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    hist = ticker.history(period="1d", interval="5m")
    return hist


@st.cache_data(ttl=300)
def get_previous_close(ticker_symbol, fallback):
    try:
        info = yf.Ticker(ticker_symbol).info
        pc = info.get("previousClose")
        if pc and isinstance(pc, (int, float)):
            return float(pc)
    except Exception:
        pass
    return float(fallback)


# --- 2. RÉCUPÉRATION ET CALCUL DES DONNÉES ---
@st.cache_data(ttl=300)
def get_advanced_market_data(tickers):
    df_prices = yf.download(tickers, start="2026-01-01", progress=False)
    if isinstance(df_prices.columns, pd.MultiIndex):
        df_prices.columns = df_prices.columns.remove_unused_levels()

    rows = []
    for t in tickers:
        try:
            ticker_obj = yf.Ticker(t)
            info = ticker_obj.info

            if isinstance(df_prices.columns, pd.MultiIndex):
                close_series = df_prices['Close', t].dropna() if ('Close', t) in df_prices.columns else pd.Series()
                open_series = df_prices['Open', t].dropna() if ('Open', t) in df_prices.columns else pd.Series()
                vol_series = df_prices['Volume', t].dropna() if ('Volume', t) in df_prices.columns else pd.Series()
            else:
                close_series = df_prices['Close'][t].dropna() if t in df_prices['Close'].columns else pd.Series()
                open_series = df_prices['Open'][t].dropna() if t in df_prices['Open'].columns else pd.Series()
                vol_series = df_prices['Volume'][t].dropna() if t in df_prices['Volume'].columns else pd.Series()

            if close_series.empty: continue

            p_ytd_start = float(close_series.iloc[0])
            p_prev_close = float(close_series.iloc[-2]) if len(close_series) > 1 else float(close_series.iloc[-1])
            p_latest = float(close_series.iloc[-1])
            p_open_today = float(open_series.iloc[-1]) if not open_series.empty else p_latest

            volume_actuel = int(vol_series.iloc[-1]) if not vol_series.empty else 0
            volume_moyen = vol_series.mean() if not vol_series.empty else 0

            montant_actuel = p_latest * volume_actuel
            montant_moyen = (close_series * vol_series).mean() if not vol_series.empty else 0

            reg_time = info.get('regularMarketTime')
            if reg_time and isinstance(reg_time, (int, float)):
                timestamp_latest = datetime.datetime.fromtimestamp(reg_time).strftime('%Y-%m-%d %H:%M:%S')
            else:
                timestamp_latest = close_series.index[-1].strftime('%Y-%m-%d 16:00:00')

            div_rate = info.get('dividendRate')
            if div_rate and isinstance(div_rate, (int, float)) and p_latest > 0:
                dividend_yield = (div_rate / p_latest) * 100
            else:
                div_yield_raw = info.get('dividendYield', np.nan)
                if not pd.isna(div_yield_raw):
                    dividend_yield = div_yield_raw if div_yield_raw > 1.0 else div_yield_raw * 100
                else:
                    dividend_yield = np.nan

            rows.append({
                "Ticker": t,
                "Name": info.get('longName', t),
                "Price": p_prev_close,
                "IntradayReturn": ((p_latest - p_prev_close) / p_prev_close) * 100,
                "Price_Latest": p_latest,
                "Return_Latest": ((p_latest - p_open_today) / p_open_today) * 100 if p_open_today != 0 else 0,

                "Volume_Raw": volume_actuel,
                "Volume_Moyen_Raw": volume_moyen,
                "Amount_Raw": montant_actuel,
                "Amount_Moyen_Raw": montant_moyen,

                "MarketCap_Raw": info.get('marketCap', 0),
                "YTDReturn": ((p_latest - p_ytd_start) / p_ytd_start) * 100,
                "PE": info.get('trailingPE', np.nan),
                "PB": info.get('priceToBook', np.nan),
                "Profit_TTM": format_billions(info.get('netIncomeToCommon', np.nan)),
                "DividendYield": dividend_yield,
                "Dividend": div_rate if div_rate else np.nan,
                "SharesOutstanding_Raw": info.get('sharesOutstanding', np.nan),
                "Exchange": info.get('exchange', 'N/A'),
                "Timestamp_Latest": timestamp_latest
            })
        except:
            continue

    df = pd.DataFrame(rows)
    if df.empty: return df

    total_mcap = df['MarketCap_Raw'].sum()
    df['Weight'] = (df['MarketCap_Raw'] / total_mcap) * 100 if total_mcap > 0 else 0
    df['IntradayContribution'] = (df['Weight'] * df['IntradayReturn']) / 100
    df['YTDContribution'] = (df['Weight'] * df['YTDReturn']) / 100

    df['Volume'] = df['Volume_Raw'].apply(format_thousands_int)
    df['VolumeMoyen'] = df['Volume_Moyen_Raw'].apply(format_thousands_int)
    df['Amount'] = df['Amount_Raw'].apply(format_millions_int)
    df['AmountMoyen'] = df['Amount_Moyen_Raw'].apply(format_millions_int)

    df['MarketCap'] = df['MarketCap_Raw'].apply(format_billions)
    df['SharesOutstanding'] = df['SharesOutstanding_Raw'].apply(format_smart_large_numbers)

    ordered_cols = [
        "Ticker", "Name", "Weight", "Price", "IntradayReturn", "Price_Latest",
        "Return_Latest", "Volume", "VolumeMoyen", "Amount", "AmountMoyen", "IntradayContribution",
        "MarketCap", "YTDReturn", "YTDContribution", "PE", "PB", "Profit_TTM",
        "DividendYield", "Dividend", "SharesOutstanding", "Exchange", "Timestamp_Latest",
        "Volume_Raw", "Volume_Moyen_Raw", "Amount_Raw", "Amount_Moyen_Raw"
    ]
    df = df[ordered_cols]

    fr_cols = {
        "Ticker": "Ticker", "Name": "Nom", "Weight": "Poids", "Price": "Prix Veille",
        "IntradayReturn": "Var. Intraday (%)", "Price_Latest": "Dernier Prix",
        "Return_Latest": "Var. Session (%)",
        "Volume": "Volume", "VolumeMoyen": "Volume Moyen",
        "Amount": "Montant", "AmountMoyen": "Montant Moyen",
        "IntradayContribution": "Influence Intraday",
        "MarketCap": "Capitalisation",
        "YTDReturn": "Var. YTD (%)", "YTDContribution": "Contrib. YTD", "PE": "PER",
        "PB": "P/B", "Profit_TTM": "Bénéfice TTM", "DividendYield": "Rend. Dividende",
        "Dividend": "Dividende", "SharesOutstanding": "Actions en Circ.",
        "Exchange": "Bourse", "Timestamp_Latest": "Dernier Horodatage"
    }
    return df.rename(columns=fr_cols)


# --- 3. LOGIQUE D'AFFICHAGE ---
st.title("📈 Tableau de Bord d'Indicateurs Financiers")

with st.spinner("Chargement des données..."):
    df_data = get_advanced_market_data(current_tickers)

if show_charts:
    target_symbol = symbol_map.get(selected_index)
    df_intraday = get_intraday_data(target_symbol)

    if not df_intraday.empty:
        prev_close = get_previous_close(target_symbol, df_intraday['Close'].iloc[0])
        last_price = float(df_intraday['Close'].iloc[-1])
        change_abs = last_price - prev_close
        change_pct = (change_abs / prev_close) * 100 if prev_close else 0
        color_header = "#006622" if change_abs >= 0 else "#cc0000"

        # --- En-tête façon "carte indice" ---
        st.markdown(
            f"""
            <div style="display:flex; align-items:baseline; gap:14px; margin-bottom:2px;">
                <span style="font-size:20px; font-weight:700;">{selected_index}</span>
                <span style="font-size:26px; font-weight:800; color:{color_header};">{last_price:,.2f}</span>
                <span style="font-size:16px; font-weight:600; color:{color_header};">{change_abs:+.2f}</span>
            </div>
            <div style="font-size:18px; font-weight:700; color:{color_header}; margin-bottom:6px;">
                {change_pct:+.2f}%
            </div>
            """,
            unsafe_allow_html=True
        )

        df_intraday = df_intraday.copy()
        # Moyenne mobile pour une ligne de tendance lissée
        window = max(3, len(df_intraday) // 15)
        df_intraday['MA'] = df_intraday['Close'].rolling(window=window, min_periods=1).mean()
        # Variation % vs clôture veille (pour l'axe de droite)
        df_intraday['Pct'] = ((df_intraday['Close'] - prev_close) / prev_close) * 100
        # Couleur des barres de volume selon le sens de la bougie
        vol_colors = np.where(df_intraday['Close'] >= df_intraday['Open'], '#90b8e8', '#e89a9a')

        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            row_heights=[0.72, 0.28],
            vertical_spacing=0.03,
            specs=[[{"secondary_y": True}], [{"secondary_y": False}]]
        )

        # Ligne de référence invisible = clôture veille (sert de base au remplissage)
        fig.add_trace(
            go.Scatter(
                x=df_intraday.index, y=[prev_close] * len(df_intraday),
                mode='lines', line=dict(width=0), showlegend=False, hoverinfo='skip'
            ), row=1, col=1, secondary_y=False
        )

        # Modifiez votre trace "Prix" comme ceci :
        fig.add_trace(
            go.Scatter(
                x=df_intraday.index, 
                y=df_intraday['Close'],
                mode='lines', 
                name='Prix',
                line=dict(color='#2b6cb0', width=1.6),
                fill='tonexty', 
                fillcolor='rgba(144,184,232,0.35)',
                customdata=df_intraday['Pct'],
                # Utiliser :.2f force l'affichage complet du chiffre sans le "k"
                hovertemplate="Prix: %{y:,.2f}<br>Variation: %{customdata:.2f}%<extra></extra>"
            ), 
            row=1, col=1, secondary_y=False
        )

        # Moyenne mobile (ligne de tendance)
        fig.add_trace(
            go.Scatter(
                x=df_intraday.index, y=df_intraday['MA'],
                mode='lines', name='Tendance (moy. mobile)',
                line=dict(color='#e07b39', width=1.6)
            ), row=1, col=1, secondary_y=False
        )

        # Trace invisible pour caler correctement l'axe de droite en %
        fig.add_trace(
            go.Scatter(
                x=df_intraday.index, y=df_intraday['Pct'],
                mode='lines', line=dict(width=0), showlegend=False, hoverinfo='skip'
            ), row=1, col=1, secondary_y=True
        )
        
        # Volume
        fig.add_trace(
            go.Bar(
                x=df_intraday.index, y=df_intraday['Volume'],
                name='Volume', marker_color=vol_colors, showlegend=False
            ), row=2, col=1
        )

        fig.update_yaxes(title_text="Prix", row=1, col=1, secondary_y=False)
        fig.update_yaxes(title_text="Variation (%)", row=1, col=1, secondary_y=True, showgrid=False)
        fig.update_yaxes(title_text="Volume", row=2, col=1)
        fig.update_xaxes(title_text="Heure", row=2, col=1)

        fig.update_layout(
            title=f"{selected_index} — Prix et Volume Intraday",
            height=650,
            hovermode='x unified',
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            margin=dict(t=60, b=40)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Données intraday indisponibles pour cet indice.")

if not df_data.empty:

    def style_market_colors(val):
        try:
            v = float(val)
            if v > 2.0: return 'background-color: #e6ffec; color: #006622; font-weight: bold;'
            elif v > 0: return 'background-color: #e6ffec; color: #006622;'
            elif v < -2.0: return 'background-color: #ffe6e6; color: #cc0000; font-weight: bold;'
            elif v < 0: return 'background-color: #ffe6e6; color: #cc0000;'
            return ''
        except:
            return ''

    def style_volume_amount_alerts(df):
        style_df = pd.DataFrame('', index=df.index, columns=df.columns)
        for idx in df.index:
            if df.loc[idx, 'Volume_Raw'] > df.loc[idx, 'Volume_Moyen_Raw']:
                style_df.loc[idx, 'Volume'] = 'color: #ff4d4d;'
            if df.loc[idx, 'Amount_Raw'] > df.loc[idx, 'Amount_Moyen_Raw']:
                style_df.loc[idx, 'Montant'] = 'color: #ff4d4d;'
        return style_df

    df_styled = df_data.style\
        .map(style_market_colors, subset=['Var. Intraday (%)', 'Var. Session (%)', 'Var. YTD (%)'])\
        .apply(style_volume_amount_alerts, axis=None)\
        .bar(subset=['Poids'], color='#4a90e2', vmin=0, vmax=float(df_data['Poids'].max()))\
        .format({
            'Prix Veille': '{:.2f}',
            'Dernier Prix': '{:.2f}',
            'Var. Intraday (%)': '{:+.2f}%',
            'Var. Session (%)': '{:+.2f}%',
            'Poids': '{:.2f}%',
            'Influ. Intraday': '{:+.2f}%',
            'Var. YTD (%)': '{:+.2f}%',
            'Influ. YTD': '{:+.2f}%',
            'PER': '{:.2f}',
            'P/B': '{:.2f}',
            'Rend. Dividende': '{:.2f}%',
            'Dividende': '{:.2f}'
        }, na_rep="N/A")

    cols_to_display = [
        "Ticker", "Nom", "Poids", "Prix Veille", "Var. Intraday (%)", "Dernier Prix",
        "Var. Session (%)", "Volume", "Volume Moyen", "Montant", "Montant Moyen",
        "Influence Intraday", "Capitalisation", "Var. YTD (%)", "Contrib. YTD",
        "PER", "P/B", "Bénéfice TTM", "Rend. Dividende", "Dividende", "Actions en Circ.",
        "Bourse", "Dernier Horodatage"
    ]

    st.dataframe(
        df_styled,
        use_container_width=True,
        hide_index=True,
        height=600,
        column_order=cols_to_display
    )
else:
    st.error("Aucune donnée disponible.")