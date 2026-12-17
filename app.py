"""Quantitative Analysis Terminal — Streamlit, монолитный app.py.SPEC v3.60 (PURE RADAR CLEANUP, HOSODA ZEN DISPATCH & PWA DEEP-LINK).
Стиль: strict institutional minimalist, zero-clutter.
Режим экрана — по User-Agent; язык первой загрузки — по Accept-Language.


v3.45 (HOSODA CANON, 24H PERSISTENCE & ZERO-CLUTTER ANALYTICS):
1. Канонический исток импульса: точка A — самый глубокий Major_Low (BUY) /
   самый высокий Major_High (SELL) в окне [b_idx-52 : b_idx-4] с размахом
   >= 1.5 ATR и закреплением закрытия за Tenkan. Нет Major — Minor с размахом
   >= 2.0 ATR. Паразитное условие микро-откатов УДАЛЕНО: нормальные рыночные
   импульсы с внутренними откатами больше не бракуются.
2. Суточный серверный кэш Радара (TTL 86400) на st.cache_resource: результаты
   сканера переживают разрыв сессии и сворачивание браузера на смартфоне.
   Точки A-B-C и актив/ТФ живут в st.query_params; фоновые перезагрузки
   разметку не стирают. reset_points() — только по кнопке или ручной смене.
3. Честный Радар: снимок графика формируется ВСЕГДА. Есть волна — узлы, цели
   N/E и вердикт Alice AI. Волна созревает — чистый холст с опорой Кидзюнь,
   без вымышленных ломаных линий.
4. Опережающая тень Кидзюнь: пунктирный хвост на 3 бара вперёд (Plotly).
5. Детектор P/Y-волн: тихая статус-строка под графиком (Режим Недеяния /
   Мусин). Косые линии на холст не выводятся — zero-clutter.
6. Нейросеть везде называется строго «Alice AI».
v3.35 (HOSODA CANON, ZEN RADAR & MOBILE STATE FREEZE):
Иерархия Major → Minor, окно до 52 баров, cycle_order HTF_CYCLE / KIHON,
контекст графика внутри объекта сигнала, лаконичная депеша одного взгляда.
v3.22 (HOSODA FRACTAL CANON & MOBILE STATE FREEZE):
Точка A — подтверждённый фрактал; защита разметки от фонового сброса.
v3.21 (HOSODA WAVE CANON & REFINED DISPATCH):
B — импульсный экстремум за 26 баров без хвоста отката в 3 бара с уходом
закрытия за Tenkan; C — строгое дно отката, подтверждённое отскоком.
Конечный автомат: CONFIRMED по закрытой свече (cl[-2]), иначе CANDIDATE (≈).
v3.11 (RADAR AI & CHART BROADCASTER):
Авто-детекция волны A-B-C, цели Хосоды, фоновый инференс Alice AI по цели N,
снимок графика через _render_chart_matplotlib, отправка в Telegram-канал.
v3.10 (RADAR TELEGRAM BROADCASTER):
Экспорт сигналов в канал по TELEGRAM_CHANNEL_ID, 'wait' не публикуется,
дедупликация через radar_sent_dispatches.
v3.04 (LOGOUT FIX / GATE POLISH):
Выход с первого нажатия (auth_logout_pending / auth_logout_cleaned).
Галочка «Запомнить меня» только на вкладке Вход. Диагностика профиля скрыта
от хозяина; клиенту — auth_sub_unknown. Сырые коды — при AUTH_DEBUG=True.
v3.03 (REMEMBER ME):
Cookie хранит refresh_token (НЕ пароль), срок 30 дней. Сессия восстанавливается
через POST /auth/v1/token?grant_type=refresh_token, ключ ротуется.
Graceful degradation без extra-streamlit-components.
v3.02 (AUTH HARDENING):
OWNER_EMAILS — хозяин получает бессрочный PRO независимо от чтения profiles.
auth_fetch_profile — два способа чтения + диагностика auth_diag.
v3.01 (SUPABASE AUTH & ACCESS GATING):
Врата доступа: неавторизованный видит только Вход/Регистрация, далее st.stop().
Таблица profiles с RLS и триггером автопрофиля. HUD в сайдбаре. Пейволл.
v2.06 (TIME-TAG LINE GAP):
Вертикальные линии временных целей рисуются двумя сегментами с разрывом под
подписью. Подписи: цвет текста = цвет линии, подложка CLR_LABEL_BG.
v2.04 (DEFINITIVE NATIVE THEME FIX):
st.plotly_chart(..., theme="streamlit") — нативный движок красит оси и легенду.
Сохранены: opacity-lock scatter, динамический шаг лота Bybit, маршрутизация
MT5 (Telegram 2FA) / Bybit v5, Graceful Dry-Run.
CANDLESTICK CONTRAST (v1.97): матовый teal (#26A69A) и coral (#E55353).
THEME-ADAPTIVE UI (v1.95): терминал НЕ форсирует тёмную тему. Холст прозрачный.
CRITICAL BUGFIX (v1.85): контракт фидеров — 2-кортеж (DataFrame, err).
CLOUDFLARE EDGE REVERSE PROXY (v1.84): опциональный секрет BYBIT_PROXY_URL.
ALICE AI — ZERO-LAG: ALICE_LAG = 0, вход на баре C.
РИСК ПОД BLUE GUARDIAN: дефолт 0.5 % на сделку, шаг ввода 0.1 %.
Зависимости: streamlit, yfinance, pandas, numpy, plotly, requests, scikit-learn,
extra-streamlit-components (для «Запомнить меня»; без неё — graceful fallback).
Секреты: TWELVEDATA_KEY, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, TELEGRAM_CHANNEL_ID (опц.),
MT5_SECRET_TOKEN (опц.), SUPABASE_URL, SUPABASE_KEY (опц.), BYBIT_API_KEY,
BYBIT_API_SECRET (опц.), BYBIT_PROXY_URL (опц.).
"""
import gc
import hashlib
import hmac
import io
import json
import math
import re
import time
from datetime import datetime, timedelta, timezone


import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import yfinance as yf


try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import roc_auc_score
    SKLEARN_OK = True
except ImportError:
    SKLEARN_OK = False


try:
    import extra_streamlit_components as stx
    COOKIES_OK = True
except ImportError:
    stx = None
    COOKIES_OK = False

from urllib.parse import quote_plus


st.set_page_config(page_title="Quantitative Analysis Terminal", layout="wide")
import treasury
st.session_state.setdefault("show_treasury", False)
API_KEY = st.secrets["TWELVEDATA_KEY"]
_ST_VER = tuple(int(x) for x in re.findall(r"\d+", st.__version__)[:2])
WIDE = {"width": "stretch"} if _ST_VER >= (1, 50) else {"use_container_width": True}


st.session_state.setdefault("abc_points", [])
st.session_state.setdefault("chart_ver", 0)
st.session_state.setdefault("data_feed_source", "—")
st.session_state.setdefault("bybit_diag_err", "—")
st.session_state.setdefault("bybit_active_gw", "—")
st.session_state.setdefault("auth_user", None)
st.session_state.setdefault("auth_token", None)
st.session_state.setdefault("auth_profile", None)
st.session_state.setdefault("auth_diag", "")
st.session_state.setdefault("auth_restored", False)
st.session_state.setdefault("auth_logout_pending", False)
st.session_state.setdefault("auth_logout_cleaned", False)
st.session_state.setdefault("radar_sent_dispatches", set())
st.session_state.setdefault("radar_chart_ctx", {})
st.session_state.setdefault("radar_out2", None)
st.session_state.setdefault("persisted_symbol", "EUR/USD")
st.session_state.setdefault("persisted_tf", "H1")


REMEMBER_COOKIE = "iwt_rt"
REMEMBER_DAYS = 30


_CM = stx.CookieManager(key="iwt_cm") if COOKIES_OK else None




def reset_points():
    st.session_state.abc_points = []
    st.session_state.chart_ver += 1
    st.session_state.pop("custom_entry", None)
    try:
        st.query_params.pop("pts", None)
    except Exception:
        pass




def sync_points_to_url():
    """v3.45: сериализация точек A-B-C-O в st.query_params['pts']."""
    try:
        pts = st.session_state.get("abc_points") or []
        if pts:
            st.query_params["pts"] = json.dumps(
                [{"t": str(p["t"]), "y": float(p["y"])} for p in pts]
            )
        else:
            st.query_params.pop("pts", None)
    except Exception:
        pass




def restore_points_from_url():
    """v3.45: восстановление разметки после реконнекта / перезагрузки вкладки."""
    if st.session_state.get("abc_points"):
        return
    try:
        if "pts" not in st.query_params:
            return
        raw_pts = json.loads(st.query_params["pts"])
        st.session_state.abc_points = [
            {"t": pd.to_datetime(p["t"]), "y": float(p["y"])} for p in raw_pts
        ]
    except Exception:
        pass




# ===== SPEC v3.45: суточный серверный кэш Радара (TTL 86400) =====
RADAR_CACHE_TTL = 86400




@st.cache_resource(show_spinner=False)
def _server_radar_store():
    return {"data": None, "timestamp": 0.0}




_SERVER_RADAR_STORE = _server_radar_store()




def _radar_owner_key():
    u = st.session_state.get("auth_user") or {}
    return str(u.get("id") or u.get("email") or "").strip()


def radar_cache_write(payload):
    try:
        uid = _radar_owner_key()
        if not uid:
            return
        now = time.time()
        expired = [k for k, v in _SERVER_RADAR_STORE.items()
                   if not isinstance(v, dict) or (now - float(v.get("timestamp", 0.0)) >= RADAR_CACHE_TTL)]
        for k in expired:
            _SERVER_RADAR_STORE.pop(k, None)
        _SERVER_RADAR_STORE[uid] = {"data": payload, "timestamp": now}
    except Exception:
        pass


def radar_cache_read():
    try:
        uid = _radar_owner_key()
        if not uid:
            return None
        entry = _SERVER_RADAR_STORE.get(uid)
        if isinstance(entry, dict) and entry.get("data") and (time.time() - float(entry.get("timestamp", 0.0)) < RADAR_CACHE_TTL):
            return entry["data"]
    except Exception:
        pass
    return None



ASSET_ROUTER = {
    "EUR/USD": {"prov": "twelvedata", "sym": "EUR/USD", "yf": "EURUSD=X"},
    "USD/JPY": {"prov": "twelvedata", "sym": "USD/JPY", "yf": "USDJPY=X"},
    "GBP/USD": {"prov": "twelvedata", "sym": "GBP/USD", "yf": "GBPUSD=X"},
    "AUD/USD": {"prov": "twelvedata", "sym": "AUD/USD", "yf": "AUDUSD=X"},
    "NZD/USD": {"prov": "twelvedata", "sym": "NZD/USD", "yf": "NZDUSD=X"},
    "EUR/JPY": {"prov": "twelvedata", "sym": "EUR/JPY", "yf": "EURJPY=X"},
    "GBP/JPY": {"prov": "twelvedata", "sym": "GBP/JPY", "yf": "GBPJPY=X"},
    "EUR/AUD": {"prov": "twelvedata", "sym": "EUR/AUD", "yf": "EURAUD=X"},
    "XAU/USD (Gold)": {"prov": "twelvedata", "sym": "XAU/USD", "yf": "GC=F"},
    "BTC/USD (Bitcoin)": {"prov": "twelvedata", "sym": "BTC/USD", "yf": "BTC-USD"},
    "ETH/USD (Ethereum)": {"prov": "yahoo", "sym": "ETH/USD", "yf": "ETH-USD"},
    "SOL/USD (Solana)": {"prov": "yahoo", "sym": "SOL/USD", "yf": "SOL-USD"},
    "SPX500": {"prov": "yahoo", "sym": "SPX", "yf": "^GSPC"},
    "GER40 (DAX)": {"prov": "yahoo", "sym": "GDAXI", "yf": "^GDAXI"},
    "JPN225": {"prov": "yahoo", "sym": "N225", "yf": "^N225"},
    "AUS200": {"prov": "yahoo", "sym": "AUS200", "yf": "^AXJO"},
    "Индекс Доллара (DXY)": {"prov": "yahoo", "sym": "DXY", "yf": "DX-Y.NYB"},
}
ASSET_LABELS_EN = {"Индекс Доллара (DXY)": "US Dollar Index (DXY)"}


TF_MAP = {
    "M1": "1min", "M2": "2min", "M3": "3min", "M4": "4min", "M5": "5min",
    "M6": "6min", "M10": "10min", "M12": "12min", "M15": "15min", "M20": "20min", "M30": "30min",
    "H1": "1h", "H2": "2h", "H3": "3h", "H4": "4h", "H6": "6h", "H8": "8h", "H12": "12h",
    "D1": "1day", "W1": "1week", "MN1": "1month", "MN3": "3month", "MN6": "6month", "MN24": "24month",
}
YF_MAP = {
    "M1": ("1m", "5d"), "M2": ("1m", "5d"), "M3": ("1m", "5d"),
    "M4": ("1m", "5d"), "M6": ("1m", "5d"), "M12": ("1m", "5d"),
    "M5": ("5m", "60d"), "M10": ("5m", "60d"), "M15": ("15m", "60d"),
    "M20": ("5m", "60d"), "M30": ("30m", "60d"),
    "H1": ("1h", "700d"), "H2": ("1h", "700d"), "H3": ("1h", "700d"),
    "H4": ("1h", "700d"), "H6": ("1h", "700d"), "H8": ("1h", "700d"), "H12": ("1h", "700d"),
    "D1": ("1h", "700d"), "W1": ("1wk", "15y"),
    "MN1": ("1mo", "max"), "MN3": ("1mo", "max"), "MN6": ("1mo", "max"), "MN24": ("1mo", "max"),
}
BASE_TF = {
    "M2": "M1", "M3": "M1", "M4": "M1", "M6": "M1", "M12": "M1",
    "M10": "M5", "M20": "M5",
    "H2": "H1", "H3": "H1", "H4": "H1", "H6": "H1", "H8": "H1", "H12": "H1", "D1": "H1",
    "MN3": "MN1", "MN6": "MN1", "MN24": "MN1",
}
RESAMPLE_RULE = {
    "M2": "2min", "M3": "3min", "M4": "4min", "M6": "6min",
    "M10": "10min", "M12": "12min", "M20": "20min",
    "H2": "2h", "H3": "3h", "H4": "4h", "H6": "6h", "H8": "8h", "H12": "12h", "D1": "1D",
    "MN3": "3MS", "MN6": "6MS", "MN24": "24MS",
}
QUICK_TFS = ["M5", "M15", "M30", "H1", "H4", "D1", "W1"]
TF_GROUPS = {
    "min": ["M1", "M2", "M3", "M4", "M5", "M6", "M10", "M12", "M15", "M20", "M30"],
    "hr": ["H1", "H2", "H3", "H4", "H6", "H8", "H12"],
    "dw": ["D1", "W1"],
    "mn": ["MN1", "MN3", "MN6", "MN24"],
}


BYBIT_DIRECT_ENDPOINTS = [
    "https://api.bybit.com",
    "https://api.bybit.eu",
    "https://api.bybit.nl",
    "https://api.bytick.com",
]
BYBIT_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")
BYBIT_RECV_WINDOW = "10000"
BYBIT_HTTP_TIMEOUT = 4
BYBIT_KLINE_LIMIT = 1000
BYBIT_TF_MAP = {
    "M1": "1", "M5": "5", "M15": "15", "M30": "30",
    "H1": "60", "H2": "120", "H4": "240", "H8": "240",
    "D1": "D", "W1": "W", "MN1": "M", "MN3": "M", "MN6": "M", "MN24": "M",
}
BYBIT_BASE_TF = {"H8": "H4", "MN3": "MN1", "MN6": "MN1", "MN24": "MN1"}
BYBIT_DIAG_OK = "OK"
BYBIT_DIAG_NONE = "—"
BYBIT_DIAG_NOKEYS = "NO_KEYS"
BYBIT_PROXY_LABEL = "proxy"
BYBIT_PROXY_GATEWAY = "Cloudflare Proxy"
BYBIT_GW_PROXY = "proxy"
BYBIT_GW_DIRECT = "direct"
FEED_BYBIT = "Bybit v5 (Linear)"
FEED_BYBIT_PROXY = "Bybit v5 (Proxy)"
FEED_YAHOO = "Yahoo Finance"
FEED_YAHOO_FB = "Yahoo Finance (Fallback)"
FEED_TD = "TwelveData"
FEED_NONE = "—"


CLR_GRID = "rgba(128, 128, 128, 0.15)"
CLR_TEXT_NEUTRAL = "rgba(128, 128, 128, 0.85)"
CLR_TEXT_STRONG = "rgba(100, 100, 100, 1.0)"
CLR_LABEL_BG = "rgba(128, 128, 128, 0.18)"
CLR_TEXT_MUTED = "#787B86"
CLR_CANDLE_UP_BODY = "#26A69A"
CLR_CANDLE_UP_EDGE = "#26A69A"
CLR_CANDLE_DN_BODY = "#E55353"
CLR_CANDLE_DN_EDGE = "#E55353"
CLR_TENKAN = "rgba(41, 128, 185, 0.95)"
CLR_KIJUN = "rgba(231, 76, 60, 0.95)"
CLR_CHIKOU = "rgba(30, 132, 73, 0.95)"
CLR_KUMO_UP = "rgba(46, 204, 113, 0.32)"
CLR_KUMO_DN = "rgba(231, 76, 60, 0.26)"
CLR_WAVE = "#f39c12"
CLR_ORIGIN = "rgba(127, 140, 141, 0.95)"
CLR_CAND_C = "#a88a45"
CLR_MINOR = "rgba(149, 165, 166, 0.9)"
CLR_MAJOR = "rgba(44, 62, 80, 0.95)"


TD_PAGE_SIZE = 5000
TD_PAGES = {"D1": 3}
radar_tfs = ["M15", "M30", "H1", "H2", "H4", "H8", "D1", "W1", "MN1", "MN3"]
RADAR_HTF_MAP = {
    "M15": "H4", "M30": "H4", "H1": "D1", "H2": "D1", "H4": "W1", "H8": "W1",
    "D1": "MN1", "W1": "MN3", "MN1": "MN3", "MN3": "MN3",
}
TERMINAL_HTF_MAP = {
    **RADAR_HTF_MAP,
    "M1": "M15", "M2": "M15", "M3": "M15", "M4": "M30", "M5": "H1", "M6": "H1",
    "M10": "H1", "M12": "H2", "M20": "H4", "H3": "D1", "H6": "W1", "H12": "W1",
    "MN6": "MN24", "MN24": "MN24",
}
CRYPTO_PREFIXES = ("BTC", "ETH", "SOL", "XRP", "ADA", "DOGE", "LTC", "BCH")
CRYPTO_HTF_OVERRIDE = {"W1": "MN1", "MN1": "MN1", "MN3": "MN1", "MN6": "MN1", "MN24": "MN1"}
MIN_LTF_BARS = 110
MIN_HTF_BARS = 80
MIN_LTF_BARS_CRYPTO = 60
MIN_HTF_BARS_CRYPTO = 50
KIHON_SUU = [9, 17, 26, 33, 42, 52, 65, 76, 129, 172, 226, 257]
TIME_AXIS_FORWARD_BARS = 76
MN_MONTHS = {"MN1": 1, "MN3": 3, "MN6": 6, "MN24": 24}
KIJUN_ZONE_ATR = 0.3
STOP_BUFFER_ATR = 0.2
LOT_STEP = 0.01
RISK_PCT_DEFAULT = 0.5
RISK_PCT_STEP = 0.1
USDJPY_APPROX = 155.0
AUDUSD_APPROX = 0.65
MT5_DEFAULT_TOKEN = "SECRET_ICHIMOKU_TOKEN"
MT5_EXEC_MARK = "IG_EXEC"
TRIG_WATCH_BARS = {"hosoda": 3, "break_b": 17}
ATR_CHASE_LIMIT = 1.0
CAND_C_BARS = 3
# ===== SPEC v3.45: канонический отбор истока импульса =====
A_WINDOW_MAJOR = 52
A_WINDOW_TAIL = 4
A_MAJOR_AMP_ATR = 1.5
A_MINOR_AMP_ATR = 2.0
KIJUN_FORWARD_BARS = 3
# ===== /SPEC v3.45 =====


ACCENT_MUTED = "#a88a45"
MINOR_COLOR = "#95a5a6"
MAJOR_COLOR = "#2c3e50"
ORIGIN_COLOR = "#7f8c8d"
WAVE_LABEL_COLOR = "#f39c12"
LABEL_BG = "rgba(128, 128, 128, 0.18)"
SURFACE = "#fbfcfd"
BORDER = "#dfe4ea"
BORDER_HOVER = "#2c3e50"
SURFACE_HOVER = "#eef2f5"
SURFACE_ACTIVE = "#e3e9ee"
TELEMETRY_LIVE_SECONDS = 60
TELEMETRY_DAILY_CAP = 3.0


OWNER_EMAILS = {"yurymn@gmail.com"}
AUTH_DEBUG = False


LANGS = {"English": "en", "Русский": "ru"}
DEFAULT_LANG = "Русский"
LANG = LANGS[DEFAULT_LANG]


I18N = {
    "en": {
        "nav": "Navigation", "module": "Select Module:",
        "mode_radar": "Market Scanner (Radar)", "mode_terminal": "Analytical Terminal",
        "data_settings": "Data Settings (Radar + Terminal)", "server_time": "Server Time (MT5):",
        "raw": "Include Saturday & closing night (raw)",
        "raw_help": "Off: Saturday and closed hours (Fri 17:00 NY - Sun 17:00 NY) are removed, Sunday evening is kept. On: raw provider data with no filtering at all. Crypto is always 24/7.",
        "clearing": "Drop 23:00 Clearing",
        "clearing_help": "Removes the 23:00 server-time hour (it exists in MT5). Off by default.",
        "terminal_settings": "Terminal Settings", "symbol": "Symbol:", "timeframe": "Timeframe:",
        "wave_points": "Wave Points (A-B-C-O)", "pt_a": "A (Start)", "pt_b": "B (Peak/Trough)", "pt_c": "C (Retracement)", "pt_o": "O (Origin)",
        "awaiting": "Awaiting {label}...", "awaiting_origin": "Awaiting Origin (click 4, optional)",
        "clear_points": "Clear Points",
        "refresh": "↻",
        "refresh_help": "Refresh quotes and wallet telemetry. Wave A-B-C-O, price and time targets are preserved.",
        "scanner_title": "Global Market Scanner",
        "filter_active": "Show active signals only (hide 'Waiting')",
        "run_scan_all": "Scan all timeframes", "processing_tf": "Processing {asset} / {tf}...",
        "col_tf": "TF", "sig_wait": "◇ Waiting", "select_tf": "Select Timeframe:",
        "run_scan": "Execute Market Scan", "scanning": "Scanning market data...", "processing": "Processing {asset}...",
        "teleport": "➔ Open {asset} ({tf}) in Analytical Terminal",
        "col_asset": "Asset", "col_signal": "Signal", "col_htf": "HTF Trend", "col_price": "Price",
        "col_kijun": "Kijun", "col_reason": "Reason",
        "diag_distance": "Kijun distance {dist} (threshold {zone}) - {gap} to go",
        "diag_zone": "Zone reached, missing: {fails}",
        "diag_f_kumo": "Kumo", "diag_f_chikou": "Chikou",
        "diag_flat": "Tenkan = Kijun - no direction",
        "trend_up": "▲ UP", "trend_down": "▼ DOWN", "trend_flat": "◆ FLAT",
        "sig_strong_buy": "▲▲ STRONG BUY (HTF Confirmed)", "sig_local_buy": "▲ Local BUY",
        "sig_strong_sell": "▼▼ STRONG SELL (HTF Confirmed)", "sig_local_sell": "▼ Local SELL",
        "no_setups": "Scan completed. No valid entry setups found near Kijun-sen.",
        "skipped": "Skipped assets ({n})",
        "stale_scan": "These results are from an earlier scan (the timeframe or data settings have changed since). Run the scan again to refresh them.",
        "radar_broadcast_btn": "📢 Broadcast Active Signals to Telegram ({n})",
        "radar_broadcasting": "Broadcasting verified signals + charts to Telegram channel...",
        "radar_broadcast_ok": "Successfully published {n} institutional signal(s) to Telegram channel!",
        "radar_broadcast_err": "Telegram broadcast failed: {detail}",
        "radar_broadcast_already": "All active signals are already published for this candle.",
        "radar_no_channel_secret": "Add TELEGRAM_CHANNEL_ID to app secrets to enable channel broadcast.",
        "radar_restored": "Scanner results restored from the 24-hour server cache.",
        "no_data": "Market data is currently unavailable.", "reason": "Reason: {detail}",
        "points_outside": "Some A-B-C points are outside the visible 250 candles - press Clear Points or change the timeframe.",
        "chart_price": "Price", "chart_kumo": "Kumo Cloud",
        "chart_minor_high": "Minor High", "chart_minor_low": "Minor Low",
        "chart_major_high": "Major High", "chart_major_low": "Major Low",
        "chart_minor_group": "Minor fractals", "chart_major_group": "Major fractals",
        "chart_time_targets": "Time targets", "hover_high": "High", "hover_low": "Low",
        "hover_kihon": "Kihon suu {k}", "hover_taiyosuu": "Taiyosuu {name} ({n} bars)", "hover_forecast": "forecast",
        "chart_wave": "Wave A-B-C", "chart_cand_c": "Cand. C", "chart_origin": "Cycle Origin",
        "cand_full": "Preliminary C",
        "cand_hover": "<b>Preliminary C:</b> %{customdata:.5f}<extra></extra>",
        "origin_hover": "<b>Cycle Origin:</b> %{customdata:.5f}<extra></extra>",
        "feed_label": "FEED:",
        "pts_bar": "Points selected: <b>{n}/3</b>",
        "pts_bar_3_with_origin": "Points: 3/3 (Origin: Point A)",
        "pts_bar_4": "Points: 4/4 (Origin: locked)",
        "pts_hint": "cand. C",
        "pts_reset_tip": "Click/Tap to clear wave points (Reset Points)",
        "pts_hint_tip": "Preliminary C: extremum of the last 3 bars including the live one, for an early entry. Tap the marker to place a wave point before the fractal forms. Toggle layers in the chart legend - one click switches a whole fractal group. Click 4 to set cycle origin.",
        "telemetry_title": "Account Health",
        "telemetry_live": "LIVE",
        "telemetry_offline": "OFFLINE · last seen {m}m ago",
        "telemetry_unavailable": "OFFLINE — telemetry unavailable",
        "telemetry_locked": "Locked: live from MT5 equity",
        "bybit_title": "BYBIT WALLET (UTA)",
        "bybit_test_mode": "TEST MODE",
        "bybit_status": "Status",
        "bybit_status_manual": "Manual deposit input",
        "bybit_foot_cdn": "CDN proxy active · analytical mode",
        "bybit_offline_keys": "OFFLINE — Bybit keys not configured",
        "bybit_offline_api": "OFFLINE — no response from Bybit API",
        "bybit_locked": "Locked: live from Bybit UTA equity",
        "bybit_empty_treasury": "Bybit treasury is empty ($0.00) — manual deposit input is active for testing.",
        "bybit_equity": "Equity", "bybit_wallet": "Wallet", "bybit_avail": "Available",
        "bybit_exec_btn": "➔ Execute order on Bybit v5 (Linear)",
        "bybit_confirm_trade": "Arm Bybit live order execution",
        "bybit_order_success": "Bybit order executed successfully! Order ID: {oid}",
        "bybit_order_err": "Bybit execution rejected: [{code}] {msg}",
        "bybit_sim_banner": "[TEST MODE] Bybit simulated execution successful: {sym} {side} {qty} lots",
        "bybit_arm_required": "Check the confirmation box to authorize Bybit order dispatch.",
        "bybit_sending": "Transmitting order to Bybit API v5...",
        "risk_title": "Trade parameters (calculated)", "risk_buy": "BUY", "risk_sell": "SELL",
        "entry_mode": "Entry point",
        "entry_hosoda": "Hosoda: C reversal", "entry_break_b": "Point B breakout",
        "entry_market": "At market", "entry_custom": "Custom entry price",
        "entry_custom_label": "Entry price", "entry_custom_hint": "Enter the exact sniper entry price.",
        "trig_level": "Trigger level", "trig_decision": "Decision",
        "dec_market": "Market now", "dec_limit": "Limit at level", "dec_watch": "Wait for close",
        "dec_expired": "Window expired", "dec_invalid": "Not calculated",
        "trig_window": "Window, bars", "trig_expire": "Valid until",
        "trig_confirm": "Confirmation", "trig_confirm_wait": "pending",
        "trig_dist": "Distance from level",
        "risk_confirm_level": "Confirmation level", "risk_entry_time": "Confirmation bar",
        "risk_wait": "Waiting for confirmation: a bar close {dir} {level} is required.",
        "risk_wait_above": "above", "risk_wait_below": "below",
        "risk_entry": "Entry", "risk_entry_plan": "Entry (planned)",
        "risk_stop_buy": "Stop (C − 0.2 ATR)", "risk_stop_sell": "Stop (C + 0.2 ATR)",
        "risk_stop_cloud_buy": "Stop (Kumo − 0.2 ATR)", "risk_stop_cloud_sell": "Stop (Kumo + 0.2 ATR)",
        "risk_target": "Target N", "risk_risk": "Risk", "risk_reward": "Reward", "risk_rr": "Risk : Reward",
        "trig_no_cloud": "Kumo is not ready yet - the stop for a B breakout cannot be calculated.",
        "trig_ref_missing": "Reference candle not found in history - pick the point again.",
        "trig_expired_note": "Watch window expired ({bars} bars after the reference candle). Pick a fresher point or use At market.",
        "trig_rule_note": "Chase rule: distance from level <= {lim} ATR ({atr}) - market entry; beyond that - a limit order at the level itself. Stop buffer 0.2 ATR = {buf}.",
        "risk_pct_label": "Risk per trade, %",
        "risk_pct_help": "Share of equity lost if the stop is hit. Blue Guardian default 0.5 %, step 0.1 %. The EA applies its own hard cap on top of this.",
        "deposit_label": "Deposit, $",
        "deposit_help": "Account equity used to convert the risk percentage into money risk. Auto-bound to MT5 equity or Bybit UTA equity when telemetry is LIVE.",
        "lot_line": "Recommended lot: <b>{lots}</b> (Risk: -{risk} | Target N: +{gain})",
        "lot_too_small": "Calculated size is below minimum step - the EA will reject this order. Reduce the risk distance or increase the deposit.",
        "lot_no_value": "Point value in USD is unavailable for this instrument - lot size cannot be calculated.",
        "risk_outcome": "At {pct}% risk: stop -{loss}% of equity, target +{gain}% of equity. Break-even win rate: {be}%.",
        "risk_units": "Units: Forex - pip 0.0001 (JPY 0.01), others - 1.0 price unit. Point value per 1 lot ~ {pv} USD. ATR used = {atr}.",
        "risk_geom_bad": "Geometry is inverted: the entry is already beyond the stop or the target - distances are shown as absolute values.",
        "risk_zero": "Stop equals the entry price - Risk : Reward and lot size are undefined.",
        "mt5_exec_btn": "➔ Execute order in MetaTrader 5",
        "mt5_need_entry": "Entry is not defined - the order button is locked. Pick a fresher point or another entry mode.",
        "mt5_no_secrets": "Add TELEGRAM_TOKEN and TELEGRAM_CHAT_ID to the app secrets.",
        "mt5_sending": "Sending the order card to Telegram...",
        "mt5_sent": "Order card sent to Telegram. Tap the confirmation button in the chat - the EA acts only after your tap.",
        "mt5_sent_id": "Order {oid} · {sym} {side} · {dec} · {lots} lots · risk {risk}%",
        "mt5_confirm_note": "Telegram never delivers a bot its own messages: without your tap there will be no trade. A second tap on the same card will not open a second position.",
        "mt5_after_watch": "After confirmation the EA arms a watch and enters on a bar close beyond the level.",
        "mt5_after_limit": "After confirmation the EA places a limit order at the level and waits for price to return.",
        "tg_confirm_btn": "✅ Confirm: {sym} {side} {lots} lots",
        "mt5_err": "Gateway error: {detail}",
        "pt_pip": "pips", "pt_point": "pts",
        "err_nodata": "no data", "err_yahoo_nodata": "Yahoo: no data for {detail}",
        "err_td": "TwelveData: {detail}", "err_td_nodata": "TwelveData: no data", "err_exception": "{detail}",
        "err_bybit": "Bybit: {detail}", "err_bybit_nodata": "Bybit: no data for {detail}",
        "err_no_processed": "no data after processing",
        "err_few_bars": "not enough bars (LTF {ltf}/{min_ltf}, HTF {htf}/{min_htf})",
        "err_nan": "indicators not ready (NaN)",
        "err_crypto_hist": "Crypto: not enough {tf} history",
        "crypto_hist_note": "Crypto: only {n} bars available for {tf} - indicators and the AI model may be unavailable.",
        "ai_title": "Alice AI — Probability Analysis",
        "ai_hint": "Select points A, B and C on the chart to run the model.",
        "ai_light_green": "High probability of success", "ai_light_yellow": "Moderate potential",
        "ai_light_red": "Low probability / High risk",
        "ai_details_title": "Alice AI details (for experts)", "ai_target_name": "Target {target}",
        "ai_d_probs": "Outcome probabilities: target {pt}% | stop {ps}% | timeout {p0}%",
        "ai_d_fair": "Fair target probability (target vs stop): {pf}% | Break-even: {be}% (Risk : Reward = 1 : {rr})",
        "ai_d_edge": "Statistical Edge: {edge}% (s.e. +/-{se}%, {neff} distinct waves). Timeouts are excluded; spread and commissions are not included.",
        "ai_det_target": "Target {target} was already crossed at the C bar close: the outcome is known (target reached).",
        "ai_det_stop": "Level C was already broken at the C bar close: the outcome is known (stop).",
        "tg_button": "Send report to Telegram", "tg_sending": "Sending report...", "tg_sent": "Report sent to Telegram.",
        "tg_sent_text": "Chart image is unavailable (install kaleido or matplotlib); a text-only report was sent.",
        "tg_err": "Telegram error: {detail}",
        "tg_no_secrets": "Add TELEGRAM_TOKEN and TELEGRAM_CHAT_ID to the app secrets.",
        "tg_report": "Ichimoku Wave Terminal\n{symbol} | {tf} | {bar}\nPrice: {price}\nHTF trend ({htf}): {trend}\nTarget N: {target}\nAlice AI: {verdict}\nData source: {feed}",
        "tg_up": "Bullish", "tg_down": "Bearish", "tg_flat": "Neutral", "tg_na": "n/a",
        "ai_stats": "Samples: {n} ({neff} distinct waves) | Historical outcomes: target {ft}% / stop {fs}% / timeout {f0}% | Holdout AUC: {auc}",
        "ai_fractals": "Fractals: A - {a}, B - {b}, C - {c}",
        "ai_fr_major": "Major", "ai_fr_minor": "Minor", "ai_fr_pending": "Pending (too recent for Major confirmation)",
        "ai_setup": "Zero-lag inference: entry on bar C (lag {lag}) | Horizon, bars: {h} (A-C time, min {hmin}) | Class B {ab} / C {cls}",
        "ai_cls_major": "major", "ai_cls_minor": "minor",
        "ai_pooled": "Too few waves of this exact class: the model was trained on waves of all fractal classes (scale-free distances).",
        "ai_live": "Point C is recent: its fractal class is not final yet, so the model was trained in real-time mode.",
        "ai_freq_only": "Too few rare outcomes to train a model ({k} of {n} similar waves reached the target, or nearly all did); showing the historical frequency.",
        "ai_na": "n/a",
        "ai_uplift": "Ichimoku-feature uplift (AUC vs wave-geometry-only model): {v}",
        "ai_rel_high": "Model confidence: high", "ai_rel_mod": "Model confidence: moderate",
        "ai_rel_low": "Model confidence: low - the estimate mostly reflects wave geometry, Ichimoku features add little",
        "ai_disclaimer": "Statistical estimate from this instrument's own history, zero-lag: features use bars up to C only. Not a trading signal.",
        "ai_htf_missing": "Higher-timeframe trend is unavailable; a neutral value was used.",
        "ai_err_sklearn": "scikit-learn is not installed. Add it to requirements.txt.",
        "ai_err_fresh": "Point C is outside the loaded history.",
        "ai_err_geom": "Invalid wave geometry: point C must lie between A and B.",
        "ai_err_nan": "Indicators are not ready at point C (not enough history).",
        "ai_err_samples": "Not enough comparable historical waves ({n} found, at least {min} required).",
        "history_partial": "Part of the history could not be loaded ({detail}); the chart may be shorter than usual.",
        "wave_p_caption": "☕ Mode of Non-Action (Mushin) · Market in compression (P-wave). Await the exit from balance.",
        "wave_y_caption": "🌪 Market in expansion (Y-wave) · Broadening range. Discipline over forecast.",
        "cycle_htf": "Senior cycle (HTF)",
        "cycle_kihon": "Base cycle (Kihon)",
        "auth_title": "Ichimoku Wave Terminal — Institutional SaaS",
        "auth_tab_in": "Sign In", "auth_tab_up": "Sign Up",
        "auth_email": "Email", "auth_password": "Password",
        "auth_btn_in": "Sign In", "auth_btn_up": "Create Account",
        "auth_remember": "Keep me signed in for 30 days",
        "auth_remember_off": "Persistent sign-in is unavailable: add extra-streamlit-components to requirements.txt.",
        "auth_restoring": "Restoring session…",
        "auth_err_creds": "Invalid email or password.",
        "auth_err_exists": "User already registered. Please sign in.",
        "auth_err_not_confirmed": "Email is not confirmed yet. Open the confirmation link from our email, then sign in again. If the link has expired, register again to receive a fresh one.",
        "auth_signup_confirm": "Account created. Check your email to confirm, then sign in.",
        "auth_logout": "Log Out",
        "auth_sub_pro": "PRO", "auth_sub_trial": "TRIAL", "auth_sub_expired": "EXPIRED",
        "auth_sub_owner": "PRO · OWNER",
        "auth_trial_days": "{d} days left",
        "auth_paywall": "Your subscription has expired. Please contact the administrator to renew access.",
        "auth_no_config": "Supabase Auth is not configured (SUPABASE_URL / SUPABASE_KEY missing).",
        "tf_grp_min": "Minutes (M1–M30)",
            "tf_grp_hr": "Hours (H1–H12)",
            "tf_grp_dw": "Day & Week",
            "tf_grp_mn": "Months (MN1–MN24)",
            "tf_all_btn": "TF: {tf}",
            "quick_tf_lbl": "Quick Timeframes",
            "png_prep_btn": "Prepare Chart Report (PNG)",
            "png_dl_btn": "Download Chart Report (PNG)",
            "png_making": "Rendering institutional chart report...",
            "auth_sub_unknown": "Subscription check is temporarily unavailable. Please contact the administrator.",
    },
    "ru": {
        "nav": "Навигация", "module": "Выберите модуль:",
        "mode_radar": "Сканер рынка (Радар)", "mode_terminal": "Аналитический терминал",
        "data_settings": "Настройки данных (Радар + Терминал)", "server_time": "Серверное время (MT5):",
        "raw": "Считать субботу и ночь закрытия (сырые данные)",
        "raw_help": "Выкл: суббота и закрытые часы (пт 17:00 NY — вс 17:00 NY) убраны, воскресный вечер остаётся. Вкл: сырые данные провайдера без фильтрации. Крипта всегда 24/7.",
        "clearing": "Убрать клиринг 23:00",
        "clearing_help": "Вырезает час 23:00 серверного времени (в MT5 этот час есть). По умолчанию выключено.",
        "terminal_settings": "Настройки терминала", "symbol": "Инструмент:", "timeframe": "Таймфрейм:",
        "wave_points": "Точки волны (A-B-C-O)", "pt_a": "A (начало)", "pt_b": "B (пик/впадина)", "pt_c": "C (откат)", "pt_o": "O (Исток)",
        "awaiting": "Ожидается {label}...", "awaiting_origin": "Ожидается Исток (клик 4, опционально)",
        "clear_points": "Сбросить точки",
        "refresh": "↻",
        "refresh_help": "Обновить котировки и телеметрию кошелька. Волна A-B-C-O, цели по цене и времени сохраняются.",
        "scanner_title": "Глобальный сканер рынка",
        "filter_active": "Показывать только активные сигналы (Скрыть 'Ждем')",
        "run_scan_all": "Сканировать все таймфреймы", "processing_tf": "Обработка: {asset} / {tf}...",
        "col_tf": "ТФ", "sig_wait": "◇ Ждем", "select_tf": "Выберите таймфрейм:",
        "run_scan": "Запустить сканирование", "scanning": "Сканирование рынка...", "processing": "Обработка: {asset}...",
        "teleport": "➔ Открыть {asset} ({tf}) в Аналитическом терминале",
        "col_asset": "Актив", "col_signal": "Сигнал", "col_htf": "Старший тренд", "col_price": "Цена",
        "col_kijun": "Киджун", "col_reason": "Причина",
        "diag_distance": "До Киджун {dist} (порог {zone}) — ждём ещё {gap}",
        "diag_zone": "Зона есть, нет подтверждения: {fails}",
        "diag_f_kumo": "Облако", "diag_f_chikou": "Чикоу",
        "diag_flat": "Тенкан = Киджун — направление не определено",
        "trend_up": "▲ ВВЕРХ", "trend_down": "▼ ВНИЗ", "trend_flat": "◆ ФЛЭТ",
        "sig_strong_buy": "▲▲ СИЛЬНАЯ ПОКУПКА (старший ТФ подтверждает)", "sig_local_buy": "▲ Локальная ПОКУПКА",
        "sig_strong_sell": "▼▼ СИЛЬНАЯ ПРОДАЖА (старший ТФ подтверждает)", "sig_local_sell": "▼ Локальная ПРОДАЖА",
        "no_setups": "Сканирование завершено. Подходящих точек входа у Киджун-сен не найдено.",
        "skipped": "Пропущенные активы ({n})",
        "stale_scan": "Эти результаты получены в предыдущем сканировании (с тех пор изменились таймфрейм или настройки данных). Запустите сканирование заново, чтобы обновить их.",
        "radar_broadcast_btn": "📢 Опубликовать активные сигналы в Telegram ({n})",
        "radar_broadcasting": "Публикация сигналов и графиков в Telegram-канал...",
        "radar_broadcast_ok": "Успешно опубликовано {n} сетап(ов) в Telegram-канал!",
        "radar_broadcast_err": "Ошибка публикации в Telegram: {detail}",
        "radar_broadcast_already": "Все активные сигналы уже опубликованы для текущих свечей.",
        "radar_no_channel_secret": "Добавьте TELEGRAM_CHANNEL_ID в секреты приложения для публикации в канал.",
        "radar_restored": "Результаты сканера восстановлены из суточного серверного кэша.",
        "no_data": "Рыночные данные сейчас недоступны.", "reason": "Причина: {detail}",
        "points_outside": "Часть точек A-B-C вышла за пределы видимых 250 свечей — нажмите «Сбросить точки» или смените таймфрейм.",
        "chart_price": "Цена", "chart_kumo": "Облако Кумо",
        "chart_minor_high": "Малый максимум", "chart_minor_low": "Малый минимум",
        "chart_major_high": "Главный максимум", "chart_major_low": "Главный минимум",
        "chart_minor_group": "Малые фракталы", "chart_major_group": "Главные фракталы",
        "chart_time_targets": "Временные цели", "hover_high": "Хай", "hover_low": "Лоу",
        "hover_kihon": "Kihon suu {k}", "hover_taiyosuu": "Taiyosuu {name} ({n} баров)", "hover_forecast": "прогноз",
        "chart_wave": "Волна A-B-C", "chart_cand_c": "Предв. C", "chart_origin": "Исток цикла",
        "cand_full": "Предварительная C",
        "cand_hover": "<b>Предварительная C:</b> %{customdata:.5f}<extra></extra>",
        "origin_hover": "<b>Исток цикла:</b> %{customdata:.5f}<extra></extra>",
        "feed_label": "ПОТОК:",
        "pts_bar": "Выбрано точек: <b>{n}/3</b>",
        "pts_bar_3_with_origin": "Выбрано точек: 3/3 (Исток: точка A)",
        "pts_bar_4": "Выбрано точек: 4/4 (Исток: зафиксирован)",
        "pts_hint": "предв. C",
        "pts_reset_tip": "Нажмите, чтобы сбросить точки (Reset Points)",
        "pts_hint_tip": "Предварительный экстремум точки C по последним 3 барам, включая текущий, для раннего входа. Нажмите маркер, чтобы поставить точку волны до формирования фрактала. Слои переключаются в легенде: один клик гасит всю группу фракталов. Клик 4 — исток цикла.",
        "telemetry_title": "Здоровье счёта",
        "telemetry_live": "LIVE",
        "telemetry_offline": "OFFLINE · последний сигнал {m} мин назад",
        "telemetry_unavailable": "OFFLINE — телеметрия недоступна",
        "telemetry_locked": "Синхронизировано с эквити MT5",
        "bybit_title": "BYBIT КОШЕЛЁК (UTA)",
        "bybit_test_mode": "ТЕСТОВЫЙ РЕЖИМ",
        "bybit_status": "Статус",
        "bybit_status_manual": "Ручной ввод депозита",
        "bybit_foot_cdn": "CDN прокси активен · аналитический режим",
        "bybit_offline_keys": "OFFLINE — ключи Bybit не заданы",
        "bybit_offline_api": "OFFLINE — нет ответа Bybit API",
        "bybit_locked": "Синхронизировано с эквити Bybit UTA",
        "bybit_empty_treasury": "Bybit казна пуста ($0.00) — активен ручной ввод депозита для тестов.",
        "bybit_equity": "Эквити", "bybit_wallet": "Кошелёк", "bybit_avail": "Доступно",
        "bybit_exec_btn": "➔ Исполнить ордер на Bybit v5 (Linear)",
        "bybit_confirm_trade": "Подтвердить отправку ордера на Bybit",
        "bybit_order_success": "Ордер Bybit успешно выставлен! ID: {oid}",
        "bybit_order_err": "Bybit отклонил приказ: [{code}] {msg}",
        "bybit_sim_banner": "[ТЕСТОВЫЙ РЕЖИМ] Симуляция ордера Bybit успешна: {sym} {side} {qty} лот",
        "bybit_arm_required": "Отметьте подтверждение для отправки ордера на Bybit.",
        "bybit_sending": "Передача ордера в Bybit API v5...",
        "risk_title": "Параметры сделки (расчет)", "risk_buy": "ПОКУПКА", "risk_sell": "ПРОДАЖА",
        "entry_mode": "Точка входа",
        "entry_hosoda": "Хосода: разворот C", "entry_break_b": "Пробой точки B",
        "entry_market": "По текущей цене", "entry_custom": "Своя цена входа",
        "entry_custom_label": "Цена входа", "entry_custom_hint": "Введите точную цену снайперского входа.",
        "trig_level": "Уровень пробоя", "trig_decision": "Решение",
        "dec_market": "Рынок сейчас", "dec_limit": "Лимит на уровень", "dec_watch": "Ждём закрытия",
        "dec_expired": "Окно истекло", "dec_invalid": "Не рассчитано",
        "trig_window": "Окно, свечей", "trig_expire": "Действует до",
        "trig_confirm": "Подтверждение", "trig_confirm_wait": "ожидается",
        "trig_dist": "Уход от уровня",
        "risk_confirm_level": "Уровень подтверждения", "risk_entry_time": "Бар подтверждения",
        "risk_wait": "Ожидание подтверждения: нужно закрытие свечи {dir} {level}.",
        "risk_wait_above": "выше", "risk_wait_below": "ниже",
        "risk_entry": "Вход", "risk_entry_plan": "Вход (ориентир)",
        "risk_stop_buy": "Стоп (C − 0.2·ATR)", "risk_stop_sell": "Стоп (C + 0.2·ATR)",
        "risk_stop_cloud_buy": "Стоп (Облако − 0.2·ATR)", "risk_stop_cloud_sell": "Стоп (Облако + 0.2·ATR)",
        "risk_target": "Цель N", "risk_risk": "Риск", "risk_reward": "Прибыль", "risk_rr": "Риск : Прибыль",
        "trig_no_cloud": "Облако ещё не готово — стоп для пробоя B рассчитать нельзя.",
        "trig_ref_missing": "Опорная свеча не найдена в истории — выберите точку заново.",
        "trig_expired_note": "Окно наблюдения истекло ({bars} свечей после опорной свечи). Возьмите более свежую точку или режим «По текущей цене».",
        "trig_rule_note": "Правило догона: уход от уровня ≤ {lim}·ATR ({atr}) — вход по рынку; дальше — лимитный ордер на самый уровень. Буфер стопа 0.2·ATR = {buf}.",
        "risk_pct_label": "Риск на сделку, %",
        "risk_pct_help": "Доля депозита, теряемая при срабатывании стопа. Дефолт Blue Guardian 0.5 %, шаг 0.1 %. Советник дополнительно применит свой жесткий потолок риска.",
        "deposit_label": "Депозит, $",
        "deposit_help": "Эквити счета для перевода процента риска в денежный риск. При LIVE-телеметрии подставляется автоматически из MT5 или Bybit UTA.",
        "lot_line": "Рекомендуемый лот: <b>{lots}</b> (Риск: −{risk} | Цель N: +{gain})",
        "lot_too_small": "Расчетный объем меньше минимального шага — советник отклонит приказ. Уменьшите дистанцию риска или увеличьте депозит.",
        "lot_no_value": "Стоимость пункта в USD для этого инструмента недоступна — лот рассчитать нельзя.",
        "risk_outcome": "При риске {pct}%: стоп −{loss}% депозита, цель +{gain}% депозита. Безубыточная доля прибыльных: {be}%.",
        "risk_units": "Пункты: Форекс — пипс 0.0001 (JPY 0.01), прочие — 1.0 ед. цены. Стоимость пункта на 1 лот ≈ {pv} USD. Использованный ATR = {atr}.",
        "risk_geom_bad": "Геометрия вывернута: вход уже за стопом или за целью — дистанции показаны по модулю.",
        "risk_zero": "Стоп совпадает с ценой входа — соотношение R:R и объем не определены.",
        "mt5_exec_btn": "➔ Исполнить приказ в MetaTrader 5",
        "mt5_need_entry": "Вход не определён — кнопка приказа заблокирована. Возьмите более свежую точку или другой режим входа.",
        "mt5_no_secrets": "Добавьте TELEGRAM_TOKEN и TELEGRAM_CHAT_ID в секреты приложения.",
        "mt5_sending": "Передача карточки приказа в Telegram...",
        "mt5_sent": "Карточка приказа отправлена в Telegram. Нажмите кнопку подтверждения в чате — советник действует только после вашего нажатия.",
        "mt5_sent_id": "Приказ {oid} · {sym} {side} · {dec} · {lots} лота · риск {risk}%",
        "mt5_confirm_note": "Telegram не доставляет боту его собственные сообщения: без вашего нажатия сделки не будет. Повторное нажатие той же карточки не откроет вторую позицию.",
        "mt5_after_watch": "После подтверждения советник взведёт наблюдение и войдёт по закрытию свечи за уровнем.",
        "mt5_after_limit": "После подтверждения советник выставит лимитный ордер на уровень и будет ждать возврата цены.",
        "tg_confirm_btn": "✅ Подтвердить: {sym} {side} {lots} лота",
        "mt5_err": "Ошибка шлюза: {detail}",
        "pt_pip": "пипс", "pt_point": "п.",
        "err_nodata": "нет данных", "err_yahoo_nodata": "Yahoo: нет данных для {detail}",
        "err_td": "TwelveData: {detail}", "err_td_nodata": "TwelveData: нет данных", "err_exception": "{detail}",
        "err_bybit": "Bybit: {detail}", "err_bybit_nodata": "Bybit: нет данных для {detail}",
        "err_no_processed": "нет данных после обработки",
        "err_few_bars": "мало баров (LTF {ltf}/{min_ltf}, HTF {htf}/{min_htf})",
        "err_nan": "индикаторы не готовы (NaN)",
        "err_crypto_hist": "Крипта: истории для {tf} недостаточно",
        "crypto_hist_note": "Крипта: для {tf} доступно только {n} свечей — индикаторы и ИИ-модель могут быть недоступны.",
        "ai_title": "Alice AI — анализ вероятности",
        "ai_hint": "Выберите на графике точки A, B и C, чтобы запустить модель.",
        "ai_light_green": "Высокая вероятность успеха", "ai_light_yellow": "Средний потенциал",
        "ai_light_red": "Низкая вероятность / Опасно",
        "ai_details_title": "Подробности Alice AI (для экспертов)", "ai_target_name": "Цель {target}",
        "ai_d_probs": "Вероятности исходов: цель {pt}% | стоп {ps}% | таймаут {p0}%",
        "ai_d_fair": "Честная вероятность цели (цель против стопа): {pf}% | Безубыточная: {be}% (риск : прибыль = 1 : {rr})",
        "ai_d_edge": "Statistical Edge: {edge}% (s.e. +/-{se}%, {neff} различных волн). Таймауты исключены; спред и комиссии не учтены.",
        "ai_det_target": "Цель {target} уже пересечена на закрытии бара C: исход известен (цель достигнута).",
        "ai_det_stop": "Уровень C уже пробит на закрытии бара C: исход известен (стоп).",
        "tg_button": "Отправить отчет в Telegram", "tg_sending": "Отправка отчета...", "tg_sent": "Отчет отправлен в Telegram.",
        "tg_sent_text": "Изображение графика недоступно (установите kaleido или matplotlib); отправлен только текстовый отчет.",
        "tg_err": "Ошибка Telegram: {detail}",
        "tg_no_secrets": "Добавьте TELEGRAM_TOKEN и TELEGRAM_CHAT_ID в секреты приложения.",
        "tg_report": "Ichimoku Wave Terminal\n{symbol} | {tf} | {bar}\nЦена: {price}\nТренд HTF ({htf}): {trend}\nЦель N: {target}\nAlice AI: {verdict}\nИсточник данных: {feed}",
        "tg_up": "Бычий", "tg_down": "Медвежий", "tg_flat": "Нейтральный", "tg_na": "н/д",
        "ai_stats": "Выборка: {n} ({neff} различных волн) | Исторические исходы: цель {ft}% / стоп {fs}% / таймаут {f0}% | AUC на отложенной выборке: {auc}",
        "ai_fractals": "Фракталы: A — {a}, B — {b}, C — {c}",
        "ai_fr_major": "Главный", "ai_fr_minor": "Малый", "ai_fr_pending": "Pending (слишком свежая точка для подтверждения Major)",
        "ai_setup": "Zero-lag: вход на баре C (лаг {lag}) | Горизонт, баров: {h} (время A-C, минимум {hmin}) | Класс B {ab} / C {cls}",
        "ai_cls_major": "главный", "ai_cls_minor": "малый",
        "ai_pooled": "Волн именно этого класса слишком мало: модель обучена на волнах всех классов фракталов (безразмерные дистанции).",
        "ai_live": "Точка C свежая: её класс фрактала ещё не окончателен, поэтому модель обучена в режиме реального времени.",
        "ai_freq_only": "Редких исходов слишком мало для обучения модели ({k} из {n} похожих волн дошли до цели, либо почти все); показана историческая частота.",
        "ai_na": "н/д",
        "ai_uplift": "Вклад признаков Ишимоку (AUC против модели только по геометрии волны): {v}",
        "ai_rel_high": "Уверенность модели: высокая", "ai_rel_mod": "Уверенность модели: умеренная",
        "ai_rel_low": "Уверенность модели: низкая — оценка в основном отражает геометрию волны, признаки Ишимоку добавляют мало",
        "ai_disclaimer": "Статистическая оценка по собственной истории инструмента, zero-lag: признаки только по барам до C включительно. Не торговый сигнал.",
        "ai_htf_missing": "Тренд старшего таймфрейма недоступен, использовано нейтральное значение.",
        "ai_err_sklearn": "Библиотека scikit-learn не установлена. Добавьте её в requirements.txt.",
        "ai_err_fresh": "Точка C вне загруженной истории.",
        "ai_err_geom": "Некорректная геометрия волны: точка C должна лежать между A и B.",
        "ai_err_nan": "На точке C индикаторы ещё не готовы (мало истории).",
        "ai_err_samples": "Недостаточно похожих исторических волн (найдено {n}, нужно минимум {min}).",
        "history_partial": "Часть истории не загрузилась ({detail}); график может быть короче обычного.",
        "wave_p_caption": "☕ Режим Недеяния (Мусин) · Рынок в сжатии (Волна P). Ожидайте выхода из баланса.",
        "wave_y_caption": "🌪 Рынок в расширении (Волна Y) · Рупор. Дисциплина важнее прогноза.",
        "cycle_htf": "Старший цикл (HTF)",
        "cycle_kihon": "Базовый цикл (Kihon)",
        "auth_title": "Ichimoku Wave Terminal — Institutional SaaS",
        "auth_tab_in": "Вход", "auth_tab_up": "Регистрация",
        "auth_email": "Email", "auth_password": "Пароль",
        "auth_btn_in": "Войти", "auth_btn_up": "Создать аккаунт",
        "auth_remember": "Запомнить меня на 30 дней",
        "auth_remember_off": "Постоянный вход недоступен: добавьте extra-streamlit-components в requirements.txt.",
        "auth_restoring": "Восстанавливаю сессию…",
        "auth_err_creds": "Неверный email или пароль.",
        "auth_err_exists": "Пользователь уже зарегистрирован. Пожалуйста, войдите.",
        "auth_err_not_confirmed": "Почта ещё не подтверждена. Откройте ссылку из нашего письма и войдите снова. Если ссылка устарела — зарегистрируйтесь заново, придёт свежая.",
        "auth_signup_confirm": "Аккаунт создан. Проверьте почту для подтверждения, затем войдите.",
        "auth_logout": "Выйти",
        "auth_sub_pro": "PRO", "auth_sub_trial": "TRIAL", "auth_sub_expired": "ИСТЕКЛА",
        "auth_sub_owner": "PRO · ВЛАДЕЛЕЦ",
        "auth_trial_days": "осталось {d} дн.",
        "auth_paywall": "Срок действия вашей подписки истёк. Обратитесь к администратору для продления доступа.",
        "auth_no_config": "Supabase Auth не настроен (нет SUPABASE_URL / SUPABASE_KEY).",
        "tf_grp_min": "Минуты (M1–M30)",
            "tf_grp_hr": "Часы (H1–H12)",
            "tf_grp_dw": "День и Неделя",
            "tf_grp_mn": "Месяцы (MN1–MN24)",
            "tf_all_btn": "ТФ: {tf}",
            "quick_tf_lbl": "Быстрые таймфреймы",
            "png_prep_btn": "Сформировать отчёт (PNG)",
            "png_dl_btn": "Скачать график-отчёт (PNG)",
            "png_making": "Формируем отчёт высокого качества...",
            "auth_sub_unknown": "Проверка подписки временно недоступна. Свяжитесь с администратором.",
    },
}




def asset_label(name):
    return ASSET_LABELS_EN.get(name, name) if LANG == "en" else name




def t(key, **kw):
    text = I18N.get(LANG, {}).get(key) or I18N["en"].get(key, key)
    return text.format(**kw) if kw else text




def cand_trace_name():
    return t("chart_cand_c")




def feed_source():
    return st.session_state.get("data_feed_source", FEED_NONE)




def feed_badge_html():
    src = feed_source()
    src_color = "#a88a45" if "Fallback" in src else "rgba(100,100,100,1.0)"
    return (f"<div class='feed-badge'>{t('feed_label')} "
            f"<b style='color:{src_color};'>{src}</b></div>")




def polar_anchor(df_plot, px, py):
    row = df_plot.iloc[int(px)]
    hi, lo = float(row["High"]), float(row["Low"])
    if abs(py - hi) <= abs(py - lo):
        return hi, 14, "bottom", 8, "bottom"
    return lo, -14, "top", -12, "top"




def E(code, **kw):
    return (code, kw)




def fmt_err(err):
    if isinstance(err, tuple):
        return t("err_" + err[0], **err[1])
    return str(err)




def _secret_values():
    vals = [API_KEY]
    for k in ("TELEGRAM_TOKEN", "TELEGRAM_CHANNEL_ID", "MT5_SECRET_TOKEN", "SUPABASE_KEY",
              "BYBIT_API_KEY", "BYBIT_API_SECRET", "BYBIT_PROXY_URL"):
        try:
            v = st.secrets.get(k, "")
            if v:
                vals.append(str(v))
        except Exception:
            pass
    return [v for v in vals if v and len(v) >= 6]




def safe_err(e):
    txt = e if isinstance(e, str) else f"{type(e).__name__}: {e}"
    for s in _secret_values():
        txt = txt.replace(s, "***")
    return txt




def mt5_symbol(asset_key):
    base = re.sub(r"\(.*?\)", "", asset_key)
    base = re.sub(r"[\s/]+", "", base).strip().upper()
    if not base or not base.isascii():
        route = ASSET_ROUTER.get(asset_key)
        src = route["sym"] if route else asset_key
        base = re.sub(r"[\s/]+", "", src).upper()
    return base




def price_digits(price):
    if price >= 1000:
        return 2
    if price >= 10:
        return 3
    return 5




def fmt_dist(v):
    if v >= 100:
        return f"{v:.1f}"
    if v >= 1:
        return f"{v:.2f}"
    return f"{v:.5f}"




def fmt_diag(d):
    if not d:
        return ""
    kind, kw = d
    if kind == "distance":
        return t("diag_distance", dist=fmt_dist(kw["dist"]), zone=fmt_dist(kw["zone"]), gap=fmt_dist(kw["gap"]))
    if kind == "zone":
        return t("diag_zone", fails=", ".join(t("diag_f_" + f) for f in kw["fails"]))
    return t("diag_" + kind)




def point_size(route):
    sym = route["sym"]
    if "/" in sym and "BTC" not in sym and "XAU" not in sym:
        return (0.01, "pt_pip") if sym.endswith("JPY") else (0.0001, "pt_pip")
    return (1.0, "pt_point")




def _fx_last(sym_yf):
    try:
        dfx, errx = fetch_yahoo(sym_yf, "M15")
        if errx or dfx.empty:
            return None
        v = float(dfx["Close"].iloc[-1])
        return v if v > 0.0 else None
    except Exception:
        return None




def pip_value_usd(asset_key, current_price, psize):
    route = ASSET_ROUTER.get(asset_key)
    sym = route["sym"] if route else asset_key
    if is_bybit_asset(route) or "BTC" in sym or "ETH" in sym or "SOL" in sym:
        return 1.0 * psize
    if "XAU" in sym:
        return 100.0 * psize
    if "/" not in sym:
        return 1.0 * psize
    amount = 100000.0 * psize
    quote = sym.split("/")[1]
    if quote == "USD":
        return amount
    if quote == "JPY":
        if "USD/JPY" in sym and current_price > 0.0:
            rate = current_price
        else:
            rate = _fx_last("USDJPY=X") or USDJPY_APPROX
        return amount / rate if rate > 0.0 else amount / USDJPY_APPROX
    if quote == "AUD":
        rate = _fx_last("AUDUSD=X") or AUDUSD_APPROX
        return amount * rate
    rate = _fx_last(f"{quote}USD=X")
    return amount * rate if rate else amount




def fmt_money(v, ccy):
    s = f"{v:,.2f}".replace(",", " ")
    return f"{s} {ccy}" if ccy else s




def fmt_points(v, size):
    p = v / size
    s = f"{p:,.1f}" if size < 1 else f"{p:,.2f}"
    return s.replace(",", " ")




def risk_card_html(head, rows, accent):
    body = "".join(f"<tr><td class='rl'>{k}</td><td class='rv'>{v}</td></tr>" for k, v in rows)
    return (f"<div class='risk-card' style='border-left-color:{accent}'>"
            f"<div class='risk-hd'>{head}</div><table class='risk-tb'>{body}</table></div>")




def points_bar_text(n):
    if n < 3:
        status = t("pts_bar", n=int(n))
    elif n == 3:
        status = t("pts_bar_3_with_origin")
    else:
        status = t("pts_bar_4")
    status = re.sub(r"<[^>]+>", "", status)
    return f"{status}  ·  {t('pts_hint')}"




def detect_default_lang():
    try:
        al = st.context.headers.get("Accept-Language", "").lower()
        return "Русский" if "ru" in al else "English"
    except Exception:
        return DEFAULT_LANG




def detect_mobile_ua():
    try:
        ua = st.context.headers.get("User-Agent", "") or ""
    except Exception:
        return False
    if re.search(r"iPad|Tablet|PlayBook|Silk|Kindle", ua, re.I):
        return False
    return bool(re.search(r"Android|iPhone|iPod|Windows Phone|IEMobile|Mobile Safari", ua, re.I))




def chart_ui(mobile):
    if mobile:
        return dict(height=560, margin=dict(l=8, r=58, t=48, b=64), tick_div=5, tick_angle=0,
                    tick_font=dict(size=9), y_font=dict(size=9),
                    legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="center", x=0.5,
                                font=dict(size=8), groupclick="togglegroup"),
                    ann_font=8, vlabel_font=8, mark_minor=4, mark_major=8, wave_mark=7)
    return dict(height=750, margin=dict(l=20, r=110, t=40, b=120), tick_div=10, tick_angle=45,
                tick_font=None, y_font=None,
                legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5,
                            font=dict(size=9), groupclick="togglegroup"),
                ann_font=10, vlabel_font=9, mark_minor=5, mark_major=10, wave_mark=8)




def candidate_c_extreme(df_plot, bars=CAND_C_BARS):
    n = len(df_plot)
    if n < 2:
        return None
    lb = max(1, min(int(bars), n))
    win = df_plot.iloc[n - lb:]
    ref = df_plot.iloc[-2]
    tk, kj = float(ref["tenkan"]), float(ref["kijun"])
    if np.isfinite(tk) and np.isfinite(kj) and tk != kj:
        down = tk < kj
    elif np.isfinite(kj):
        down = float(ref["Close"]) < kj
    else:
        down = True
    if down:
        pos = int(np.argmax(win["High"].to_numpy(dtype=float)))
        px = float(win["High"].iloc[pos])
        kind = "high"
    else:
        pos = int(np.argmin(win["Low"].to_numpy(dtype=float)))
        px = float(win["Low"].iloc[pos])
        kind = "low"
    row = win.iloc[pos]
    atr = float(row["ATR"])
    if not np.isfinite(atr) or atr <= 0.0:
        atr = float((win["High"] - win["Low"]).mean())
    if not np.isfinite(atr) or atr <= 0.0:
        atr = abs(px) * 0.0005
    y = px + STOP_BUFFER_ATR * atr if kind == "high" else px - STOP_BUFFER_ATR * atr
    x = n - lb + pos
    return {"x": x, "price": px, "y": y, "kind": kind, "down": down,
            "t": df_plot.index[x], "bars": lb}




def enforce_visible_extremes(df_plot):
    mh = df_plot["Major_High"].to_numpy(dtype=bool).copy()
    ml = df_plot["Major_Low"].to_numpy(dtype=bool).copy()
    if len(df_plot) == 0:
        return mh, ml
    try:
        hi_pos = int(df_plot.index.get_loc(df_plot["High"].idxmax()))
        lo_pos = int(df_plot.index.get_loc(df_plot["Low"].idxmin()))
    except Exception:
        hi_pos = int(np.argmax(df_plot["High"].to_numpy(dtype=float)))
        lo_pos = int(np.argmin(df_plot["Low"].to_numpy(dtype=float)))
    mh[hi_pos] = True
    ml[lo_pos] = True
    return mh, ml




# ===== SPEC v3.04 (SUPABASE AUTH + PERSISTENT SESSION) =====
def cookie_get(name):
    if _CM is None:
        return None
    try:
        v = _CM.get(name)
        return v or None
    except Exception:
        return None




def cookie_set(name, value, days=REMEMBER_DAYS, op="ck_set"):
    if _CM is None or not value:
        return
    try:
        _CM.set(name, value, expires_at=datetime.now() + timedelta(days=days), key=op)
    except TypeError:
        try:
            _CM.set(name, value, key=op)
        except Exception:
            pass
    except Exception:
        pass




def cookie_delete(name, op="ck_del"):
    if _CM is None:
        return
    try:
        _CM.delete(name, key=op)
    except Exception:
        pass




def supabase_auth_config():
    try:
        url = str(st.secrets.get("SUPABASE_URL", "")).rstrip("/")
        key = str(st.secrets.get("SUPABASE_KEY", ""))
    except Exception:
        return "", ""
    return url, key




def _is_owner(email):
    return str(email or "").strip().lower() in OWNER_EMAILS




def auth_sign_in(email, password):
    url, key = supabase_auth_config()
    if not url or not key:
        return False, "no_config"
    try:
        r = requests.post(
            f"{url}/auth/v1/token?grant_type=password",
            json={"email": email, "password": password},
            headers={"apikey": key, "Content-Type": "application/json"},
            timeout=10,
        )
        try:
            res = r.json()
        except Exception:
            return False, f"HTTP {r.status_code}"
        if r.status_code != 200 or "access_token" not in res:
            msg = str(res.get("error_description") or res.get("msg") or res.get("error") or "")
            low = msg.lower()
            if "confirm" in low:
                return False, "not_confirmed"
            if "invalid" in low or "credentials" in low:
                return False, "creds"
            return False, msg or f"HTTP {r.status_code}"
        return True, res
    except Exception as e:
        return False, safe_err(e)




def auth_sign_up(email, password):
    url, key = supabase_auth_config()
    if not url or not key:
        return False, "no_config"
    try:
        r = requests.post(
            f"{url}/auth/v1/signup",
            json={"email": email, "password": password},
            headers={"apikey": key, "Content-Type": "application/json"},
            timeout=10,
        )
        try:
            res = r.json()
        except Exception:
            return False, f"HTTP {r.status_code}"
        if r.status_code not in (200, 201):
            msg = str(res.get("error_description") or res.get("msg") or res.get("error") or "")
            low = msg.lower()
            if "already" in low or "registered" in low or "exists" in low:
                return False, "exists"
            return False, msg or f"HTTP {r.status_code}"
        return True, res
    except Exception as e:
        return False, safe_err(e)




def auth_refresh(refresh_token):
    url, key = supabase_auth_config()
    if not url or not key or not refresh_token:
        return False, None
    try:
        r = requests.post(
            f"{url}/auth/v1/token?grant_type=refresh_token",
            json={"refresh_token": refresh_token},
            headers={"apikey": key, "Content-Type": "application/json"},
            timeout=10,
        )
        try:
            res = r.json()
        except Exception:
            return False, None
        if r.status_code != 200 or "access_token" not in res:
            return False, None
        return True, res
    except Exception:
        return False, None




def auth_fetch_profile(user_id, token):
    url, key = supabase_auth_config()
    if not url or not key or not user_id:
        st.session_state["auth_diag"] = "profile: NO_URL / NO_KEY / NO_UID"
        return None
    endpoint = f"{url}/rest/v1/profiles?id=eq.{user_id}&select=*"
    attempts = (
        ("user", {"apikey": key, "Authorization": f"Bearer {token}", "Accept": "application/json"}),
        ("key", {"apikey": key, "Authorization": f"Bearer {key}", "Accept": "application/json"}),
    )
    notes = []
    for label, headers in attempts:
        try:
            r = requests.get(endpoint, headers=headers, timeout=10)
            if r.status_code != 200:
                notes.append(f"{label}=HTTP {r.status_code}")
                continue
            rows = r.json()
            if isinstance(rows, list) and rows:
                st.session_state["auth_diag"] = f"profile OK ({label})"
                return rows[0]
            notes.append(f"{label}=empty")
        except Exception as e:
            notes.append(f"{label}={safe_err(e)[:70]}")
    st.session_state["auth_diag"] = "profile: " + " | ".join(notes)
    return None




def auth_extract_user(data):
    user = data.get("user") or {}
    uid = user.get("id") or data.get("id")
    email = user.get("email") or data.get("email")
    return uid, email




def auth_apply_session(data, fallback_email="", remember=False, op="ck_set"):
    uid, email = auth_extract_user(data)
    email = email or fallback_email
    token = data.get("access_token")
    st.session_state["auth_user"] = {"id": uid, "email": email}
    st.session_state["auth_token"] = token
    st.session_state["auth_profile"] = auth_fetch_profile(uid, token)
    st.session_state["auth_logout_pending"] = False
    st.session_state["auth_logout_cleaned"] = False
    rt = data.get("refresh_token")
    if remember and rt:
        cookie_set(REMEMBER_COOKIE, rt, op=op)
    elif not remember:
        cookie_delete(REMEMBER_COOKIE, op="ck_del_login")
    return True




def auth_try_restore():
    if not COOKIES_OK or st.session_state.get("auth_user") is not None:
        return False
    if st.session_state.get("auth_logout_pending"):
        if not st.session_state.get("auth_logout_cleaned"):
            st.session_state["auth_logout_cleaned"] = True
            cookie_delete(REMEMBER_COOKIE, op="ck_del_pending")
        return False
    rt = cookie_get(REMEMBER_COOKIE)
    if not rt:
        return False
    ok, data = auth_refresh(rt)
    if not ok:
        cookie_delete(REMEMBER_COOKIE, op="ck_del_stale")
        return False
    auth_apply_session(data, remember=True, op="ck_rotate")
    st.session_state["auth_restored"] = True
    return True




def _parse_valid_until(v):
    try:
        ts = pd.to_datetime(v, utc=True, errors="coerce")
        return ts if pd.notna(ts) else None
    except Exception:
        return None




def subscription_state(profile, email=None):
    if _is_owner(email):
        return "owner", None
    if not profile:
        return "trial", None
    status = str(profile.get("subscription_status", "trial")).lower()
    vu = _parse_valid_until(profile.get("valid_until"))
    now = pd.Timestamp.now(tz="UTC")
    if status == "expired" or (vu is not None and vu <= now):
        return "expired", 0
    days = int(math.ceil((vu - now).total_seconds() / 86400)) if vu is not None else None
    if status == "active":
        return "pro", days
    return "trial", days




def subscription_locked():
    user = st.session_state.get("auth_user") or {}
    state, _d = subscription_state(st.session_state.get("auth_profile"), user.get("email"))
    return state == "expired"




def render_auth_gate():
    st.markdown(f"<div class='auth-title'>{t('auth_title')}</div>", unsafe_allow_html=True)
    _url_chk, _key_chk = supabase_auth_config()
    _, col_mid, _ = st.columns([1, 2, 1] if not MOBILE else [0.15, 3, 0.15])
    with col_mid:
        if not _url_chk or not _key_chk:
            st.warning(t("auth_no_config"))
        with st.container(key="auth_gate_box"):
            tab_in, tab_up = st.tabs([t("auth_tab_in"), t("auth_tab_up")])
            with tab_in:
                email_in = st.text_input(t("auth_email"), key="auth_email_in")
                pass_in = st.text_input(t("auth_password"), type="password", key="auth_pass_in")
                if st.button(t("auth_btn_in"), key="auth_signin", **WIDE):
                    with st.spinner("Supabase Auth…"):
                        ok, data = auth_sign_in(email_in.strip(), pass_in)
                    if ok:
                        remember = bool(st.session_state.get("auth_remember", True))
                        auth_apply_session(data, email_in.strip(), remember, op="ck_set_in")
                    elif data == "no_config":
                        st.error(t("auth_no_config"))
                    elif data == "creds":
                        st.error(t("auth_err_creds"))
                    elif data == "not_confirmed":
                        st.warning(t("auth_err_not_confirmed"))
                    else:
                        st.error(str(data))
                st.checkbox(t("auth_remember"), value=True, key="auth_remember", disabled=not COOKIES_OK)
                if not COOKIES_OK:
                    st.caption(t("auth_remember_off"))
            with tab_up:
                email_up = st.text_input(t("auth_email"), key="auth_email_up")
                pass_up = st.text_input(t("auth_password"), type="password", key="auth_pass_up")
                if st.button(t("auth_btn_up"), key="auth_signup", **WIDE):
                    with st.spinner("Supabase Auth…"):
                        ok, data = auth_sign_up(email_up.strip(), pass_up)
                    if ok:
                        if data.get("access_token"):
                            auth_apply_session(data, email_up.strip(), True, op="ck_set_up")
                        else:
                            st.success(t("auth_signup_confirm"))
                    elif data == "no_config":
                        st.error(t("auth_no_config"))
                    elif data == "exists":
                        st.error(t("auth_err_exists"))
                    else:
                        st.error(str(data))




def render_user_hud():
    user = st.session_state.get("auth_user") or {}
    email = str(user.get("email") or "—")
    profile = st.session_state.get("auth_profile")
    state, days = subscription_state(profile, email)
    if state == "owner":
        badge, badge_color = f"🟢 {t('auth_sub_owner')}", "#3f7d5c"
    elif state == "pro":
        badge, badge_color = f"🟢 {t('auth_sub_pro')}", "#3f7d5c"
    elif state == "trial":
        badge = f"🟡 {t('auth_sub_trial')}"
        if days is not None:
            badge += f" · {t('auth_trial_days', d=max(days, 0))}"
        badge_color = "#a88a45"
    else:
        badge, badge_color = f"🔴 {t('auth_sub_expired')}", "#9a5252"
    st.markdown(
        f"<div class='user-hud'>"
        f"<div class='uh-email'>{email}</div>"
        f"<div class='uh-badge' style='color:{badge_color};'>{badge}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )
    diag = str(st.session_state.get("auth_diag", ""))
    if diag and not diag.startswith("profile OK") and not _is_owner(email):
        st.caption(t("auth_sub_unknown"))
        if AUTH_DEBUG:
            st.caption(diag)
    treasury.render_sidebar_cta(state, _is_owner(email), LANG, WIDE)
    if st.button(t("auth_logout"), key="auth_logout_btn", **WIDE):
        st.session_state["auth_logout_pending"] = True
        st.session_state["auth_logout_cleaned"] = False
        cookie_delete(REMEMBER_COOKIE, op="ck_del_out")
        st.session_state["auth_user"] = None
        st.session_state["auth_token"] = None
        st.session_state["auth_profile"] = None
        st.session_state["auth_diag"] = ""
        st.session_state["auth_restored"] = False
        st.session_state["show_treasury"] = False
        st.session_state["radar_out2"] = None
        st.session_state["radar_chart_ctx"] = {}
        st.session_state.pop("treasury_active_inv", None)
        time.sleep(0.6)
        st.rerun()
# ===== /SPEC v3.04 =====




def inject_css(mobile):
    base_css = """
.block-container { padding-top: 4rem; padding-bottom: 2rem; max-width: 100%; }
.app-title {
color: var(--text-color);
font-size: clamp(1.05rem, 4.5vw, 1.75rem);
line-height: 1.25;
margin-top: 0.2rem;
overflow-wrap: anywhere;
white-space: normal;
}
.stPlotlyChart .modebar { opacity: 1; }
.st-key-iwt_cm {
height: 0 !important; min-height: 0 !important;
margin: 0 !important; padding: 0 !important;
overflow: hidden; opacity: 0; pointer-events: none;
}
.feed-badge {
font-size: 0.75rem;
color: var(--text-color);
opacity: 0.7;
letter-spacing: 0.04em;
line-height: 1.2;
margin: 0 0 2px 0;
white-space: nowrap;
overflow: hidden;
text-overflow: ellipsis;
}
.feed-badge b { font-weight: 600; color: var(--text-color); opacity: 1; }
.st-key-chart_shell { position: relative; }
.st-key-refresh_term { display: flex; justify-content: flex-end; margin: 0 0 0.25rem 0; }
.st-key-refresh_term button {
height: 28px; width: 30px; min-height: 0 !important;
display: inline-flex; align-items: center; justify-content: center;
padding: 0 !important; margin: 0;
border: 1px solid rgba(128, 128, 128, 0.25);
border-radius: 2px;
background: var(--secondary-background-color);
color: var(--text-color);
box-shadow: none;
transition: background-color .15s ease, border-color .15s ease;
}
.st-key-refresh_term button p, .st-key-refresh_term button span {
font-size: 15px !important; line-height: 1 !important; margin: 0 !important;
color: var(--text-color);
font-family: "Segoe UI Symbol", "Apple Symbols", "Noto Sans Symbols 2", "DejaVu Sans", sans-serif;
}
.st-key-refresh_term button:hover {
background: var(--background-color);
border-color: var(--text-color);
}
.st-key-refresh_term button:active { background: var(--secondary-background-color); }
.st-key-chart_shell .st-key-refresh_term {
position: absolute; top: 6px; left: 4px; z-index: 7;
display: block; width: 30px; height: 28px;
margin: 0 !important; padding: 0 !important; pointer-events: none;
}
.st-key-chart_shell .st-key-refresh_term button { pointer-events: auto; }
    .st-key-png_top_btn { display: flex; justify-content: flex-end; margin: 0 0 0.25rem 0; }
    .st-key-png_top_btn button {
    height: 28px; width: 46px; min-height: 0 !important;
    display: inline-flex; align-items: center; justify-content: center;
    padding: 0 6px !important; margin: 0;
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-radius: 2px;
    background: var(--secondary-background-color);
    color: var(--text-color);
    box-shadow: none;
    transition: background-color .15s ease, border-color .15s ease;
    }
    .st-key-png_top_btn button p, .st-key-png_top_btn button span {
    font-size: 11px !important; font-weight: 600 !important; letter-spacing: 0.04em;
    line-height: 1 !important; margin: 0 !important;
    color: var(--text-color);
    }
    .st-key-png_top_btn button:hover {
    background: var(--background-color);
    border-color: var(--text-color);
    }
    .st-key-chart_shell .st-key-png_top_btn {
    position: absolute; top: 6px; left: 40px; z-index: 7;
    display: block; width: 46px; height: 28px;
    margin: 0 !important; padding: 0 !important; pointer-events: none;
    }
    .st-key-chart_shell .st-key-png_top_btn button { pointer-events: auto; }
.st-key-pts_bar_btn { margin: 2px 0 4px 0; }
.st-key-pts_bar_btn button {
width: 100%; height: 28px; min-height: 28px !important;
padding: 0 10px !important;
background: var(--secondary-background-color);
color: var(--text-color);
border: 1px solid rgba(128, 128, 128, 0.25);
border-radius: 2px;
box-shadow: none;
display: inline-flex; align-items: center; justify-content: center;
font-weight: 500; letter-spacing: 0.01em;
transition: background-color .15s ease, border-color .15s ease;
}
.st-key-pts_bar_btn button p, .st-key-pts_bar_btn button span {
font-size: 0.8rem !important; color: var(--text-color) !important;
margin: 0 !important; line-height: 1 !important;
font-variant-numeric: tabular-nums;
white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.st-key-pts_bar_btn button:hover {
background: var(--background-color);
border-color: var(--text-color);
}
.st-key-pts_bar_btn button:active { background: var(--secondary-background-color); }
.st-key-teleport_btn { margin: 0.4rem 0 0.2rem 0; }
.st-key-teleport_btn button {
width: 100%; min-height: 44px; padding: 0.5rem 1rem !important;
background: var(--primary-color);
color: var(--background-color);
border: 1px solid var(--primary-color);
border-radius: 2px;
font-weight: 600; letter-spacing: 0.01em; box-shadow: none;
transition: opacity .15s ease;
}
.st-key-teleport_btn button p, .st-key-teleport_btn button span {
color: var(--background-color) !important;
font-size: 0.95rem !important; line-height: 1.3 !important;
}
.st-key-teleport_btn button:hover { opacity: 0.92; }
.st-key-mt5_send_order { margin: 0.4rem 0 0.2rem 0; }
.st-key-exec_order_btn { margin: 0.4rem 0 0.2rem 0; }
.st-key-mt5_send_order button, .st-key-exec_order_btn button {
width: 100%; min-height: 44px; padding: 0.5rem 1rem !important;
background: var(--primary-color);
color: var(--background-color);
border: 1px solid var(--primary-color);
border-radius: 2px;
font-weight: 600; letter-spacing: 0.01em; box-shadow: none;
transition: opacity .15s ease;
}
.st-key-mt5_send_order button p, .st-key-mt5_send_order button span,
.st-key-exec_order_btn button p, .st-key-exec_order_btn button span {
color: var(--background-color) !important;
font-size: 0.95rem !important; line-height: 1.3 !important;
}
.st-key-mt5_send_order button:hover, .st-key-exec_order_btn button:hover { opacity: 0.92; }
.st-key-mt5_send_order button:disabled, .st-key-exec_order_btn button:disabled {
background: var(--secondary-background-color);
border-color: rgba(128, 128, 128, 0.25);
color: var(--text-color);
opacity: 0.45;
cursor: not-allowed;
}
.st-key-mt5_send_order button:disabled p, .st-key-mt5_send_order button:disabled span,
.st-key-exec_order_btn button:disabled p, .st-key-exec_order_btn button:disabled span {
color: var(--text-color) !important;
opacity: 0.6;
}
.risk-card {
box-sizing: border-box;
width: calc(100% - 4px);
border: 1px solid rgba(128, 128, 128, 0.45);
border-left: 4px solid var(--text-color);
background: var(--secondary-background-color);
padding: 12px 18px;
margin: 0.35rem 2px 0.65rem 2px;
border-radius: 3px;
}
.risk-hd {
font-size: 0.74rem; letter-spacing: 0.08em; text-transform: uppercase;
color: var(--text-color); opacity: 0.65;
margin-bottom: 6px; padding: 0 2px;
}
.risk-tb { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
.risk-tb td {
padding: 4px 2px; font-size: 0.86rem;
border-bottom: 1px solid rgba(128, 128, 128, 0.16);
}
.risk-tb tr:last-child td { border-bottom: none; }
.risk-tb td.rl {
color: var(--text-color); opacity: 0.7;
white-space: nowrap; padding-left: 2px; padding-right: 14px;
}
.risk-tb td.rv { color: var(--text-color); text-align: right; font-weight: 600; padding-right: 2px; }
.lot-line {
border-top: 1px solid rgba(128, 128, 128, 0.32);
border-bottom: 1px solid rgba(128, 128, 128, 0.32);
margin: 4px 0 8px 0; padding: 7px 0;
font-size: 0.95rem; color: var(--text-color);
font-variant-numeric: tabular-nums;
}
.lot-line b { font-size: 1.08rem; letter-spacing: 0.01em; }
.telemetry-hud {
background: var(--secondary-background-color);
border: 1px solid rgba(128, 128, 128, 0.25);
border-radius: 2px;
padding: 8px 12px;
margin: 0 0 0.5rem 0;
font-size: 0.82rem;
font-variant-numeric: tabular-nums;
}
.telemetry-hud .th-title {
font-size: 0.70rem; letter-spacing: 0.08em; text-transform: uppercase;
color: var(--text-color); opacity: 0.7;
margin-bottom: 6px;
display: flex; align-items: center; gap: 6px; overflow-wrap: anywhere;
}
.telemetry-hud .th-dot {
width: 8px; height: 8px; border-radius: 50%;
display: inline-block; flex-shrink: 0;
}
.telemetry-live .th-dot { background: #3f7d5c; animation: th-pulse 1.4s infinite ease-in-out; }
.telemetry-offline .th-dot { background: #95a5a6; }
@keyframes th-pulse {
0%, 100% { opacity: 1; transform: scale(1); }
50% { opacity: 0.55; transform: scale(1.25); }
}
.telemetry-hud .th-row {
display: grid; grid-template-columns: auto 1fr;
gap: 2px 10px; line-height: 1.55;
}
.telemetry-hud .th-k { color: var(--text-color); opacity: 0.65; white-space: nowrap; }
.telemetry-hud .th-v { color: var(--text-color); text-align: right; font-weight: 600; }
.telemetry-hud .th-foot {
margin-top: 4px; font-size: 0.70rem;
color: var(--text-color); opacity: 0.55; overflow-wrap: anywhere;
}
.auth-title {
text-align: center;
color: var(--text-color);
font-size: clamp(1.0rem, 3.5vw, 1.4rem);
font-weight: 600;
letter-spacing: 0.02em;
margin: 4vh 0 1.5rem 0;
overflow-wrap: anywhere;
}
.st-key-auth_gate_box {
border: 1px solid rgba(128, 128, 128, 0.25);
background: var(--secondary-background-color);
border-radius: 2px;
padding: 1.25rem 1.5rem 1.5rem 1.5rem;
max-width: 440px;
margin: 0 auto;
}
.st-key-auth_signin button, .st-key-auth_signup button {
width: 100%; min-height: 44px; padding: 0.5rem 1rem !important;
background: var(--primary-color);
color: var(--background-color);
border: 1px solid var(--primary-color);
border-radius: 2px;
font-weight: 600; letter-spacing: 0.01em; box-shadow: none;
transition: opacity .15s ease;
}
.st-key-auth_signin button:hover, .st-key-auth_signup button:hover { opacity: 0.92; }
.user-hud {
border: 1px solid rgba(128, 128, 128, 0.25);
background: var(--secondary-background-color);
border-radius: 2px;
padding: 8px 12px;
margin: 0 0 0.5rem 0;
font-size: 0.82rem;
font-variant-numeric: tabular-nums;
}
.user-hud .uh-email {
color: var(--text-color); font-weight: 600;
overflow-wrap: anywhere; margin-bottom: 4px;
}
.user-hud .uh-badge {
font-size: 0.72rem; letter-spacing: 0.06em; font-weight: 600;
}
.st-key-auth_logout_btn { margin: 0 0 0.5rem 0; }
.st-key-auth_logout_btn button {
width: 100%; height: 32px; min-height: 32px !important;
padding: 0 10px !important;
background: var(--secondary-background-color);
color: var(--text-color);
border: 1px solid rgba(128, 128, 128, 0.25);
border-radius: 2px;
box-shadow: none;
font-weight: 500; letter-spacing: 0.01em;
transition: background-color .15s ease, border-color .15s ease;
}
.st-key-auth_logout_btn button:hover {
background: var(--background-color);
border-color: var(--text-color);
}
"""
    mobile_rules = """
.block-container { padding-top: 3.2rem !important; padding-left: 0.6rem !important;
padding-right: 0.6rem !important; padding-bottom: 3.4rem !important; }
h1, h2, h3 { margin-top: 0.2rem !important; line-height: 1.25 !important; overflow-wrap: anywhere; }
h2 { font-size: clamp(1.05rem, 4.5vw, 1.75rem) !important; }
.modebar-btn { padding: 3px 5px !important; }
.risk-tb td { font-size: 0.8rem; }
.lot-line { font-size: 0.88rem; }
.st-key-pts_bar_btn { position: fixed; left: 0.6rem; right: 0.6rem; bottom: 0.4rem;
z-index: 60; margin: 0 !important; pointer-events: auto !important; }
.st-key-pts_bar_btn button {
background: var(--secondary-background-color);
box-shadow: 0 -1px 6px rgba(0,0,0,0.10);
pointer-events: auto !important;
}
.st-key-chart_shell .st-key-refresh_term { top: 5px; left: 2px; }
    .st-key-chart_shell .st-key-png_top_btn { top: 5px; left: 37px; }
[data-testid="stElementToolbar"] { opacity: 1 !important; visibility: visible !important; }
"""
    css = f"""<style>
{base_css}
@media (max-width: 768px) {{
{mobile_rules}
}}
@media (hover: none) {{
.stPlotlyChart .modebar {{ opacity: 1 !important; }}
[data-testid="stElementToolbar"] {{ opacity: 1 !important; visibility: visible !important; }}
}}
{mobile_rules if mobile else ""}
</style>"""
    st.markdown(css, unsafe_allow_html=True)




def align_start(df, rule):
    if df.empty:
        return df
    if rule == "3MS":
        ok = np.asarray(df.index.month.isin([1, 4, 7, 10]))
    elif rule == "6MS":
        ok = np.asarray(df.index.month.isin([1, 7]))
    elif rule == "24MS":
        ok = np.asarray(df.index.month == 1) & np.asarray(df.index.year % 2 == 0)
    else:
        return df
    pos = np.flatnonzero(ok)
    return df.iloc[pos[0]:] if len(pos) else df.iloc[0:0]




def resample_ohlc(df, rule):
    if df.empty:
        return df
    df = align_start(df, rule)
    if df.empty:
        return df
    kw = {} if "MS" in rule else {"origin": "start_day"}
    out = df.resample(rule, label="left", closed="left", **kw).agg(
        {"Open": "first", "High": "max", "Low": "min", "Close": "last"}
    ).dropna()
    return out.loc[(out["High"] >= out["Low"]) & (out["Close"] > 0)]




def drop_weekend_ny(df_utc):
    if df_utc.empty:
        return df_utc
    ny = df_utc.index.tz_convert("America/New_York")
    dow = np.asarray(ny.dayofweek)
    hour = np.asarray(ny.hour)
    closed = (dow == 5) | ((dow == 4) & (hour >= 17)) | ((dow == 6) & (hour < 17))
    return df_utc.iloc[np.flatnonzero(~closed)]




def glue_sunday(df):
    if df.empty:
        return df
    df = df.sort_index()
    shift = pd.to_timedelta((np.asarray(df.index.dayofweek) == 6).astype(int), unit="D")
    out = df.copy()
    out.index = df.index + shift
    return out.groupby(level=0).agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"})




SERVER_CHOICES = ["Auto (EET)", "NY close (UTC+2/+3)", "UTC+2", "UTC+3", "UTC"]




def to_server_time(df_utc, choice):
    out = df_utc.copy()
    if choice == "NY close (UTC+2/+3)":
        out.index = out.index.tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)
    else:
        tz = {
            "Auto (EET)": "Europe/Bucharest",
            "UTC+2": timezone(timedelta(hours=2)),
            "UTC+3": timezone(timedelta(hours=3)),
            "UTC": timezone.utc,
        }[choice]
        out.index = out.index.tz_convert(tz).tz_localize(None)
    return out




def drop_clearing_hour(df_srv, choice):
    if df_srv.empty or choice == "UTC":
        return df_srv
    return df_srv[np.asarray(df_srv.index.hour) != 23]




def is_fx_asset(route):
    sym = route["sym"]
    return ("/" in sym) and ("BTC" not in sym)




def is_bybit_asset(route):
    return bool(route) and route.get("prov") == "bybit"




def is_crypto_asset(route):
    sym = route["sym"].upper()
    return any(sym.startswith(p) for p in CRYPTO_PREFIXES)




def htf_for(asset_key, tf):
    base = TERMINAL_HTF_MAP.get(tf, tf)
    if is_crypto_asset(ASSET_ROUTER[asset_key]):
        return CRYPTO_HTF_OVERRIDE.get(tf, base)
    return base




def prepare_ohlc(df_utc, tf, is_fx, raw, drop_clearing, server_choice):
    if df_utc.empty:
        return df_utc
    filter_on = is_fx and not raw
    df = df_utc.copy()
    if tf in ("W1", "MN1", "MN3", "MN6", "MN24"):
        df.index = df.index.tz_localize(None)
        if tf in RESAMPLE_RULE:
            df = resample_ohlc(df, RESAMPLE_RULE[tf])
    else:
        if filter_on:
            df = drop_weekend_ny(df)
        if not df.empty:
            df = to_server_time(df, server_choice)
            if filter_on and drop_clearing:
                df = drop_clearing_hour(df, server_choice)
        if tf in RESAMPLE_RULE:
            df = resample_ohlc(df, RESAMPLE_RULE[tf])
        if tf == "D1" and filter_on:
            df = glue_sunday(df)
    if not df.empty:
        df = df[~df.index.duplicated(keep="last")].sort_index()
    return df




@st.cache_data(ttl=300, show_spinner=False)
def fetch_yahoo(sym, interval):
    yf_int, per = YF_MAP[interval]
    try:
        df = yf.download(sym, period=per, interval=yf_int, progress=False, auto_adjust=True)
        if df is None or df.empty:
            return pd.DataFrame(), E("yahoo_nodata", detail=f"{sym} ({yf_int})")
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.rename(columns=lambda x: str(x).capitalize())
        df = df[["Open", "High", "Low", "Close"]].dropna()
        idx = df.index
        df.index = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
        df = df[~df.index.duplicated(keep="last")].sort_index()
        return df, None
    except Exception as e:
        return pd.DataFrame(), E("exception", detail=safe_err(e))




def bybit_proxy_url():
    try:
        proxy = str(st.secrets.get("BYBIT_PROXY_URL", "")).strip().rstrip("/")
    except Exception:
        return ""
    return proxy if proxy.startswith("https://") else ""




def get_bybit_endpoints():
    endpoints = []
    proxy = bybit_proxy_url()
    if proxy:
        endpoints.append(proxy)
    endpoints.extend(BYBIT_DIRECT_ENDPOINTS)
    return endpoints




def bybit_host_label(base_url):
    try:
        proxy = bybit_proxy_url()
        url = str(base_url).rstrip("/")
        if proxy and url == proxy:
            return BYBIT_PROXY_LABEL
        return url.replace("https://", "").replace("http://", "")
    except Exception:
        return "gateway"




@st.cache_data(ttl=30, show_spinner=False)
def _bybit_kline_probe(sym, interval, category="linear"):
    params = {"category": category, "symbol": sym, "interval": interval, "limit": BYBIT_KLINE_LIMIT}
    headers = {"User-Agent": BYBIT_UA, "Accept": "application/json"}
    direct_err = None
    proxy_err = None
    proxy_endpoint = bybit_proxy_url()
    for base_url in get_bybit_endpoints():
        label = bybit_host_label(base_url)
        is_proxy = bool(proxy_endpoint and str(base_url).rstrip("/") == proxy_endpoint)
        try:
            r = requests.get(f"{base_url}/v5/market/kline", params=params,
                             headers=headers, timeout=BYBIT_HTTP_TIMEOUT)
            if r.status_code != 200:
                err = E("bybit", detail=f"HTTP {r.status_code} ({label})")
                if is_proxy:
                    proxy_err = err
                elif direct_err is None:
                    direct_err = err
                continue
            try:
                res = r.json()
            except Exception:
                err = E("bybit", detail=f"HTTP 200 non-JSON ({label})")
                if is_proxy:
                    proxy_err = err
                elif direct_err is None:
                    direct_err = err
                continue
            if not isinstance(res, dict):
                err = E("bybit", detail=f"malformed payload ({label})")
                if is_proxy:
                    proxy_err = err
                elif direct_err is None:
                    direct_err = err
                continue
            if res.get("retCode") != 0:
                err = E("bybit", detail=f"[{res.get('retCode')}] {res.get('retMsg')}")
                if is_proxy:
                    proxy_err = err
                elif direct_err is None:
                    direct_err = err
                continue
            rows = (res.get("result") or {}).get("list") or []
            if not rows:
                err = E("bybit_nodata", detail=f"{sym} ({interval})")
                if is_proxy:
                    proxy_err = err
                elif direct_err is None:
                    direct_err = err
                continue
            recs = []
            for row in rows:
                try:
                    recs.append((int(row[0]), float(row[1]), float(row[2]),
                                 float(row[3]), float(row[4]), float(row[5])))
                except (TypeError, ValueError, IndexError):
                    continue
            if not recs:
                err = E("bybit_nodata", detail=f"{sym} ({interval})")
                if is_proxy:
                    proxy_err = err
                elif direct_err is None:
                    direct_err = err
                continue
            df = pd.DataFrame(recs, columns=["ms", "Open", "High", "Low", "Close", "Volume"])
            df.index = pd.to_datetime(df["ms"], unit="ms", utc=True)
            df = df.drop(columns=["ms"])
            df = df[~df.index.duplicated(keep="last")].sort_index()
            df = df[(df["High"] >= df["Low"]) & (df["Close"] > 0)]
            if df.empty:
                err = E("bybit_nodata", detail=f"{sym} ({interval})")
                if is_proxy:
                    proxy_err = err
                elif direct_err is None:
                    direct_err = err
                continue
            return df, None, str(base_url).rstrip("/")
        except Exception as e:
            err = E("exception", detail=safe_err(e))
            if is_proxy:
                proxy_err = err
            elif direct_err is None:
                direct_err = err
            continue
    final_err = proxy_err or direct_err or E("bybit_nodata", detail=f"{sym} ({interval})")
    return pd.DataFrame(), final_err, ""




def fetch_bybit_kline(sym, interval, category="linear"):
    df, err, gw = _bybit_kline_probe(sym, interval, category)
    try:
        if not df.empty:
            proxy = bybit_proxy_url()
            st.session_state["bybit_active_gw"] = (
                BYBIT_GW_PROXY if (proxy and gw == proxy) else BYBIT_GW_DIRECT
            )
    except Exception:
        pass
    return df, err




def _bybit_credentials():
    try:
        return (str(st.secrets.get("BYBIT_API_KEY", "")),
                str(st.secrets.get("BYBIT_API_SECRET", "")))
    except Exception:
        return "", ""




@st.cache_data(ttl=5, show_spinner=False)
def _bybit_wallet_probe():
    key, secret = _bybit_credentials()
    if not key or not secret:
        return None, BYBIT_DIAG_NOKEYS
    qs = "accountType=UNIFIED"
    proxy_endpoint = bybit_proxy_url()
    proxy_err = None
    direct_err = None
    for base_url in get_bybit_endpoints():
        label = bybit_host_label(base_url)
        is_proxy = bool(proxy_endpoint and str(base_url).rstrip("/") == proxy_endpoint)
        ts = str(int(time.time() * 1000))
        payload = ts + key + BYBIT_RECV_WINDOW + qs
        try:
            sign = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
        except Exception as e:
            return None, safe_err(e)
        headers = {
            "User-Agent": BYBIT_UA,
            "Accept": "application/json",
            "X-BAPI-API-KEY": key,
            "X-BAPI-TIMESTAMP": ts,
            "X-BAPI-RECV-WINDOW": BYBIT_RECV_WINDOW,
            "X-BAPI-SIGN": sign,
            "Content-Type": "application/json",
        }
        try:
            r = requests.get(f"{base_url}/v5/account/wallet-balance?{qs}",
                             headers=headers, timeout=BYBIT_HTTP_TIMEOUT)
            if r.status_code != 200:
                msg = f"HTTP {r.status_code} ({label})"
                if is_proxy:
                    proxy_err = msg
                elif direct_err is None:
                    direct_err = msg
                continue
            try:
                res = r.json()
            except Exception:
                msg = f"HTTP 200 non-JSON ({label})"
                if is_proxy:
                    proxy_err = msg
                elif direct_err is None:
                    direct_err = msg
                continue
            if not isinstance(res, dict):
                msg = f"malformed payload ({label})"
                if is_proxy:
                    proxy_err = msg
                elif direct_err is None:
                    direct_err = msg
                continue
            rc = res.get("retCode")
            if rc != 0:
                msg = f"[{rc}] {res.get('retMsg')}"
                if is_proxy:
                    proxy_err = msg
                elif direct_err is None:
                    direct_err = msg
                continue
            lst = (res.get("result") or {}).get("list") or []
            if not lst:
                msg = f"empty result ({label})"
                if is_proxy:
                    proxy_err = msg
                elif direct_err is None:
                    direct_err = msg
                continue
            acc = lst[0] or {}


            def _f(v):
                try:
                    return float(v) if v not in (None, "") else 0.0
                except (TypeError, ValueError):
                    return 0.0


            gateway = BYBIT_PROXY_GATEWAY if label == BYBIT_PROXY_LABEL else label
            return {
                "equity": _f(acc.get("totalEquity")),
                "wallet_balance": _f(acc.get("totalWalletBalance")),
                "avail_margin": _f(acc.get("totalAvailableBalance")),
                "updated_at": pd.Timestamp.now(tz="UTC"),
                "status": "LIVE",
                "gateway": gateway,
            }, BYBIT_DIAG_OK
        except Exception as e:
            msg = safe_err(e)
            if is_proxy:
                proxy_err = msg
            elif direct_err is None:
                direct_err = msg
            continue
    return None, (proxy_err or direct_err or BYBIT_DIAG_NONE)




def fetch_bybit_wallet():
    w, diag = _bybit_wallet_probe()
    st.session_state["bybit_diag_err"] = diag
    return w




def bybit_qty_step(sym):
    sym = sym.upper()
    if sym == "BTCUSDT": return 0.001
    if sym == "ETHUSDT": return 0.01
    if sym == "SOLUSDT": return 0.1
    return 0.01




def send_bybit_order(sym, side, order_type, qty, price, sl, tp, order_id):
    key, secret = _bybit_credentials()
    if not key or not secret:
        return False, "NO_KEYS", "Missing API credentials"
    body = {
        "category": "linear",
        "symbol": sym,
        "side": side,
        "orderType": order_type,
        "qty": str(qty),
        "stopLoss": str(sl),
        "takeProfit": str(tp),
        "tpslMode": "Full",
        "tpOrderType": "Market",
        "slOrderType": "Market",
        "positionIdx": 0,
        "orderLinkId": order_id
    }
    if order_type == "Limit" and price is not None:
        body["price"] = str(price)
    raw_json = json.dumps(body, separators=(',', ':'))
    for base_url in get_bybit_endpoints():
        ts = str(int(time.time() * 1000))
        payload = ts + key + BYBIT_RECV_WINDOW + raw_json
        try:
            sign = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
        except Exception as e:
            return False, "SIGN_ERR", safe_err(e)
        headers = {
            "User-Agent": BYBIT_UA,
            "Accept": "application/json",
            "X-BAPI-API-KEY": key,
            "X-BAPI-TIMESTAMP": ts,
            "X-BAPI-RECV-WINDOW": BYBIT_RECV_WINDOW,
            "X-BAPI-SIGN": sign,
            "Content-Type": "application/json",
        }
        try:
            r = requests.post(f"{base_url}/v5/order/create", data=raw_json, headers=headers, timeout=BYBIT_HTTP_TIMEOUT)
            if r.status_code != 200:
                continue
            try:
                res = r.json()
            except Exception:
                continue
            rc = res.get("retCode")
            if rc == 0:
                return True, None, None
            else:
                return False, str(rc), res.get("retMsg", "Unknown error")
        except Exception:
            continue
    return False, "NETWORK_ERR", "No response from Bybit endpoints"
class TDError(Exception):
    pass




def _td_request(sym, base_int, end_date=None):
    params = {"symbol": sym, "interval": base_int, "apikey": API_KEY, "outputsize": TD_PAGE_SIZE, "timezone": "UTC"}
    if end_date:
        params["end_date"] = end_date
    try:
        r = requests.get("https://api.twelvedata.com/time_series", params=params, timeout=15)
        res = r.json()
        if not isinstance(res, dict) or "values" not in res:
            msg = res.get("message") if isinstance(res, dict) else None
            return pd.DataFrame(), (E("td", detail=msg) if msg else E("td_nodata"))
        df = pd.DataFrame(res["values"])
        df["datetime"] = pd.to_datetime(df["datetime"], utc=True)
        df = df.set_index("datetime").sort_index()
        for col in ["open", "high", "low", "close"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df.rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close"})
        df = df[["Open", "High", "Low", "Close"]].dropna()
        df = df[~df.index.duplicated(keep="last")]
        return df, None
    except Exception as e:
        return pd.DataFrame(), E("exception", detail=safe_err(e))




@st.cache_data(ttl=6 * 3600, show_spinner=False)
def _td_old_page(sym, base_int, end_date):
    df, err = _td_request(sym, base_int, end_date)
    if err:
        raise TDError(err)
    return df




def _next_monday(ts):
    d = ts.normalize()
    return d + pd.Timedelta(days=(7 - d.dayofweek) % 7 or 7)




@st.cache_data(ttl=60, show_spinner=False)
def _resolve_feed(asset_key, interval):
    route = ASSET_ROUTER[asset_key]
    if is_bybit_asset(route):
        base_tf = BYBIT_BASE_TF.get(interval, interval)
        df_bybit, err_bybit, gw = _bybit_kline_probe(
            route["sym"], BYBIT_TF_MAP[base_tf], route.get("cat", "linear"))
        if not df_bybit.empty:
            proxy = bybit_proxy_url()
            src = FEED_BYBIT_PROXY if (proxy and gw == proxy) else FEED_BYBIT
            return df_bybit, None, src
        if route.get("yf"):
            df_yf, err_yf = fetch_yahoo(route["yf"], interval)
            if not df_yf.empty:
                return df_yf, None, FEED_YAHOO_FB
        return pd.DataFrame(), err_bybit, FEED_NONE
    if route["prov"] == "yahoo":
        df, err = fetch_yahoo(route["yf"], interval)
        return df, err, (FEED_YAHOO if not df.empty else FEED_NONE)
    base_int = TF_MAP[BASE_TF.get(interval, interval)]
    df, err = _td_request(route["sym"], base_int)
    if err or df.empty:
        return df, err or E("td_nodata"), FEED_NONE
    frames, page, partial_err = [df], df, None
    for _ in range(TD_PAGES.get(interval, 1) - 1):
        if len(page) < TD_PAGE_SIZE - 100:
            break
        end = _next_monday(page.index.min())
        try:
            page = _td_old_page(route["sym"], base_int, end.strftime("%Y-%m-%d %H:%M:%S"))
        except TDError as ex:
            err_t = ex.args[0]
            detail = str(err_t[1].get("detail", "")) if isinstance(err_t, tuple) else ""
            if "no data" not in detail.lower():
                partial_err = err_t
            break
        if page.empty:
            break
        frames.append(page)
    out = pd.concat(frames).sort_index()
    out = out[~out.index.duplicated(keep="last")]
    return out, partial_err, (FEED_TD if not out.empty else FEED_NONE)




def fetch_smart_data(asset_key, interval, track=True):
    df, err, source = _resolve_feed(asset_key, interval)
    if track:
        st.session_state["data_feed_source"] = source
        if source == FEED_BYBIT_PROXY:
            st.session_state["bybit_active_gw"] = BYBIT_GW_PROXY
        elif source == FEED_BYBIT:
            st.session_state["bybit_active_gw"] = BYBIT_GW_DIRECT
    return df, err




@st.cache_data(ttl=4, show_spinner=False)
def fetch_account_telemetry():
    try:
        url = st.secrets.get("SUPABASE_URL", "")
        key = st.secrets.get("SUPABASE_KEY", "")
    except Exception:
        return None
    if not url or not key:
        return None
    try:
        r = requests.get(
            f"{url.rstrip('/')}/rest/v1/account_telemetry",
            params={"order": "updated_at.desc", "limit": "1"},
            headers={"apikey": key, "Authorization": f"Bearer {key}", "Accept": "application/json"},
            timeout=5,
        )
        if r.status_code != 200:
            return None
        rows = r.json()
        if not isinstance(rows, list) or not rows:
            return None
        return rows[0]
    except Exception:
        return None




def render_telemetry_hud():
    row = fetch_account_telemetry()
    if row is None:
        html = (
            "<div class='telemetry-hud telemetry-offline'>"
            "<div class='th-title'>"
            f"<span class='th-dot'></span>{t('telemetry_title')}: {t('telemetry_unavailable')}"
            "</div></div>"
        )
        st.markdown(html, unsafe_allow_html=True)
        return False, None
    try:
        updated_at = pd.to_datetime(row.get("updated_at"), utc=True, errors="coerce")
    except Exception:
        updated_at = pd.NaT
    now = pd.Timestamp.now(tz="UTC")
    age_sec = float((now - updated_at).total_seconds()) if pd.notna(updated_at) else 99999.0
    is_live = age_sec < TELEMETRY_LIVE_SECONDS
    account = row.get("account_id", "—")
    try:
        balance = float(row.get("balance", 0.0))
        equity = float(row.get("equity", 0.0))
        dd_today = float(row.get("drawdown_today", 0.0))
        dd_total = float(row.get("drawdown_total", 0.0))
    except (TypeError, ValueError):
        balance, equity, dd_today, dd_total = 0.0, 0.0, 0.0, 0.0
    status = str(row.get("status", "—"))
    cap = TELEMETRY_DAILY_CAP
    if dd_today >= cap:
        dd_color = "#9a5252"
    elif dd_today >= cap * 0.7:
        dd_color = "#a88a45"
    else:
        dd_color = "#3f7d5c"
    cls = "telemetry-live" if is_live else "telemetry-offline"
    dot_label = t("telemetry_live") if is_live else t("telemetry_offline", m=int(age_sec // 60))
    foot = updated_at.strftime("%Y-%m-%d %H:%M:%S UTC") if pd.notna(updated_at) else "—"
    html = (
        f"<div class='telemetry-hud {cls}'>"
        f"<div class='th-title'><span class='th-dot'></span>{t('telemetry_title')}: {dot_label}</div>"
        f"<div class='th-row'>"
        f"<span class='th-k'>Account</span><span class='th-v'>{account}</span>"
        f"<span class='th-k'>Balance</span><span class='th-v'>{fmt_money(balance, 'USD')}</span>"
        f"<span class='th-k'>Equity</span><span class='th-v'>{fmt_money(equity, 'USD')}</span>"
        f"<span class='th-k'>Daily DD</span><span class='th-v' style='color:{dd_color}'>{dd_today:.2f}% (cap {cap:.1f}%)</span>"
        f"<span class='th-k'>Total DD</span><span class='th-v'>{dd_total:.2f}%</span>"
        f"<span class='th-k'>Status</span><span class='th-v'>{status}</span>"
        f"</div>"
        f"<div class='th-foot'>{foot}</div>"
        f"</div>"
    )
    st.markdown(html, unsafe_allow_html=True)
    return is_live, equity if is_live else None




def render_bybit_hud():
    w = fetch_bybit_wallet()
    key, secret = _bybit_credentials()
    if w is None:
        if key and secret:
            html = (
                "<div class='telemetry-hud telemetry-live'>"
                f"<div class='th-title'><span class='th-dot' style='background:#a88a45;'></span>"
                f"{t('bybit_title')}: {t('bybit_test_mode')}</div>"
                "<div class='th-row'>"
                f"<span class='th-k'>{t('bybit_equity')}</span><span class='th-v' style='color:#a88a45;'>$0.00 USDT</span>"
                f"<span class='th-k'>{t('bybit_status')}</span><span class='th-v'>{t('bybit_status_manual')}</span>"
                "</div>"
                f"<div class='th-foot'>{t('bybit_foot_cdn')}</div>"
                "</div>"
            )
            st.markdown(html, unsafe_allow_html=True)
            return False, 0.0
        else:
            msg = t("bybit_offline_keys")
            html = (
                "<div class='telemetry-hud telemetry-offline'>"
                f"<div class='th-title'><span class='th-dot'></span>{t('bybit_title')}: {msg}</div>"
                "</div>"
            )
            st.markdown(html, unsafe_allow_html=True)
            return False, None
    eq = float(w.get("equity", 0.0))
    wb = float(w.get("wallet_balance", 0.0))
    am = float(w.get("avail_margin", 0.0))
    ts = w.get("updated_at")
    stamp = ts.strftime("%Y-%m-%d %H:%M:%S UTC") if isinstance(ts, pd.Timestamp) else "—"
    gw = str(w.get("gateway", ""))
    foot = f"{stamp} · {gw}" if gw else stamp
    eq_color = "#3f7d5c" if eq > 0.0 else "#a88a45"
    html = (
        "<div class='telemetry-hud telemetry-live'>"
        f"<div class='th-title'><span class='th-dot'></span>{t('bybit_title')}: {t('telemetry_live')}</div>"
        "<div class='th-row'>"
        f"<span class='th-k'>{t('bybit_equity')}</span><span class='th-v' style='color:{eq_color}'>{fmt_money(eq, 'USDT')}</span>"
        f"<span class='th-k'>{t('bybit_wallet')}</span><span class='th-v'>{fmt_money(wb, 'USDT')}</span>"
        f"<span class='th-k'>{t('bybit_avail')}</span><span class='th-v'>{fmt_money(am, 'USDT')}</span>"
        "</div>"
        f"<div class='th-foot'>{foot}</div>"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)
    return True, eq




def deposit_widget():
    if bybit_mode:
        if wallet_live_flag and wallet_equity is not None and wallet_equity > 0.0:
            st.session_state["account_deposit"] = float(wallet_equity)
            st.number_input(t("deposit_label"), disabled=True, format="%.2f",
                            key="account_deposit", help=t("deposit_help"))
            st.caption(t("bybit_locked"))
            return
        st.number_input(t("deposit_label"), min_value=0.0, max_value=1e9, step=100.0,
                        format="%.2f", key="account_deposit", help=t("deposit_help"))
        st.caption(t("bybit_empty_treasury"))
        return
    elif telemetry_live_flag and telemetry_live_equity is not None:
        st.session_state["account_deposit"] = float(telemetry_live_equity)
        st.number_input(t("deposit_label"), disabled=True, format="%.2f",
                        key="account_deposit", help=t("deposit_help"))
        st.caption(t("telemetry_locked"))
        return
    st.number_input(t("deposit_label"), min_value=0.0, max_value=1e9, step=1000.0,
                    format="%.0f", key="account_deposit", help=t("deposit_help"))




def add_indicators(df):
    out = df.copy()
    prev = out["Close"].shift(1)
    out["ATR"] = pd.concat(
        [out["High"] - out["Low"], (out["High"] - prev).abs(), (out["Low"] - prev).abs()], axis=1
    ).max(axis=1).rolling(14).mean()
    high, low = out["High"], out["Low"]
    out["tenkan"] = (high.rolling(9).max() + low.rolling(9).min()) / 2
    out["kijun"] = (high.rolling(26).max() + low.rolling(26).min()) / 2
    out["raw_senkou_a"] = (out["tenkan"] + out["kijun"]) / 2
    out["raw_senkou_b"] = (high.rolling(52).max() + low.rolling(52).min()) / 2
    out["senkou_a"] = out["raw_senkou_a"].shift(26)
    out["senkou_b"] = out["raw_senkou_b"].shift(26)
    out["chikou"] = out["Close"].shift(-26)
    out["Minor_High"] = (
        (high >= high.shift(1)) & (high > high.shift(2)) &
        (high > high.shift(-1)) & (high > high.shift(-2))
    )
    out["Minor_Low"] = (
        (low <= low.shift(1)) & (low < low.shift(2)) &
        (low < low.shift(-1)) & (low < low.shift(-2))
    )
    out["Major_High"], out["Major_Low"] = True, True
    for i in range(1, 11):
        out["Major_High"] &= (high >= high.shift(i)) & (high > high.shift(-i))
        out["Major_Low"] &= (low <= low.shift(i)) & (low < low.shift(-i))
    return out




def fmt_price(price):
    if price >= 1000:
        return f"{price:.2f}"
    if price >= 10:
        return f"{price:.3f}"
    return f"{price:.5f}"




def tick_fmt(price):
    if price >= 1000:
        return ".2f"
    if price >= 10:
        return ".3f"
    return ".5f"




def axis_time_fmt(tf):
    if tf in MN_MONTHS:
        return "%m.%Y"
    if tf in ("D1", "W1"):
        return "%d.%m.%y"
    return "%d.%m %H:%M"




def _forecast_clock(df_plot, tf, is_fx):
    idx = df_plot.index
    if tf in MN_MONTHS or len(idx) < 3:
        return None
    diffs = pd.Series(np.diff(idx.values))
    step = diffs.median()
    if pd.isna(step) or step <= pd.Timedelta(0):
        return None
    anchor = jump = None
    if is_fx and tf != "W1":
        big = diffs[diffs > step * 1.5]
        if len(big):
            gap = big.mode().iloc[0]
            pos = int(diffs[diffs == gap].index[0])
            cand = idx[pos] + step
            anchor = (cand.dayofweek, cand.hour, cand.minute)
            jump = gap - step
    return step, anchor, jump




def bar_time_at(df_plot, x, tf, is_fx, clock=None):
    idx = df_plot.index
    n = len(idx)
    x = int(x)
    if n == 0:
        return pd.Timestamp.now(), True
    if 0 <= x < n:
        return idx[x], False
    if x < 0:
        return idx[0], True
    k = x - (n - 1)
    if tf in MN_MONTHS:
        return idx[-1] + pd.DateOffset(months=MN_MONTHS[tf] * k), True
    clock = _forecast_clock(df_plot, tf, is_fx) if clock is None else clock
    if clock is None:
        return idx[-1] + pd.Timedelta(hours=k), True
    step, anchor, jump = clock
    ts = idx[-1]
    for _ in range(k):
        ts = ts + step
        if anchor is not None and (ts.dayofweek, ts.hour, ts.minute) == anchor:
            ts = ts + jump
    return ts, True




def fmt_bar_time(ts, tf, compact):
    if tf in MN_MONTHS:
        return ts.strftime("%m.%Y" if compact else "%Y-%m")
    if tf in ("D1", "W1"):
        return ts.strftime("%d.%m.%y" if compact else "%Y-%m-%d")
    return ts.strftime("%d.%m %H:%M" if compact else "%Y-%m-%d %H:%M")




def time_target_label(base, ts, forecast, tf, mobile):
    mark = "≈" if forecast else ""
    d = fmt_bar_time(ts, tf, mobile)
    return f"{mark}{base} ({d})"




def hosoda_targets(a, b, c):
    if b > a:
        return {"V": b + (b - c), "N": c + (b - a), "E": b + (b - a), "NT": c + (c - a)}
    return {"V": b - (c - b), "N": c - (a - b), "E": b - (a - b), "NT": c - (a - c)}




def trigger_plan(df, abc, mode, tf, is_fx, last_close):
    if mode not in TRIG_WATCH_BARS or len(abc) != 3 or len(df) < 3:
        return None
    rA, rB, rC = abc
    buy = rB["y"] > rA["y"]
    bars = TRIG_WATCH_BARS[mode]
    ref_t = rC["t"] if mode == "hosoda" else rB["t"]
    if ref_t not in df.index:
        return {"ok": False, "why": "ref_missing"}
    rp = int(df.index.get_loc(ref_t))
    rb = df.iloc[rp]
    atr_last = float(df["ATR"].iloc[-2])
    if not np.isfinite(atr_last):
        atr_last = float(df["ATR"].iloc[-1])
    atr_now = atr_last if np.isfinite(atr_last) else 0.0
    atr_ref = float(rb["ATR"]) if np.isfinite(rb["ATR"]) else atr_now
    if mode == "hosoda":
        level = float(rb["High"]) if buy else float(rb["Low"])
        buf = STOP_BUFFER_ATR * atr_ref
        stop = float(rC["y"]) - buf if buy else float(rC["y"]) + buf
        stop_src = "c"
    else:
        level = float(rB["y"])
        cb = df.iloc[-2]
        sa_v, sb_v = float(cb["senkou_a"]), float(cb["senkou_b"])
        if not (np.isfinite(sa_v) and np.isfinite(sb_v)):
            return {"ok": False, "why": "no_cloud"}
        buf = STOP_BUFFER_ATR * atr_now
        stop = min(sa_v, sb_v) - buf if buy else max(sa_v, sb_v) + buf
        stop_src = "cloud"
    conf_t = None
    if rp + 1 < len(df) - 1:
        seg = df.iloc[rp + 1:-1]
        mask = (seg["Close"] > level) if buy else (seg["Close"] < level)
        hits = np.flatnonzero(mask.to_numpy())
        if len(hits):
            conf_t = df.index[rp + 1 + int(hits[0])]
    clock = _forecast_clock(df, tf, is_fx)
    step = clock[0] if clock else pd.Timedelta(hours=1)
    now_ts = df.index[-1]
    if conf_t is not None:
        expire = bar_time_at(df, len(df) - 1 + bars, tf, is_fx, clock)[0]
    else:
        expire = bar_time_at(df, rp + bars, tf, is_fx, clock)[0] + step
    away = abs(last_close - level)
    dist_atr = (away / atr_now) if atr_now > 0 else None
    at_or_better = (last_close <= level) if buy else (last_close >= level)
    if conf_t is not None:
        if at_or_better or (atr_now > 0 and away <= ATR_CHASE_LIMIT * atr_now):
            dec, entry_eff = "market", last_close
        else:
            dec, entry_eff = "limit", level
    else:
        if expire > now_ts:
            dec, entry_eff = "watch", level
        else:
            dec, entry_eff = "expired", level
    return {"ok": True, "buy": buy, "level": level, "stop": stop, "stop_src": stop_src,
            "ref_t": ref_t, "bars": bars, "expire": expire, "conf_t": conf_t,
            "atr_now": atr_now, "atr_ref": atr_ref, "buf": buf,
            "dec": dec, "entry": entry_eff, "away": away, "dist_atr": dist_atr,
            "target": float(hosoda_targets(rA["y"], rB["y"], rC["y"])["N"])}




ALICE_TARGETS = ("N",)
ALICE_HORIZON = 50
ALICE_HORIZON_MAX = 300
ALICE_LAG = {"minor": 0, "major": 0}
ALICE_MAJOR_RADIUS = 10
ALICE_SNAP_BARS = 2
ALICE_MAJOR_TOL_ATR = 0.35
ALICE_LIGHT_COLORS = {"green": "#3f7d5c", "yellow": "#a88a45", "red": "#9a5252"}
ALICE_GREEN_EDGE, ALICE_GREEN_Z, ALICE_GREEN_UPLIFT = 0.05, 2.0, 0.03
ALICE_RED_EDGE, ALICE_RED_Z = 0.10, 2.0
ALICE_MIN_RESOLVED = 0.10
ALICE_MIN_LEG_ATR = 2.0
ALICE_MIN_SAMPLES = 80
ALICE_MIN_FREQ = 30
ALICE_MIN_CLASS = 10
ALICE_MAX_SAMPLES = 500
ALICE_USE_GEOMETRY = True
ALICE_BASE_FEATURES = ["kumo_w", "dist_kijun", "tk_spread", "atr_rel", "htf"]
ALICE_WAVE_FEATURES = ["ab_slope", "c_wick"]
ALICE_GEOM_FEATURES = ["retr", "risk_z", "reward_z"]
ALICE_CLASSES = [("minor", "minor"), ("major", "major"), ("major", "minor"), ("minor", "major")]




def htf_trend_series(df_htf, ltf_index):
    h = add_indicators(df_htf)
    cl = h["Close"].to_numpy(dtype=float)
    tk, kj = h["tenkan"].to_numpy(dtype=float), h["kijun"].to_numpy(dtype=float)
    sa, sb = h["senkou_a"].to_numpy(dtype=float), h["senkou_b"].to_numpy(dtype=float)
    up = (cl > np.maximum(sa, sb)) & (tk >= kj)
    dn = (cl < np.minimum(sa, sb)) & (tk <= kj)
    tr = pd.Series(np.where(up, 1.0, np.where(dn, -1.0, 0.0)), index=h.index).shift(1)
    return tr.reindex(ltf_index, method="ffill").fillna(0.0).to_numpy(dtype=float)




def _alice_arrays(df, htf):
    cols = {"hi": "High", "lo": "Low", "op": "Open", "cl": "Close", "atr": "ATR",
            "tk": "tenkan", "kj": "kijun", "sa": "senkou_a", "sb": "senkou_b"}
    ar = {k: df[c].to_numpy(dtype=float) for k, c in cols.items()}
    ar["htf"] = np.asarray(htf, dtype=float)
    return ar




def _alice_base(ar, e, d):
    atr, cl = ar["atr"][e], ar["cl"][e]
    if not (np.isfinite(atr) and atr > 0 and np.isfinite(cl) and cl > 0):
        return None
    v = [
        (ar["sa"][e] - ar["sb"][e]) / atr * d,
        (cl - ar["kj"][e]) / atr * d,
        (ar["tk"][e] - ar["kj"][e]) / atr * d,
        atr / cl,
        ar["htf"][e] * d,
    ]
    return v if np.all(np.isfinite(v)) else None




def _alice_wave(ar, a, b, c, Ap, Bp, atr):
    bars = max(1, b - a)
    slope = (Bp - Ap) / bars / atr if atr > 0.0 else 0.0
    hi, lo = ar["hi"][c], ar["lo"][c]
    op, cl = ar["op"][c], ar["cl"][c]
    rng = hi - lo
    body = abs(cl - op)
    wick = (rng - body) / rng if rng > 0.0 else 0.0
    if not np.isfinite(slope):
        slope = 0.0
    if not np.isfinite(wick):
        wick = 0.0
    return [float(slope), float(min(max(wick, 0.0), 1.0))]




def _alice_horizon(c, a):
    return int(min(ALICE_HORIZON_MAX, max(ALICE_HORIZON, c - a)))




def _alice_geom(entry, atr, horizon, Ap, Bp, Cp, T):
    scale = atr * np.sqrt(horizon)
    return [(Bp - Cp) / (Bp - Ap), (entry - Cp) / scale, (T - entry) / scale]




def _alice_label(hi_m, lo_m, e, target, stop, horizon):
    th = hi_m[e + 1:e + horizon + 1] >= target
    sh = lo_m[e + 1:e + horizon + 1] <= stop
    ti = int(np.argmax(th)) if th.any() else horizon + 1
    si = int(np.argmax(sh)) if sh.any() else horizon + 1
    if ti < si:
        return 1
    return -1 if si <= horizon else 0




def _alice_pivots(df, d, cls, strict=False):
    pref = "Major" if cls == "major" else "Minor"
    low_col, high_col = (pref + "_Low", pref + "_High") if d > 0 else (pref + "_High", pref + "_Low")
    lows, highs = df[low_col].to_numpy(dtype=bool), df[high_col].to_numpy(dtype=bool)
    if strict and cls == "minor":
        lows = lows & ~df["Major_Low" if d > 0 else "Major_High"].to_numpy(dtype=bool)
        highs = highs & ~df["Major_High" if d > 0 else "Major_Low"].to_numpy(dtype=bool)
    return np.flatnonzero(lows), np.flatnonzero(highs)




def alice_build_samples(df, htf, targets, ab_cls, c_cls, strict=True, strict_ab=None):
    strict_ab = strict if strict_ab is None else strict_ab
    ar = _alice_arrays(df, htf)
    n, lag = len(df), ALICE_LAG[c_cls]
    rows = []
    for d in (1, -1):
        hi_m, lo_m, cl_m = (ar["hi"], ar["lo"], ar["cl"]) if d > 0 else (-ar["lo"], -ar["hi"], -ar["cl"])
        if ab_cls == "major":
            lows_ab, highs_ab = _alice_pivots(df, d, "major")
        else:
            lows_ab = _alice_pivots(df, d, "minor")[0]
            highs_ab = _alice_pivots(df, d, "minor", strict_ab)[1]
        lows_c, _ = _alice_pivots(df, d, c_cls, strict)
        for b in highs_ab:
            j = int(np.searchsorted(lows_ab, b)) - 1
            if j < 0:
                continue
            a = int(lows_ab[j])
            Ap, Bp = lo_m[a], hi_m[b]
            above = np.flatnonzero(hi_m[b + 1:] > Bp)
            end = n if len(above) == 0 else b + 1 + int(above[0])
            deepest = np.inf
            for c in lows_c[(lows_c >= b + 3) & (lows_c < end)]:
                c = int(c)
                Cp = lo_m[c]
                deepest = min(deepest, lo_m[b + 1:c].min())
                if Cp > deepest:
                    continue
                e = c + lag
                H = _alice_horizon(c, a)
                if e + H >= n:
                    continue
                atr = ar["atr"][e]
                leg = Bp - Ap
                if not (np.isfinite(atr) and atr > 0 and leg >= ALICE_MIN_LEG_ATR * atr and Ap < Cp < Bp):
                    continue
                base, entry = _alice_base(ar, e, d), cl_m[e]
                if base is None:
                    continue
                wave = _alice_wave(ar, a, b, c, Ap, Bp, atr)
                tg = hosoda_targets(Ap, Bp, Cp)
                row = {"c": c, "b": b, "e": e, "h": H, "d": d,
                       "ab_major": 1.0 if ab_cls == "major" else 0.0, "c_major": 1.0 if c_cls == "major" else 0.0}
                row.update(zip(ALICE_BASE_FEATURES, base))
                row.update(zip(ALICE_WAVE_FEATURES, wave))
                for name in targets:
                    T = tg[name]
                    geom = _alice_geom(entry, atr, H, Ap, Bp, Cp, T)
                    if name == targets[0]:
                        row["retr"], row["risk_z"] = geom[0], geom[1]
                    row["reward_z_" + name] = geom[2]
                    row["y_" + name] = _alice_label(hi_m, lo_m, e, T, Cp, H)
                rows.append(row)
    return pd.DataFrame(rows)




def _alice_fit(X, y):
    return RandomForestClassifier(
        n_estimators=100, max_depth=5, min_samples_leaf=8, random_state=42, n_jobs=1
    ).fit(X, y)




def alice_reliability(n, auc, uplift):
    if auc is None:
        return "low"
    ok_high = uplift is None or uplift >= 0.05
    ok_mod = uplift is None or uplift >= 0.03
    if n >= 400 and auc >= 0.60 and ok_high:
        return "high"
    if n >= 250 and auc >= 0.55 and ok_mod:
        return "mod"
    return "low"




def _alice_train_rows(samples, name, e):
    if not len(samples) or ("y_" + name) not in samples:
        return samples.iloc[0:0] if len(samples) else samples
    tr = samples[(samples["e"] + samples["h"] <= e) & samples["y_" + name].notna()]
    return tr.sort_values("e").tail(ALICE_MAX_SAMPLES)




def _alice_matrix(tr, name):
    X = tr[ALICE_BASE_FEATURES].to_numpy(dtype=float)
    X = np.column_stack([X, tr[ALICE_WAVE_FEATURES].to_numpy(dtype=float)])
    if ALICE_USE_GEOMETRY:
        X = np.column_stack([X, tr[["retr", "risk_z", "reward_z_" + name]].to_numpy(dtype=float)])
    return np.column_stack([X, tr[["ab_major", "c_major"]].to_numpy(dtype=float)])




def alice_point_class(df, i, high_side, price):
    n, R = len(df), ALICE_MAJOR_RADIUS
    if i + R >= n:
        return "pending"
    flags = df["Major_High" if high_side else "Major_Low"].to_numpy(dtype=bool)
    if flags[max(0, i - ALICE_SNAP_BARS):i + ALICE_SNAP_BARS + 1].any():
        return "major"
    if i < R:
        return "minor"
    window = df["High" if high_side else "Low"].to_numpy(dtype=float)[i - R:i + R + 1]
    atr = float(df["ATR"].iloc[i])
    if not (np.isfinite(atr) and atr > 0):
        return "minor"
    gap = (window.max() - price) if high_side else (price - window.min())
    return "major" if gap <= ALICE_MAJOR_TOL_ATR * atr else "minor"




def _alice_proba3(model, X):
    P = np.zeros((len(X), 3))
    raw = model.predict_proba(X)
    for j, cls in enumerate(model.classes_):
        P[:, int(cls) + 1] = raw[:, j]
    return P




def _alice_fair(P):
    res = P[:, 0] + P[:, 2]
    return np.where(res > 1e-9, P[:, 2] / np.maximum(res, 1e-9), 0.5)




def _alice_counts(y):
    return {1: int((y == 1).sum()), -1: int((y == -1).sum()), 0: int((y == 0).sum())}




def _alice_neff(tr):
    return max(1, int(tr[["d", "b"]].drop_duplicates().shape[0]))




def _alice_edge(p_fair, entry, Cp, T, n_eff, res_share):
    risk, reward = abs(entry - Cp), abs(T - entry)
    be = risk / (risk + reward) if (risk + reward) > 0 else 0.5
    n_res = max(1.0, n_eff * max(res_share, 0.05))
    p = min(max(p_fair, 0.01), 0.99)
    return {"be": be, "edge": p_fair - be, "rr": (reward / risk) if risk > 0 else None,
            "se": float(np.sqrt(p * (1 - p) / n_res)), "n_eff": int(n_eff), "res_share": float(res_share)}




def _alice_result(meta, P, m, counts, auc, uplift, pooled, freq_only, n_eff, entry, Cp, T):
    p_s, p_0, p_t = (float(v) for v in P)
    p_fair = p_t / (p_t + p_s) if (p_t + p_s) > 1e-9 else 0.5
    res_share = (counts[1] + counts[-1]) / m
    return {**meta, "status": "ok", "det": None, "p_target": p_t, "p_stop": p_s, "p_timeout": p_0, "p_fair": p_fair,
            "n": m, "freq": {"target": counts[1] / m, "stop": counts[-1] / m, "timeout": counts[0] / m},
            "auc": auc, "uplift": uplift, "reliability": alice_reliability(m, auc, uplift),
            "pooled": pooled, "freq_only": freq_only, **_alice_edge(p_fair, entry, Cp, T, n_eff, res_share)}




def _alice_det_result(kind, meta, entry, Cp, T):
    pt, ps = (1.0, 0.0) if kind == "target" else (0.0, 1.0)
    return {**meta, "status": "ok", "det": kind, "p_target": pt, "p_stop": ps, "p_timeout": 0.0, "p_fair": pt, "n": 0,
            "freq": None, "auc": None, "uplift": None, "reliability": "low", "pooled": False, "freq_only": False,
            **_alice_edge(pt, entry, Cp, T, 1, 1.0), "se": 0.0}




def alice_verdict(r):
    if r["det"] == "target":
        return "green"
    if r["det"] == "stop":
        return "red"
    if r["res_share"] < ALICE_MIN_RESOLVED:
        return "yellow"
    edge, se, upl = r["edge"], r["se"], r["uplift"]
    z = edge / se if se > 0 else 0.0
    if edge >= ALICE_GREEN_EDGE and z >= ALICE_GREEN_Z and upl is not None and upl >= ALICE_GREEN_UPLIFT:
        return "green"
    if edge <= -ALICE_RED_EDGE and z <= -ALICE_RED_Z:
        return "red"
    return "yellow"




def alice_predict(df, htf, a_t, a_y, b_t, b_y, c_t, c_y, targets=ALICE_TARGETS):
    if not SKLEARN_OK:
        return {"status": "sklearn"}
    n = len(df)
    try:
        a, b, c = (int(df.index.get_loc(t_)) for t_ in (a_t, b_t, c_t))
    except KeyError:
        return {"status": "nan"}
    d = 1 if b_y > a_y else -1
    if not (a < b < c):
        return {"status": "geom"}
    a_st = alice_point_class(df, a, d < 0, a_y)
    b_st = alice_point_class(df, b, d > 0, b_y)
    c_st = alice_point_class(df, c, d < 0, c_y)
    ab_cls = "major" if b_st == "major" else "minor"
    c_cls = "major" if c_st == "major" else "minor"
    lag = ALICE_LAG[c_cls]
    e = min(c + lag, n - 1)
    Ap, Bp, Cp = d * a_y, d * b_y, d * c_y
    if not (Ap < Cp < Bp):
        return {"status": "geom"}
    ar = _alice_arrays(df, htf)
    entry, atr = d * ar["cl"][e], ar["atr"][e]
    base = _alice_base(ar, e, d)
    if base is None:
        return {"status": "nan"}
    wave = _alice_wave(ar, a, b, c, Ap, Bp, atr)
    H = _alice_horizon(c, a)
    tg = hosoda_targets(Ap, Bp, Cp)
    strict_c, strict_ab = c_st != "pending", b_st != "pending"
    meta = {"h": H, "lag": lag, "cls": c_cls, "ab": ab_cls, "strict": strict_c,
            "a_st": a_st, "b_st": b_st, "c_st": c_st}
    own = pool = None
    out = {}
    for name in targets:
        T = tg[name]
        if entry <= Cp:
            out[name] = _alice_det_result("stop", meta, entry, Cp, T)
            continue
        if T <= entry:
            out[name] = _alice_det_result("target", meta, entry, Cp, T)
            continue
        if own is None:
            own = alice_build_samples(df, htf, targets, ab_cls, c_cls, strict_c, strict_ab)
        tr, pooled = _alice_train_rows(own, name, e), False
        if ALICE_MIN_FREQ <= len(tr) < ALICE_MIN_SAMPLES:
            cnt = _alice_counts(tr["y_" + name].to_numpy(dtype=int))
            if min(cnt[1], cnt[-1]) < ALICE_MIN_CLASS:
                P = np.array([cnt[-1] + 1, cnt[0] + 1, cnt[1] + 1], dtype=float) / (len(tr) + 3)
                out[name] = _alice_result(meta, P, len(tr), cnt, None, None, False, True, _alice_neff(tr), entry, Cp, T)
                continue
        if len(tr) < ALICE_MIN_SAMPLES:
            if pool is None:
                parts = [own] + [alice_build_samples(df, htf, targets, ab, cc, strict_c, strict_ab)
                                 for ab, cc in ALICE_CLASSES if (ab, cc) != (ab_cls, c_cls)]
                parts = [p_ for p_ in parts if len(p_)]
                pool = pd.concat(parts, ignore_index=True) if parts else own
            tr, pooled = _alice_train_rows(pool, name, e), True
        m = len(tr)
        if m < ALICE_MIN_SAMPLES:
            out[name] = {"status": "samples", "kw": {"n": m, "min": ALICE_MIN_SAMPLES}}
            continue
        y = tr["y_" + name].to_numpy(dtype=int)
        cnt = _alice_counts(y)
        n_eff = _alice_neff(tr)
        if min(cnt[1], cnt[-1]) < ALICE_MIN_CLASS:
            P = np.array([cnt[-1] + 1, cnt[0] + 1, cnt[1] + 1], dtype=float) / (m + 3)
            out[name] = _alice_result(meta, P, m, cnt, None, None, pooled, True, n_eff, entry, Cp, T)
            continue
        X = _alice_matrix(tr, name)
        x = np.asarray(base + wave, dtype=float)
        if ALICE_USE_GEOMETRY:
            x = np.append(x, _alice_geom(entry, atr, H, Ap, Bp, Cp, T))
        x = np.append(x, [1.0 if ab_cls == "major" else 0.0, 1.0 if c_cls == "major" else 0.0])
        e_arr, h_arr = tr["e"].to_numpy(), tr["h"].to_numpy()
        e_cut = e_arr[int(m * 0.75)]
        fit_i, val_i = np.flatnonzero(e_arr + h_arr < e_cut), np.flatnonzero(e_arr >= e_cut)
        auc = uplift = None
        if len(fit_i) >= 40 and len(val_i) >= 15:
            yf, yv = y[fit_i], y[val_i]
            res_v = yv != 0
            if res_v.sum() >= 10 and 0 < (yv[res_v] == 1).sum() < res_v.sum() and (yf == 1).any() and (yf == -1).any():
                Xv = X[val_i][res_v]
                auc = float(roc_auc_score(yv[res_v] == 1, _alice_fair(_alice_proba3(_alice_fit(X[fit_i], yf), Xv))))
                if ALICE_USE_GEOMETRY:
                    gcols = slice(len(ALICE_BASE_FEATURES), None)
                    auc_geom = float(roc_auc_score(
                        yv[res_v] == 1, _alice_fair(_alice_proba3(_alice_fit(X[fit_i][:, gcols], yf), Xv[:, gcols]))))
                    uplift = auc - auc_geom
        P = _alice_proba3(_alice_fit(X, y), x.reshape(1, -1))[0]
        out[name] = _alice_result(meta, P, m, cnt, auc, uplift, pooled, False, n_eff, entry, Cp, T)
    return {"status": "ok", "targets": out}




@st.cache_data(ttl=600, show_spinner=False)
def alice_run(df, htf, a_t, a_y, b_t, b_y, c_t, c_y, targets):
    return alice_predict(df, htf, a_t, a_y, b_t, b_y, c_t, c_y, targets)




def _tg_credentials():
    try:
        return str(st.secrets["TELEGRAM_TOKEN"]), str(st.secrets["TELEGRAM_CHAT_ID"])
    except Exception:
        return None, None




def _mt5_secret():
    try:
        return str(st.secrets.get("MT5_SECRET_TOKEN", MT5_DEFAULT_TOKEN))
    except Exception:
        return MT5_DEFAULT_TOKEN




def _render_chart_matplotlib(df_plot, pts, targets, title, tf, is_fx, mobile, footer_text=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x = np.arange(len(df_plot))
    o, h, l, c = (df_plot[k].to_numpy(dtype=float) for k in ("Open", "High", "Low", "Close"))
    fig_, ax = plt.subplots(figsize=(14, 7.5), dpi=130)
    ax.vlines(x, l, h, color="#2c3e50", linewidth=0.8, zorder=3)
    ax.bar(x, np.abs(c - o), bottom=np.minimum(o, c), width=0.6, color=np.where(c >= o, "white", "#2c3e50"),
           edgecolor="#2c3e50", linewidth=0.8, zorder=4)
    ax.plot(x, df_plot["tenkan"].to_numpy(dtype=float), color="#2980b9", linewidth=1.2, zorder=5)
    ax.plot(x, df_plot["kijun"].to_numpy(dtype=float), color="#e74c3c", linewidth=1.6, zorder=5)
    kf = get_kijun_future(df_plot, KIJUN_FORWARD_BARS)
    if kf:
        n_plt = len(df_plot)
        ax.plot(
            [n_plt - 1 + i for i in range(len(kf) + 1)],
            [float(df_plot["kijun"].iloc[-1])] + kf,
            color="#e74c3c", linewidth=1.4, linestyle=":", zorder=5,
        )
    ax.plot(x, df_plot["chikou"].to_numpy(dtype=float), color="#1e8449", linewidth=1.0, zorder=5)
    sa, sb = df_plot["raw_senkou_a"].to_numpy(dtype=float), df_plot["raw_senkou_b"].to_numpy(dtype=float)
    ax.fill_between(x + 26, sa, sb, where=sa >= sb, color="#2ecc71", alpha=0.25, linewidth=0, zorder=1)
    ax.fill_between(x + 26, sa, sb, where=sa < sb, color="#e74c3c", alpha=0.20, linewidth=0, zorder=1)
    if len(pts) >= 3:
        A_, B_, C_ = pts[:3]
        ax.plot([p_["x"] for p_ in [A_, B_, C_]], [p_["y"] for p_ in [A_, B_, C_]],
                color="#f39c12", marker="o", markersize=5, linewidth=1.6, zorder=6)
        for letter, p_ in zip("ABC", [A_, B_, C_]):
            bar_row = df_plot.iloc[int(p_["x"])]
            is_high = abs(p_["y"] - float(bar_row["High"])) <= abs(p_["y"] - float(bar_row["Low"]))
            if is_high:
                y_anchor, y_offset, va_mode = float(bar_row["High"]), 8, "bottom"
            else:
                y_anchor, y_offset, va_mode = float(bar_row["Low"]), -12, "top"
            ax.annotate(
                letter, (p_["x"], y_anchor),
                textcoords="offset points", xytext=(0, y_offset),
                ha="center", va=va_mode, fontsize=10, fontweight="bold",
                color="#a88a45",
                bbox=dict(boxstyle="round,pad=0.1", facecolor="white", edgecolor="none", alpha=0.7),
            )
        if len(pts) >= 4:
            O_ = pts[3]
            if O_["x"] != A_["x"] or O_["y"] != A_["y"]:
                ax.plot([O_["x"]], [O_["y"]], marker="D", markersize=7,
                        color="#7f8c8d", linestyle="none", zorder=6, clip_on=True)
            bar_row = df_plot.iloc[int(O_["x"])]
            is_high = abs(O_["y"] - float(bar_row["High"])) <= abs(O_["y"] - float(bar_row["Low"]))
            y_anchor = float(bar_row["High"]) if is_high else float(bar_row["Low"])
            y_offset = 8 if is_high else -12
            va_mode = "bottom" if is_high else "top"
            ax.annotate(
                "O", (O_["x"], y_anchor),
                textcoords="offset points", xytext=(0, y_offset),
                ha="center", va=va_mode, fontsize=10, fontweight="bold",
                color="#7f8c8d",
                bbox=dict(boxstyle="round,pad=0.1", facecolor="white", edgecolor="none", alpha=0.7),
            )
    colors = {"V": "orange", "N": "green", "E": "red", "NT": "purple"}
    for name, val in (targets or {}).items():
        ax.axhline(val, color=colors.get(name, "gray"), linestyle="--", linewidth=1.0, zorder=2)
        ax.text(1.0, val, f" {name} {fmt_price(val)}", transform=ax.get_yaxis_transform(),
                va="center", fontsize=9, color=colors.get(name, "gray"))
    x_right = float(len(df_plot) - 1)
    # v3.60: всегда резерв под форвард-Кумо (26 баров) + тень Кидзюнь
    x_right = max(x_right, len(df_plot) - 1 + 26 + KIJUN_FORWARD_BARS)
    if len(pts) >= 3:
        A_, B_, C_ = pts[:3]
        cx = float(C_["x"])
        x_right = max(x_right, cx + TIME_AXIS_FORWARD_BARS)
        time_ab, time_ac = abs(B_["x"] - A_["x"]), abs(C_["x"] - A_["x"])
        clock = _forecast_clock(df_plot, tf, is_fx)


        def vlabel(x_pos, text_, color, y_frac, size=7):
            ax.text(x_pos, y_frac, text_, transform=ax.get_xaxis_transform(), rotation=90,
                    ha="center", va="center", fontsize=size, color=color, zorder=7, clip_on=True,
                    bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.75))


        for x_pos, base, col, y_frac in ((cx + time_ab, f"AB {int(time_ab)}", "blue", 0.30),
                                         (cx + time_ac, f"AC {int(time_ac)}", "teal", 0.30)):
            if x_pos > x_right:
                continue
            ts_, fc_ = bar_time_at(df_plot, x_pos, tf, is_fx, clock)
            ax.axvline(x_pos, color=col, linestyle=":", linewidth=1.1, zorder=2)
            vlabel(x_pos, time_target_label(base, ts_, fc_, tf, mobile), col, y_frac, 8)
        origin_x = pts[3]["x"] if len(pts) >= 4 else pts[0]["x"]
        for k in KIHON_SUU:
            xk = origin_x + k - 1
            if xk > x_right:
                continue
            ts_, fc_ = bar_time_at(df_plot, xk, tf, is_fx, clock)
            ax.axvline(xk, color="gray", linestyle="--", linewidth=0.8, alpha=0.35, zorder=2)
            vlabel(xk, time_target_label(str(k), ts_, fc_, tf, mobile), "#7f8c8d", 0.78, 7)
    cand_ = candidate_c_extreme(df_plot)
    if cand_:
        ax.plot([cand_["x"]], [cand_["y"]], marker="o", markersize=4,
                color="#a88a45", linestyle="none", zorder=6, clip_on=True)
    ax.set_xlim(-1.5, x_right + max(2.0, 0.01 * (x_right + 1.0)))
    step = max(1, len(df_plot) // 10)
    ax.set_xticks(x[::step])
    ax.set_xticklabels(df_plot.index.strftime("%Y-%m-%d %H:%M")[::step], rotation=45, ha="right", fontsize=8)
    ax.yaxis.tick_right()
    feed_src = feed_source()
    title_with_source = f"{title} · [{feed_src}]" if feed_src and feed_src != FEED_NONE else title
    ax.set_title(title_with_source, loc="left", fontsize=11, color="#2c3e50")
    ax.grid(True, color="#f0f0f0")
    for side in ("top", "left"):
        ax.spines[side].set_visible(False)
    if footer_text:
        ax.set_xlabel(
            footer_text, fontsize=9, color="#2c3e50", labelpad=14,
            loc="left", linespacing=1.45,
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f8f9fa", edgecolor="#dfe4ea"),
        )
    buf = io.BytesIO()
    fig_.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
    plt.close(fig_)
    buf.seek(0)
    return buf




# ===== SPEC v3.45 (HOSODA CANON, 24H PERSISTENCE & ZERO-CLUTTER) =====
def get_kijun_future(df, bars_ahead=KIJUN_FORWARD_BARS):
    """Опережающая тень Кидзюнь-сен на 1..bars_ahead баров вперёд."""
    if df is None or len(df) < 2:
        return []
    hi = df["High"].to_numpy(dtype=float)
    lo = df["Low"].to_numpy(dtype=float)
    n = len(df)
    fwd = []
    for step in range(1, bars_ahead + 1):
        idx = max(0, n - 26 + step)
        if idx >= n:
            idx = n - 1
        fwd.append((np.max(hi[idx:]) + np.min(lo[idx:])) / 2.0)
    return fwd




def _tg_caption_clip(caption, limit=1024):
    if len(caption) <= limit:
        return caption
    out, total = [], 0
    for line in caption.split("\n"):
        add = len(line) + 1
        if total + add > limit:
            break
        out.append(line)
        total += add
    return "\n".join(out)




def dispatch_radar_signal(item):
    token = str(st.secrets.get("TELEGRAM_TOKEN", ""))
    channel = str(st.secrets.get("TELEGRAM_CHANNEL_ID", ""))
    if not token or not channel:
        return False, "no_channel_secret"

    asset = asset_label(item["asset"])
    tf = item["tf"]
    kijun = item["kijun"]
    sig_raw = item["sig"]
    direction = "▲ ПОКУПКА" if "buy" in sig_raw else "▼ ПРОДАЖА"
    trend_label = t("trend_" + item["trend"])

    # v3.60: лаконичная институциональная карточка — чистый холст Кидзюнь, без АВС
    caption = (
        f"🏛 <b>ICHIMOKU SANJIN RADAR</b>\n"
        f"<b>{asset} · {tf}</b>\n"
        f"────────────────────────\n"
        f"<b>Сигнал:</b> {direction}\n"
        f"<b>Кидзюнь:</b> <code>{kijun}</code>\n"
        f"<b>Старший тренд:</b> {trend_label}\n"
        f"────────────────────────\n"
        f"<i>Hosoda Zen Dispatch</i>"
    )

    # PWA deep-link
    base_url = str(st.secrets.get("TERMINAL_BASE_URL", ""))
    if base_url:
        from urllib.parse import quote_plus
        encoded_asset = quote_plus(item["asset"])
        encoded_tf = quote_plus(tf)
        deep_link = f"{base_url}?sym={encoded_asset}&tf={encoded_tf}&src=radar"
        caption += f"\n\n📱 <a href='{deep_link}'>Open in Terminal</a>"

    caption = _tg_caption_clip(caption)

    # v3.60: чистый холст Кидзюнь — без ломаных АВС-линий
    df_plot = item.get("chart_df_plot")

    png_buf = None
    if df_plot is not None and not df_plot.empty:
        route = ASSET_ROUTER.get(item["asset"], {})
        is_fx = is_fx_asset(route) if route else False
        try:
            png_buf = _render_chart_matplotlib(
                df_plot, [], {}, f"{asset} | {tf}", tf, is_fx, mobile=False
            )
        except Exception:
            png_buf = None

    base_tg = f"https://api.telegram.org/bot{token}"
    try:
        if png_buf is not None:
            png_buf.seek(0)
            r = requests.post(
                f"{base_tg}/sendPhoto",
                data={"chat_id": channel, "caption": caption, "parse_mode": "HTML",
                      "disable_web_page_preview": "true"},
                files={"photo": ("radar_chart.png", png_buf, "image/png")},
                timeout=30,
            )
        else:
            r = requests.post(
                f"{base_tg}/sendMessage",
                data={"chat_id": channel, "text": caption, "parse_mode": "HTML",
                      "disable_web_page_preview": "true"},
                timeout=15,
            )
        res = r.json()
        if bool(res.get("ok")):
            return True, None
        return False, safe_err(str(res.get("description", "unknown error")))
    except Exception as e:
        return False, safe_err(e)
# ===== /SPEC v3.60 =====




def send_mt5_order(payload, confirm_label):
    token, chat_id = _tg_credentials()
    if not token or not chat_id:
        return False, t("mt5_no_secrets")
    text = "/order " + json.dumps(payload, separators=(",", ":"))
    keyboard = {"inline_keyboard": [[{"text": confirm_label, "callback_data": MT5_EXEC_MARK}]]}
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                          data={"chat_id": chat_id, "text": text,
                                "reply_markup": json.dumps(keyboard, separators=(",", ":")),
                                "disable_web_page_preview": "true"},
                          timeout=20)
        res = r.json()
        if not res.get("ok"):
            return False, safe_err(str(res.get("description", "unknown error")))
        return True, None
    except Exception as e:
        return False, safe_err(e)




def render_chart_png(fig, df_plot, pts, targets, title, tf, is_fx, mobile):
    try:
        return io.BytesIO(fig.to_image(format="png", width=1400, height=800, scale=2)), "plotly"
    except Exception:
        pass
    try:
        return _render_chart_matplotlib(df_plot, pts, targets, title, tf, is_fx, mobile), "matplotlib"
    except Exception:
        return None, None




def send_telegram(token, chat_id, text, png):
    base = f"https://api.telegram.org/bot{token}"
    try:
        if png is not None:
            png.seek(0)
            r = requests.post(base + "/sendPhoto", data={"chat_id": chat_id, "caption": text[:1000]},
                              files={"photo": ("chart.png", png, "image/png")}, timeout=30)
        else:
            r = requests.post(base + "/sendMessage", data={"chat_id": chat_id, "text": text}, timeout=30)
        res = r.json()
        if not res.get("ok"):
            return False, safe_err(str(res.get("description", "unknown error")))
        return True, None
    except Exception as e:
        return False, safe_err(e)




def refresh_button(key):
    if st.button(t("refresh"), key=key, help=t("refresh_help")):
        _resolve_feed.clear()
        fetch_yahoo.clear()
        _bybit_kline_probe.clear()
        _bybit_wallet_probe.clear()
        fetch_account_telemetry.clear()
        st.rerun()




PERSIST_KEYS = ["w_mode", "w_server", "w_raw", "w_clear", "w_symbol", "w_tf", "w_radar_tf", "w_radar_active",
                "risk_pct", "account_deposit", "entry_mode", "custom_entry",
                "data_feed_source", "bybit_diag_err", "bybit_active_gw",
                "radar_sent_dispatches", "radar_chart_ctx", "radar_out2",
                "abc_points", "chart_ver", "ctx", "persisted_symbol", "persisted_tf",
                "show_treasury", "treasury_active_inv", "treasury_plan",
                "auth_user", "auth_token", "auth_profile", "auth_diag", "auth_restored",
                "auth_logout_pending", "auth_logout_cleaned"]




def _on_lang_change():
    st.session_state["_keep"] = {k: st.session_state[k] for k in PERSIST_KEYS if k in st.session_state}




_keep = st.session_state.pop("_keep", None)
if _keep:
    for _k, _v in _keep.items():
        st.session_state[_k] = _v


if "lang" not in st.session_state:
    st.session_state["lang"] = detect_default_lang()
st.session_state.setdefault("w_tf", "H1")
st.session_state.setdefault("w_radar_tf", "D1")
st.session_state.setdefault("w_radar_active", True)
st.session_state.setdefault("risk_pct", RISK_PCT_DEFAULT)
st.session_state.setdefault("account_deposit", 10000.0)
st.session_state.setdefault("entry_mode", "hosoda")
st.session_state.setdefault("data_feed_source", FEED_NONE)
st.session_state.setdefault("bybit_diag_err", BYBIT_DIAG_NONE)
st.session_state.setdefault("bybit_active_gw", BYBIT_DIAG_NONE)


telemetry_live_flag = False
telemetry_live_equity = None
bybit_mode = False
wallet_live_flag = False
wallet_equity = None


MOBILE = detect_mobile_ua()
inject_css(MOBILE)
LANG = LANGS[st.session_state.get("lang", DEFAULT_LANG)]


# ===== SPEC v3.04: ВОССТАНОВЛЕНИЕ СЕССИИ + ВРАТА ДОСТУПА =====
auth_try_restore()


_gate_slot = st.container()
if st.session_state.get("auth_user") is None:
    with _gate_slot:
        render_auth_gate()
    if st.session_state.get("auth_user") is None:
        st.stop()
    _gate_slot.empty()
PAYWALL_LOCKED = subscription_locked()
# ===== /SPEC v3.04 =====


# ===== SPEC v3.45: разметка возвращается из адресной строки =====
restore_points_from_url()
# ===== /SPEC v3.45 =====

# v3.60: PWA deep-link — только по маркеру src=radar, чтобы не ломать переключатель режимов
if st.query_params.get("src") == "radar":
    st.session_state["w_mode"] = "terminal"
    _qp_sym = st.query_params.get("sym")
    _qp_tf = st.query_params.get("tf")
    if _qp_sym in ASSET_ROUTER:
        st.session_state["w_symbol"] = _qp_sym
        st.session_state["persisted_symbol"] = _qp_sym
    if _qp_tf in TF_MAP:
        st.session_state["w_tf"] = _qp_tf
        st.session_state["persisted_tf"] = _qp_tf
    # Убираем маркер, чтобы не мешать штатному переключению
    try:
        del st.query_params["src"]
    except Exception:
        pass

_teleport = st.session_state.pop("_teleport", None)
if _teleport:
    if _teleport.get("asset") in ASSET_ROUTER:
        st.session_state["w_symbol"] = _teleport["asset"]
        st.session_state["persisted_symbol"] = _teleport["asset"]
    if _teleport.get("tf") in TF_MAP:
        st.session_state["w_tf"] = _teleport["tf"]
        st.session_state["persisted_tf"] = _teleport["tf"]
    st.session_state["w_mode"] = "terminal"
    reset_points()


with st.sidebar:
    render_user_hud()
    st.markdown("---")
    lang_label = st.radio("Language / Язык", list(LANGS.keys()), horizontal=True, key="lang", on_change=_on_lang_change)
    LANG = LANGS[lang_label]
    st.markdown("---")
    st.markdown(f"### {t('nav')}")
    app_mode = st.radio(
        t("module"), ["radar", "terminal"],
        format_func=lambda k: t("mode_" + k), key="w_mode",
        on_change=lambda: st.session_state.update({"show_treasury": False}),
    )
    st.markdown("---")
    st.markdown(f"### {t('data_settings')}")
    offset_choice = st.selectbox(t("server_time"), SERVER_CHOICES, key="w_server")
    count_weekend = st.checkbox(t("raw"), help=t("raw_help"), key="w_raw")
    drop_clearing = st.checkbox(t("clearing"), disabled=count_weekend, help=t("clearing_help"), key="w_clear")
    if app_mode == "terminal" and _is_owner((st.session_state.get("auth_user") or {}).get("email")):
        st.markdown("---")
        _sym_key = st.session_state.get("w_symbol", list(ASSET_ROUTER.keys())[0])
        _route_ctx = ASSET_ROUTER.get(_sym_key, {})
        bybit_mode = is_bybit_asset(_route_ctx)
        if bybit_mode:
            wallet_live_flag, wallet_equity = render_bybit_hud()
        else:
            telemetry_live_flag, telemetry_live_equity = render_telemetry_hud()


def _refresh_treasury_profile():
    _u = st.session_state.get("auth_user") or {}
    _uid = _u.get("id")
    if not _uid:
        return
    _prof = treasury.fetch_profile_service(_uid) or auth_fetch_profile(_uid, st.session_state.get("auth_token"))
    if _prof:
        st.session_state["auth_profile"] = _prof


if st.session_state.get("show_treasury"):
    _u_now = st.session_state.get("auth_user") or {}
    treasury.render_treasury_page(
        user=_u_now,
        profile=st.session_state.get("auth_profile"),
        is_owner=_is_owner(_u_now.get("email")),
        lang=LANG,
        wide_kw=WIDE,
        mobile=MOBILE,
        on_refresh_profile=_refresh_treasury_profile,
    )
    st.stop()

if PAYWALL_LOCKED:
    treasury.render_paywall_banner(LANG, WIDE, btn_key="tr_banner_top")


if app_mode == "radar":
    st.markdown(f"<h2 class='app-title'>{t('scanner_title')}</h2>", unsafe_allow_html=True)
    if st.session_state.get("w_radar_tf") not in radar_tfs:
        st.session_state["w_radar_tf"] = "D1"
    radar_tf = st.selectbox(t("select_tf"), radar_tfs, key="w_radar_tf")


    def fetch_radar(route, tf):
        if is_bybit_asset(route):
            base_tf = BYBIT_BASE_TF.get(tf, tf)
            df, err = fetch_bybit_kline(route["sym"], BYBIT_TF_MAP[base_tf], route.get("cat", "linear"))
            if df.empty and route.get("yf"):
                df, err = fetch_yahoo(route["yf"], tf)
        else:
            df, err = fetch_yahoo(route["yf"], tf)
        if err or df.empty:
            return df, err or E("nodata")
        df = prepare_ohlc(df, tf, is_fx_asset(route), count_weekend, drop_clearing, offset_choice)
        if df.empty:
            return df, E("no_processed")
        return df, None


    def scan_one(asset_name, route, tf):
        try:
            if is_crypto_asset(route) and tf == "MN3":
                return None, E("crypto_hist", tf=tf)
            htf_radar = htf_for(asset_name, tf)
            df_ltf, err_l = fetch_radar(route, tf)
            df_htf, err_h = fetch_radar(route, htf_radar)
            if err_l or err_h:
                return None, err_l or err_h
            crypto = is_crypto_asset(route)
            min_ltf = MIN_LTF_BARS_CRYPTO if crypto else MIN_LTF_BARS
            min_htf = MIN_HTF_BARS_CRYPTO if crypto else MIN_HTF_BARS
            if len(df_ltf) < min_ltf or len(df_htf) < min_htf:
                return None, E("few_bars", ltf=len(df_ltf), min_ltf=min_ltf, htf=len(df_htf), min_htf=min_htf)
            df_ltf = add_indicators(df_ltf)
            df_htf = add_indicators(df_htf)
            h_c = df_htf.iloc[-2]
            l_c = df_ltf.iloc[-2]
            cur = df_ltf.iloc[-1]
            p_b = df_ltf.iloc[-28]
            h_v = h_c[["Close", "tenkan", "kijun", "senkou_a", "senkou_b"]].astype(float)
            l_v = l_c[["Close", "tenkan", "kijun", "senkou_a", "senkou_b", "ATR"]].astype(float)
            p_v = p_b[["High", "Low", "senkou_a", "senkou_b"]].astype(float)
            c_v = cur[["Close", "High", "Low"]].astype(float)
            if h_v.isna().any() or l_v.isna().any() or p_v.isna().any() or c_v.isna().any():
                return None, E("nan")
            h_kumo_top = max(h_v["senkou_a"], h_v["senkou_b"])
            h_kumo_bot = min(h_v["senkou_a"], h_v["senkou_b"])
            htf_bullish = h_v["Close"] > h_kumo_top and h_v["tenkan"] >= h_v["kijun"]
            htf_bearish = h_v["Close"] < h_kumo_bot and h_v["tenkan"] <= h_v["kijun"]
            trend_code = "up" if htf_bullish else ("down" if htf_bearish else "flat")
            pr, kijun = l_v["Close"], l_v["kijun"]
            zone = l_v["ATR"] * KIJUN_ZONE_ATR
            l_kumo_top = max(l_v["senkou_a"], l_v["senkou_b"])
            l_kumo_bot = min(l_v["senkou_a"], l_v["senkou_b"])
            p_kumo_top = max(p_v["senkou_a"], p_v["senkou_b"])
            p_kumo_bot = min(p_v["senkou_a"], p_v["senkou_b"])
            chikou_buy = pr > p_v["High"] and pr > p_kumo_top
            chikou_sell = pr < p_v["Low"] and pr < p_kumo_bot
            bullish = l_v["tenkan"] > kijun and pr > l_kumo_top and chikou_buy
            bearish = l_v["tenkan"] < kijun and pr < l_kumo_bot and chikou_sell
            pr_live, high_live, low_live = float(c_v["Close"]), float(c_v["High"]), float(c_v["Low"])
            in_zone = abs(pr_live - kijun) <= zone
            near_buy = in_zone or (low_live <= kijun + zone and pr_live >= kijun - zone)
            near_sell = in_zone or (high_live >= kijun - zone and pr_live <= kijun + zone)
            sig = "wait"
            if bullish and near_buy:
                sig = "strong_buy" if htf_bullish else "local_buy"
            elif bearish and near_sell:
                sig = "strong_sell" if htf_bearish else "local_sell"
            diag = None
            if sig == "wait":
                dist = abs(pr_live - kijun)
                if abs(float(l_v["tenkan"]) - float(kijun)) < 1e-9 * max(1.0, abs(float(kijun))):
                    diag = ("flat", {})
                else:
                    buy_side = l_v["tenkan"] > kijun
                    hit = near_buy if buy_side else near_sell
                    if not hit:
                        diag = ("distance", {"dist": dist, "zone": zone, "gap": max(0.0, dist - zone)})
                    else:
                        ok_kumo = pr > l_kumo_top if buy_side else pr < l_kumo_bot
                        ok_chikou = chikou_buy if buy_side else chikou_sell
                        fails = [f for f, ok in (("kumo", ok_kumo), ("chikou", ok_chikou)) if not ok]
                        if fails:
                            diag = ("zone", {"fails": fails})
            price_str = fmt_price(pr_live)
            rec = {
                "asset": asset_name, "tf": tf, "sig": sig, "trend": trend_code,
                "price": price_str, "kijun": fmt_price(kijun), "diag": diag,
            }
            if sig in ("strong_buy", "strong_sell", "local_buy", "local_sell"):
                # v3.45: снимок кладётся в сигнал ВСЕГДА — картинки не теряются
                df_tail = df_ltf.tail(250).copy()
                rec["chart_df_plot"] = df_tail
                kijun_fwd = get_kijun_future(df_ltf, KIJUN_FORWARD_BARS)
                rec["kijun_fwd"] = kijun_fwd
                rec["chart_pts"] = []
                rec["chart_tg"] = {}
                dispatch_key = f"{asset_name}_{tf}_{price_str}_{sig}"
                st.session_state["radar_chart_ctx"][dispatch_key] = {
                    "df_plot": df_tail,
                    "pts": [],
                    "targets": {},
                }
            return rec, None
        except Exception as e:
            return None, E("exception", detail=safe_err(e))


    def run_scan(tf_list):
        total = len(ASSET_ROUTER) * len(tf_list)
        my_bar = st.progress(0, text=t("scanning"))
        results, skipped, done = [], [], 0
        for tf in tf_list:
            for asset_name, route in ASSET_ROUTER.items():
                done += 1
                label = (t("processing", asset=asset_label(asset_name)) if len(tf_list) == 1
                         else t("processing_tf", asset=asset_label(asset_name), tf=tf))
                my_bar.progress(done / total, text=label)
                rec, err = scan_one(asset_name, route, tf)
                if rec:
                    results.append(rec)
                else:
                    skipped.append((asset_name, tf, err))
        my_bar.empty()
        return results, skipped


    if st.button(t("run_scan"), **WIDE):
        st.session_state["radar_chart_ctx"] = {}
        res, sk = run_scan([radar_tf])
        st.session_state["radar_out2"] = {
            "ctx": (radar_tf, offset_choice, count_weekend, drop_clearing),
            "all": False, "results": res, "skipped": sk,
        }
        radar_cache_write(st.session_state["radar_out2"])
    if st.button(t("run_scan_all"), **WIDE):
        st.session_state["radar_chart_ctx"] = {}
        res, sk = run_scan(radar_tfs)
        st.session_state["radar_out2"] = {
            "ctx": ("ALL", offset_choice, count_weekend, drop_clearing),
            "all": True, "results": res, "skipped": sk,
        }
        radar_cache_write(st.session_state["radar_out2"])


    only_active = st.checkbox(t("filter_active"), key="w_radar_active")
    out = st.session_state.get("radar_out2")
    if not out:
        _cached_out = radar_cache_read()
        if _cached_out:
            st.session_state["radar_out2"] = _cached_out
            out = _cached_out
            st.caption(t("radar_restored"))
    if out:
        scan_tag = "ALL" if out["all"] else radar_tf
        if out["ctx"] != (scan_tag, offset_choice, count_weekend, drop_clearing):
            st.caption(t("stale_scan"))
        asset_order = {name: i for i, name in enumerate(ASSET_ROUTER)}
        rows = out["results"]
        if only_active:
            rows = [r for r in rows if r["sig"] != "wait"]
        rows = sorted(rows, key=lambda r: (r["sig"] == "wait", asset_order[r["asset"]], radar_tfs.index(r["tf"])))
        if rows:
            show_reason = any(r["sig"] == "wait" for r in rows)
            records = []
            for r in rows:
                rec = {t("col_asset"): asset_label(r["asset"])}
                if out["all"]:
                    rec[t("col_tf")] = r["tf"]
                rec[t("col_signal")] = t("sig_" + r["sig"])
                rec[t("col_htf")] = t("trend_" + r["trend"])
                rec[t("col_price")] = r["price"]
                rec[t("col_kijun")] = r["kijun"]
                if show_reason:
                    rec[t("col_reason")] = fmt_diag(r.get("diag"))
                records.append(rec)
            radar_event = st.dataframe(
                pd.DataFrame(records), hide_index=True,
                on_select="rerun", selection_mode="single-row", key="radar_table", **WIDE,
            )
            try:
                sel_rows = list(radar_event.selection.rows)
            except Exception:
                sel_rows = []
            if sel_rows:
                sel_idx = int(sel_rows[0])
                if 0 <= sel_idx < len(rows):
                    picked = rows[sel_idx]
                    tp_asset, tp_tf = picked["asset"], picked["tf"]
                    if st.button(t("teleport", asset=asset_label(tp_asset), tf=tp_tf),
                                 key="teleport_btn", **WIDE):
                        st.session_state["_teleport"] = {"asset": tp_asset, "tf": tp_tf}
                        st.rerun()
            active_signals = [r for r in rows if r["sig"] != "wait"]
            if active_signals and _is_owner((st.session_state.get("auth_user") or {}).get("email")):
                st.markdown("---")
                if st.button(t("radar_broadcast_btn", n=len(active_signals)), key="radar_broadcast_btn", **WIDE):
                    sent_set = st.session_state.setdefault("radar_sent_dispatches", set())
                    success_count = 0
                    err_msg = None
                    with st.spinner(t("radar_broadcasting")):
                        for sig_item in active_signals:
                            dispatch_key = f"{sig_item['asset']}_{sig_item['tf']}_{sig_item['price']}_{sig_item['sig']}"
                            if dispatch_key in sent_set:
                                continue
                            ok, detail = dispatch_radar_signal(sig_item)
                            if ok:
                                sent_set.add(dispatch_key)
                                success_count += 1
                                time.sleep(0.3)
                            else:
                                err_msg = detail
                    if success_count > 0:
                        st.success(t("radar_broadcast_ok", n=success_count))
                    elif err_msg == "no_channel_secret":
                        st.warning(t("radar_no_channel_secret"))
                    elif err_msg:
                        st.error(t("radar_broadcast_err", detail=err_msg))
                    else:
                        st.info(t("radar_broadcast_already"))
        elif out["results"]:
            st.info(t("no_setups"))
        else:
            st.warning(t("no_data"))
        if out["skipped"]:
            with st.expander(t("skipped", n=len(out["skipped"]))):
                if out["all"]:
                    sk_df = pd.DataFrame([(asset_label(a_), tf_, fmt_err(e_)) for a_, tf_, e_ in out["skipped"]],
                                         columns=[t("col_asset"), t("col_tf"), t("col_reason")])
                else:
                    sk_df = pd.DataFrame([(asset_label(a_), fmt_err(e_)) for a_, _tf, e_ in out["skipped"]],
                                         columns=[t("col_asset"), t("col_reason")])
                st.dataframe(sk_df, hide_index=True, **WIDE)


elif app_mode == "terminal":
    # ===== SPEC v3.80: ВЕРХНЯЯ ПАНЕЛЬ ИНСТРУМЕНТОВ И 24 ТФ НА ГЛАВНОМ ЭКРАНЕ =====
    def _on_symbol_change():
        reset_points()
        st.session_state.pop("ready_png_report", None)

    def _set_tf(new_tf):
        if st.session_state.get("w_tf") != new_tf:
            st.session_state["w_tf"] = new_tf
            st.session_state["persisted_tf"] = new_tf
            reset_points()
            st.session_state.pop("ready_png_report", None)
            try:
                st.query_params["tf"] = new_tf
            except Exception:
                pass
            st.rerun()

    _sym_keys = list(ASSET_ROUTER.keys())
    _tf_keys = list(TF_MAP.keys())
    if st.session_state.get("w_symbol") not in _sym_keys:
        _qp_sym = st.query_params.get("sym")
        _ps = st.session_state.get("persisted_symbol")
        if _qp_sym in _sym_keys:
            st.session_state["w_symbol"] = _qp_sym
        elif _ps in _sym_keys:
            st.session_state["w_symbol"] = _ps
    if st.session_state.get("w_tf") not in _tf_keys:
        _qp_tf = st.query_params.get("tf")
        _ptf = st.session_state.get("persisted_tf")
        if _qp_tf in _tf_keys:
            st.session_state["w_tf"] = _qp_tf
        elif _ptf in _tf_keys:
            st.session_state["w_tf"] = _ptf
    st.session_state.setdefault("w_symbol", _sym_keys[0])
    st.session_state.setdefault("w_tf", "H1")
    tf_name = st.session_state["w_tf"]

    _bar_c1, _bar_c2 = st.columns([2.2, 1] if not MOBILE else [1.6, 1])
    with _bar_c1:
        asset_name = st.selectbox(
            t("symbol"), _sym_keys, key="w_symbol",
            format_func=asset_label, label_visibility="collapsed",
            on_change=_on_symbol_change,
        )
    with _bar_c2:
        _pop_lbl = t("tf_all_btn", tf=tf_name)
        if hasattr(st, "popover"):
            with st.popover(_pop_lbl, key=f"tf_pop_{tf_name}", **WIDE):
                for _gk, _exp in (("min", tf_name in TF_GROUPS["min"]),
                                  ("hr", tf_name in TF_GROUPS["hr"]),
                                  ("mn", tf_name in TF_GROUPS["mn"])):
                    with st.expander(t(f"tf_grp_{_gk}"), expanded=_exp):
                        _gcols = st.columns(3 if MOBILE else 4)
                        for _idx, _tfo in enumerate(TF_GROUPS[_gk]):
                            with _gcols[_idx % len(_gcols)]:
                                if st.button(
                                    _tfo, key=f"tf_pick_{_tfo}",
                                    type="primary" if _tfo == tf_name else "secondary",
                                    **WIDE,
                                ):
                                    _set_tf(_tfo)
                st.caption(t("tf_grp_dw"))
                _dw_cols = st.columns(2)
                for _idx, _tfo in enumerate(TF_GROUPS["dw"]):
                    with _dw_cols[_idx]:
                        if st.button(
                            _tfo, key=f"tf_pick_{_tfo}",
                            type="primary" if _tfo == tf_name else "secondary",
                            **WIDE,
                        ):
                            _set_tf(_tfo)
        else:
            _fb_tf = st.selectbox(t("timeframe"), _tf_keys, key="w_tf", label_visibility="collapsed")
            if _fb_tf != tf_name:
                _set_tf(_fb_tf)

    if hasattr(st, "segmented_control"):
        _qtf_nonce = st.session_state.get("_qtf_nonce", 0)
        _q_picked = st.segmented_control(
            t("quick_tf_lbl"), QUICK_TFS,
            default=(tf_name if tf_name in QUICK_TFS else None),
            key=f"quick_tf_{tf_name}_{_qtf_nonce}",
            label_visibility="collapsed",
            **({"width": "stretch"} if _ST_VER >= (1, 50) else {}),
        )
        if _q_picked and _q_picked != tf_name:
            _set_tf(_q_picked)
        elif _q_picked is None and tf_name in QUICK_TFS:
            st.session_state["_qtf_nonce"] = _qtf_nonce + 1
            st.rerun()
    else:
        _qcols = st.columns(len(QUICK_TFS))
        for _idx, _tfo in enumerate(QUICK_TFS):
            with _qcols[_idx]:
                if st.button(_tfo, key=f"qtf_btn_{_tfo}", type="primary" if _tfo == tf_name else "secondary", **WIDE):
                    _set_tf(_tfo)

    st.session_state["persisted_symbol"] = asset_name
    st.session_state["persisted_tf"] = tf_name
    try:
        if st.query_params.get("sym") != asset_name:
            st.query_params["sym"] = asset_name
        if st.query_params.get("tf") != tf_name:
            st.query_params["tf"] = tf_name
    except Exception:
        pass
    ctx = (asset_name, tf_name, offset_choice, count_weekend, drop_clearing)
    last_ctx = st.session_state.get("ctx")
    if last_ctx is not None and (last_ctx[0] != asset_name or last_ctx[1] != tf_name):
        reset_points()
        st.session_state.pop("ready_png_report", None)
    st.session_state.ctx = ctx

    with st.sidebar:
        st.markdown("---")
        st.markdown(f"### {t('wave_points')}")

        labels = [t("pt_a"), t("pt_b"), t("pt_c")]
        for i in range(3):
            if i < len(st.session_state.abc_points):
                p = st.session_state.abc_points[i]
                st.success(f"{labels[i]}: {fmt_price(p['y'])}  ({p['t']:%Y-%m-%d %H:%M})")
            else:
                st.info(t("awaiting", label=labels[i]))
        if len(st.session_state.abc_points) >= 4:
            p = st.session_state.abc_points[3]
            st.success(f"{t('pt_o')}: {fmt_price(p['y'])}  ({p['t']:%Y-%m-%d %H:%M})")
        elif len(st.session_state.abc_points) == 3:
            st.info(t("awaiting_origin"))
        if st.button(t("clear_points"), **WIDE):
            reset_points()
            st.rerun()


    is_fx = is_fx_asset(ASSET_ROUTER[asset_name])
    df_raw, fetch_err = fetch_smart_data(asset_name, tf_name)
    df_raw = prepare_ohlc(df_raw, tf_name, is_fx, count_weekend, drop_clearing, offset_choice)
    if is_crypto_asset(ASSET_ROUTER[asset_name]) and tf_name in ("MN3", "MN6", "MN24") and 0 < len(df_raw) < MIN_LTF_BARS:
        st.info(t("crypto_hist_note", tf=tf_name, n=len(df_raw)))
    event = None
    if df_raw.empty:
        refresh_button("refresh_term")
        st.warning(t("no_data"))
        if fetch_err:
            st.caption(t("reason", detail=fmt_err(fetch_err)))
    else:
        if fetch_err:
            st.caption(t("history_partial", detail=fmt_err(fetch_err)))
        df = add_indicators(df_raw)
        df_plot = df.tail(250).copy()
        df_plot["x_idx"] = np.arange(len(df_plot))
        UIP = chart_ui(MOBILE)
        major_high_mask, major_low_mask = enforce_visible_extremes(df_plot)
        df_plot["Major_High"] = major_high_mask
        df_plot["Major_Low"] = major_low_mask
        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=df_plot["x_idx"], open=df_plot["Open"], high=df_plot["High"], low=df_plot["Low"], close=df_plot["Close"],
            increasing_line_color=CLR_CANDLE_UP_EDGE,
            increasing_fillcolor=CLR_CANDLE_UP_BODY,
            increasing_line_width=1,
            decreasing_line_color=CLR_CANDLE_DN_EDGE,
            decreasing_fillcolor=CLR_CANDLE_DN_BODY,
            decreasing_line_width=1,
            name=t("chart_price"),
        ))
        last_close = float(df_plot["Close"].iloc[-1])
        pfmt = tick_fmt(last_close)
        time_txt = df_plot.index.strftime("%Y-%m-%d %H:%M").to_numpy()


        def marker_trace(mask, kind, price_col, offset_mult, size, color, name, group):
            m = np.asarray(mask, dtype=bool)
            sub = df_plot.loc[m]
            sign = 1 if kind == "High" else -1
            return go.Scatter(
                x=sub["x_idx"], y=sub[price_col] + sign * sub["ATR"] * offset_mult,
                mode="markers", marker=dict(size=size, color=color), name=name,
                legendgroup=group, showlegend=False,
                customdata=sub[price_col].to_numpy(dtype=float), text=time_txt[np.flatnonzero(m)],
                hovertemplate=f"{name}<br>{t('hover_' + kind.lower())}: %{{customdata:{pfmt}}}<br>%{{text}}<extra></extra>",
            )


        minor_high = df_plot["Minor_High"].to_numpy(dtype=bool) & ~major_high_mask
        minor_low = df_plot["Minor_Low"].to_numpy(dtype=bool) & ~major_low_mask
        fig.add_trace(marker_trace(minor_high, "High", "High", 0.2, UIP["mark_minor"], CLR_MINOR, t("chart_minor_high"), "minor"))
        fig.add_trace(marker_trace(minor_low, "Low", "Low", 0.2, UIP["mark_minor"], CLR_MINOR, t("chart_minor_low"), "minor"))
        fig.add_trace(marker_trace(major_high_mask, "High", "High", 0.5, UIP["mark_major"], CLR_MAJOR, t("chart_major_high"), "major"))
        fig.add_trace(marker_trace(major_low_mask, "Low", "Low", 0.5, UIP["mark_major"], CLR_MAJOR, t("chart_major_low"), "major"))
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode="markers",
            marker=dict(size=UIP["mark_minor"], color=CLR_MINOR),
            name=t("chart_minor_group"), legendgroup="minor", showlegend=True, hoverinfo="skip",
        ))
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode="markers",
            marker=dict(size=UIP["mark_major"], color=CLR_MAJOR),
            name=t("chart_major_group"), legendgroup="major", showlegend=True, hoverinfo="skip",
        ))
        fig.add_trace(go.Scatter(x=df_plot["x_idx"], y=df_plot["tenkan"], line=dict(color=CLR_TENKAN, width=1.5), name="Tenkan-sen"))
        fig.add_trace(go.Scatter(x=df_plot["x_idx"], y=df_plot["kijun"], line=dict(color=CLR_KIJUN, width=2), name="Kijun-sen"))
        # ===== SPEC v3.45: опережающая тень Кидзюнь (+3 бара, пунктир) =====
        kj_fwd = get_kijun_future(df_plot, KIJUN_FORWARD_BARS)
        if kj_fwd:
            _last_x = int(df_plot["x_idx"].iloc[-1])
            _last_kj = float(df_plot["kijun"].iloc[-1])
            if np.isfinite(_last_kj):
                fig.add_trace(go.Scatter(
                    x=[_last_x + i for i in range(len(kj_fwd) + 1)],
                    y=[_last_kj] + kj_fwd,
                    mode="lines",
                    line=dict(color=CLR_KIJUN, width=1.5, dash="dot"),
                    name="Kijun Future (+3)", hoverinfo="skip", showlegend=False,
                ))
        # ===== /SPEC v3.45 =====
        fig.add_trace(go.Scatter(x=df_plot["x_idx"], y=df_plot["chikou"], line=dict(color=CLR_CHIKOU, width=1.2), name="Chikou Span"))
        x_cloud = np.arange(len(df_plot)) + 26
        sa, sb = df_plot["raw_senkou_a"].to_numpy(dtype=float), df_plot["raw_senkou_b"].to_numpy(dtype=float)
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", fill="toself",
                                 fillcolor="rgba(128,128,128,0.25)", line=dict(width=0),
                                 name=t("chart_kumo"), legendgroup="cloud", showlegend=True, hoverinfo="skip"))
        i, n = 0, len(sa)
        while i < n:
            if not (np.isfinite(sa[i]) and np.isfinite(sb[i])):
                i += 1
                continue
            is_up = bool(sa[i] >= sb[i])
            j = i + 1
            while j < n and np.isfinite(sa[j]) and np.isfinite(sb[j]) and bool(sa[j] >= sb[j]) == is_up:
                j += 1
            end = j + 1 if j < n and np.isfinite(sa[j]) and np.isfinite(sb[j]) else j
            if end - i >= 2:
                xs = np.concatenate([x_cloud[i:end], x_cloud[i:end][::-1]])
                ys = np.concatenate([sa[i:end], sb[i:end][::-1]])
                color = CLR_KUMO_UP if is_up else CLR_KUMO_DN
                fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", fill="toself", fillcolor=color,
                                         line=dict(width=0), showlegend=False, legendgroup="cloud", hoverinfo="skip"))
            i = j


        pts = []
        for p in st.session_state.abc_points:
            if p["t"] in df_plot.index:
                pts.append({"x": int(df_plot.index.get_loc(p["t"])), "y": p["y"]})
        abc = st.session_state.abc_points
        mode_now = st.session_state.get("entry_mode", "hosoda")
        armed = trigger_plan(df, abc[:3], mode_now, tf_name, is_fx, last_close) if len(abc) >= 3 else None
        cand = candidate_c_extreme(df_plot)
        tt_x, tt_text = [], []
        x_view_right = float(len(df_plot) - 1 + KIJUN_FORWARD_BARS)
        if len(pts) == 1:
            _pA = pts[0]
            fig.add_trace(go.Scatter(
                x=[_pA["x"]], y=[_pA["y"]],
                mode="markers", marker=dict(size=UIP["wave_mark"], color=CLR_WAVE),
                name=t("chart_wave"), showlegend=False,
                hovertemplate=f"%{{y:{pfmt}}}<extra>A</extra>",
            ))
            ya, ys, yanch, _off, _va = polar_anchor(df_plot, _pA["x"], _pA["y"])
            fig.add_annotation(
                x=_pA["x"], y=ya, text="A", showarrow=False,
                yshift=ys, yanchor=yanch,
                font=dict(size=11, color=CLR_WAVE, family="sans-serif"),
                bgcolor=CLR_LABEL_BG, borderpad=1,
            )
        elif len(pts) == 2:
            _pA, _pB = pts[:2]
            fig.add_trace(go.Scatter(
                x=[_pA["x"], _pB["x"]], y=[_pA["y"], _pB["y"]],
                mode="lines+markers", line=dict(color=CLR_WAVE, width=2),
                marker=dict(size=UIP["wave_mark"]),
                name=t("chart_wave"),
                hovertemplate=f"%{{y:{pfmt}}}<extra>{t('chart_wave')}</extra>",
            ))
            for letter, P_ in zip(("A", "B"), (_pA, _pB)):
                ya, ys, yanch, _off, _va = polar_anchor(df_plot, P_["x"], P_["y"])
                fig.add_annotation(
                    x=P_["x"], y=ya, text=letter, showarrow=False,
                    yshift=ys, yanchor=yanch,
                    font=dict(size=11, color=CLR_WAVE, family="sans-serif"),
                    bgcolor=CLR_LABEL_BG, borderpad=1,
                )
        if len(pts) >= 3:
            A, B, C = pts[:3]
            tg = hosoda_targets(A["y"], B["y"], C["y"])
            V, N, E, NT = tg["V"], tg["N"], tg["E"], tg["NT"]
            colors = {"V": "#f39c12", "N": "#3f7d5c", "E": "#9a5252", "NT": "#7f8c8d"}
            for name, val in {"V": V, "N": N, "E": E, "NT": NT}.items():
                fig.add_hline(y=val, line_dash="dash", line_color=colors[name],
                              annotation_text=f"{name} {fmt_price(val)}", annotation_position="right",
                              annotation_font_size=UIP["ann_font"], annotation_font_color=colors[name])
            time_ab, time_ac = abs(B["x"] - A["x"]), abs(C["x"] - A["x"])
            clock = _forecast_clock(df_plot, tf_name, is_fx)
            x_view_right = float(max(len(df_plot) - 1 + KIJUN_FORWARD_BARS,
                                     C["x"] + TIME_AXIS_FORWARD_BARS))


            def vlabel(x, text, color, y):
                fig.add_annotation(
                    x=x, y=y, xref="x", yref="paper", text=text, textangle=-90, showarrow=False,
                    xanchor="center", yanchor="middle", font=dict(size=UIP["vlabel_font"], color=color),
                    bgcolor=CLR_LABEL_BG, borderpad=1,
                )


            def time_line(x_pos, base, color, dash, y_zone, hover_head, opacity=1.0):
                ts_, fc_ = bar_time_at(df_plot, x_pos, tf_name, is_fx, clock)
                label = time_target_label(base, ts_, fc_, tf_name, MOBILE)
                fs = UIP["vlabel_font"]
                plot_h = max(120.0, float(UIP["height"] - UIP["margin"]["t"] - UIP["margin"]["b"]))
                half = (len(label) * fs * 0.55 / 2.0 + fs * 0.9) / plot_h
                gap_lo = max(0.0, y_zone - half)
                gap_hi = min(1.0, y_zone + half)
                for seg_lo, seg_hi in ((0.0, gap_lo), (gap_hi, 1.0)):
                    if seg_hi > seg_lo:
                        fig.add_shape(type="line", xref="x", yref="paper",
                                      x0=x_pos, x1=x_pos, y0=seg_lo, y1=seg_hi,
                                      line=dict(color=color, width=1, dash=dash),
                                      opacity=opacity, layer="above")
                vlabel(x_pos, label, color, y_zone)
                tt_x.append(x_pos)
                tt_text.append(hover_head + f"<br>{ts_:%Y-%m-%d %H:%M}" + (f" ({t('hover_forecast')})" if fc_ else ""))


            for x_pos, nm, n_bars, col in ((C["x"] + time_ab, "AB", time_ab, "#3f7d5c"),
                                           (C["x"] + time_ac, "AC", time_ac, "#2980b9")):
                time_line(x_pos, f"{nm} {int(n_bars)}", col, "dot", 0.30,
                          t("hover_taiyosuu", name=nm, n=int(n_bars)))
            origin_x = pts[3]["x"] if len(pts) >= 4 else pts[0]["x"]
            for k in KIHON_SUU:
                xk = origin_x + k - 1
                time_line(xk, str(k), "#7f8c8d", "dash", 0.78, t("hover_kihon", k=k), opacity=0.35)


            fig.add_trace(go.Scatter(x=[A["x"], B["x"], C["x"]], y=[A["y"], B["y"], C["y"]],
                                     mode="lines+markers", line=dict(color=CLR_WAVE, width=2),
                                     marker=dict(size=UIP["wave_mark"]),
                                     name=t("chart_wave"),
                                     hovertemplate=f"%{{y:{pfmt}}}<extra>{t('chart_wave')}</extra>"))
            for letter, P_ in zip(("A", "B", "C"), pts[:3]):
                ya, ys, yanch, _off, _va = polar_anchor(df_plot, P_["x"], P_["y"])
                fig.add_annotation(
                    x=P_["x"], y=ya, text=letter, showarrow=False,
                    yshift=ys, yanchor=yanch,
                    font=dict(size=11, color=CLR_WAVE, family="sans-serif"),
                    bgcolor=CLR_LABEL_BG, borderpad=1,
                )
            if len(pts) >= 4:
                O_ = pts[3]
                if O_["x"] != A["x"] or O_["y"] != A["y"]:
                    fig.add_trace(go.Scatter(
                        x=[O_["x"]], y=[O_["y"]], mode="markers",
                        marker=dict(size=7, color=CLR_ORIGIN, symbol="diamond"),
                        name=t("chart_origin"),
                        customdata=[O_["y"]],
                        hovertemplate=t("origin_hover"),
                        showlegend=False,
                    ))
                    ya, ys, yanch, _off, _va = polar_anchor(df_plot, O_["x"], O_["y"])
                    fig.add_annotation(
                        x=O_["x"], y=ya, text="O", showarrow=False,
                        yshift=ys, yanchor=yanch,
                        font=dict(size=11, color=CLR_ORIGIN),
                        bgcolor=CLR_LABEL_BG, borderpad=1,
                    )
        if tt_x:
            y_top = float(df_plot["High"].max())
            fig.add_trace(go.Scatter(
                x=tt_x, y=[y_top] * len(tt_x), mode="markers", marker=dict(size=16, color="rgba(0,0,0,0)"),
                name=t("chart_time_targets"), showlegend=False, text=tt_text, hovertemplate="%{text}<extra></extra>",
            ))
        if cand:
            fig.add_trace(go.Scatter(
                x=[cand["x"]], y=[cand["y"]], mode="markers",
                marker=dict(size=UIP["mark_minor"], color=CLR_CAND_C),
                name=cand_trace_name(), showlegend=True,
                customdata=[cand["price"]],
                hovertemplate=t("cand_hover"),
                hoverlabel=dict(bgcolor=CLR_LABEL_BG, bordercolor=CLR_CAND_C,
                                font=dict(size=11, color=CLR_CAND_C), namelength=0),
            ))
        _n_plt = len(df_plot)
        _z_key = f"zoom_rng_{asset_name}_{tf_name}"
        if _z_key not in st.session_state:
            st.session_state[_z_key] = (0, max(1, _n_plt - 1))
        _z0, _z1 = st.session_state[_z_key]
        _z0 = max(0, min(int(_z0), max(0, _n_plt - 2)))
        _z1 = max(_z0 + 1, min(int(_z1), max(1, _n_plt - 1)))
        _is_zoomed = (_n_plt > 30) and (_z0 > 0 or _z1 < _n_plt - 1)
        _ui_rev = f"{asset_name}_{tf_name}_{st.session_state.chart_ver}"

        tick_step = max(1, ((_z1 - _z0 + 1) if _is_zoomed else _n_plt) // UIP["tick_div"])
        time_fmt = axis_time_fmt(tf_name) if MOBILE else "%Y-%m-%d %H:%M"
        axis_tick_font = dict(size=9 if MOBILE else 10)
        yaxis = dict(side="right", tickformat=tick_fmt(last_close), showgrid=True,
                     gridcolor=CLR_GRID, fixedrange=False, zeroline=False, showline=False,
                     tickfont=axis_tick_font, uirevision=_ui_rev, autorange=True)
        xaxis = dict(tickmode="array", tickvals=df_plot["x_idx"].to_numpy()[::tick_step],
                     ticktext=df_plot.index.strftime(time_fmt)[::tick_step], showgrid=True,
                     gridcolor=CLR_GRID, tickangle=UIP["tick_angle"], fixedrange=False,
                     zeroline=False, showline=False, tickfont=axis_tick_font,
                     uirevision=_ui_rev, autorange=True)
        if _is_zoomed:
            _sub_z = df_plot.iloc[_z0:_z1 + 1]
            _vals_lo = [_sub_z["Low"].min(), _sub_z["senkou_a"].min(), _sub_z["senkou_b"].min()]
            _vals_hi = [_sub_z["High"].max(), _sub_z["senkou_a"].max(), _sub_z["senkou_b"].max()]
            if _z1 >= _n_plt - 1:
                _fwd_c = df_plot.iloc[max(0, _n_plt - 26):]
                _vals_lo.extend([_fwd_c["raw_senkou_a"].min(), _fwd_c["raw_senkou_b"].min()])
                _vals_hi.extend([_fwd_c["raw_senkou_a"].max(), _fwd_c["raw_senkou_b"].max()])
            _y_lo = float(np.nanmin([v for v in _vals_lo if pd.notna(v)]))
            _y_hi = float(np.nanmax([v for v in _vals_hi if pd.notna(v)]))
            _y_pad = max((_y_hi - _y_lo) * 0.12, 1e-6)
            yaxis["range"] = [_y_lo - _y_pad, _y_hi + _y_pad]
            yaxis["autorange"] = False
            _base_r = (_z1 + 26 + 2.0) if _z1 >= _n_plt - 1 else (_z1 + 0.5)
            if len(pts) >= 3 and _z1 >= _n_plt - 1 and pts[2]["x"] >= _z0 and (x_view_right + 1.5) > _base_r:
                _rx = x_view_right + 1.5
            else:
                _rx = _base_r
            xaxis["range"] = [_z0 - 0.5, _rx]
            xaxis["autorange"] = False
        elif len(pts) >= 3 and pts[2]["x"] >= (_n_plt - 90):
            xaxis["range"] = [-0.5, x_view_right + 1.5]
            xaxis["autorange"] = False

        elif len(pts) >= 3:
            xaxis["range"] = [-0.5, x_view_right + 1.5]
            xaxis["autorange"] = False

        fig.update_traces(
            selected=dict(marker=dict(opacity=1.0)),
            unselected=dict(marker=dict(opacity=1.0)),
            selector=dict(type="scatter"),
        )
        fig.update_layout(
            xaxis_rangeslider_visible=False, height=UIP["height"],
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=UIP["margin"],
            yaxis=yaxis, xaxis=xaxis,
            uirevision=_ui_rev,
            hovermode="closest", clickmode="event+select", dragmode="pan",
            font=dict(family="sans-serif"),
            legend=UIP["legend"],
            modebar=dict(bgcolor="rgba(0,0,0,0)", color=CLR_TEXT_NEUTRAL, activecolor="#e74c3c"),
            xaxis_zeroline=False,
            yaxis_zeroline=False,
        )
        with st.container(key="chart_shell"):
            refresh_button("refresh_term")
            png_top_clicked = st.button("PNG", key="png_top_btn", help=t("png_prep_btn"))
            event = st.plotly_chart(
                fig,
                key=f"chart_{st.session_state.chart_ver}",
                on_select="rerun",
                selection_mode="points",
                config={"scrollZoom": False, "displayModeBar": True, "displaylogo": False,
                        "modeBarButtonsToAdd": ["toggleSpikelines"],
                        "modeBarButtonsToRemove": ["toImage", "select2d", "lasso2d"]},
                theme="streamlit",
                **WIDE,
            )
        st.markdown(feed_badge_html(), unsafe_allow_html=True)
        _png_dl_slot = st.empty()
        if _n_plt > 30:
            st.slider(
                "Окно свечей" if LANG == "ru" else "Candle window",
                min_value=0, max_value=_n_plt - 1,
                key=_z_key,
                label_visibility="collapsed",
            )
        status_label = points_bar_text(len(abc))
        if st.button(status_label, key="pts_bar_btn", help=t("pts_reset_tip"), **WIDE):
            reset_points()
            st.rerun()
        if len(abc) >= 3 and len(pts) < 3:
            st.caption(t("points_outside"))



        _htf_memo = {}


        def htf_info():
            if "v" not in _htf_memo:
                htf_tf = htf_for(asset_name, tf_name)
                try:
                    if htf_tf == tf_name:
                        df_h = df_raw
                    else:
                        df_h_raw, _htf_err = fetch_smart_data(asset_name, htf_tf, track=False)
                        df_h = prepare_ohlc(df_h_raw, htf_tf, is_fx, count_weekend, drop_clearing, offset_choice)
                        missing = df_h.empty or len(df_h) < MIN_HTF_BARS_CRYPTO
                        _htf_memo["v"] = (np.zeros(len(df)) if missing else htf_trend_series(df_h, df.index),
                                          htf_tf, missing)
                except Exception:
                    _htf_memo["v"] = (np.zeros(len(df)), htf_tf, True)
            return _htf_memo["v"]


        st.markdown(f"#### {t('ai_title')}")
        ai_light = None
        if len(abc) < 3:
            st.caption(t("ai_hint"))
        elif not SKLEARN_OK:
            st.warning(t("ai_err_sklearn"))
        else:
            htf_arr, _htf_tf, htf_missing = htf_info()
            A_, B_, C_ = abc[:3]
            res = alice_run(df, htf_arr, A_["t"], A_["y"], B_["t"], B_["y"], C_["t"], C_["y"], ALICE_TARGETS)
            if res["status"] != "ok":
                st.info(t("ai_err_" + res["status"], **res.get("kw", {})))
            else:
                ok_targets = []
                for name in ALICE_TARGETS:
                    r = res["targets"][name]
                    if r["status"] != "ok":
                        st.info(t("ai_err_" + r["status"], **r.get("kw", {})))
                        continue
                    light = alice_verdict(r)
                    ok_targets.append((name, r))
                    prefix = f"{name}: " if len(ALICE_TARGETS) > 1 else ""
                    st.markdown(
                        f"{prefix}<span style='color:{ALICE_LIGHT_COLORS[light]}; font-size:1.15rem'>&#9679;</span>"
                        f"&nbsp; {t('ai_light_' + light)}", unsafe_allow_html=True)
                    if ai_light is None:
                        ai_light = light
                if ok_targets:
                    with st.expander(t("ai_details_title")):
                        if htf_missing:
                            st.caption(t("ai_htf_missing"))
                        pc = lambda v: f"{v * 100:.1f}"
                        for name, r in ok_targets:
                            if len(ok_targets) > 1:
                                st.markdown(f"**{t('ai_target_name', target=name)}**")
                            if r["det"]:
                                st.caption(t("ai_det_" + r["det"], target=name))
                            else:
                                st.caption(t("ai_d_probs", pt=pc(r["p_target"]), ps=pc(r["p_stop"]), p0=pc(r["p_timeout"])))
                                rr_txt = f"{r['rr']:.2f}" if r["rr"] is not None else t("ai_na")
                                st.caption(t("ai_d_fair", pf=pc(r["p_fair"]), be=pc(r["be"]), rr=rr_txt))
                                edge_pct = r["edge"] * 100
                                st.caption(t("ai_d_edge", edge="0.0" if abs(edge_pct) < 0.05 else f"{edge_pct:+.1f}",
                                               se=pc(r["se"]), neff=r["n_eff"]))
                            if not r["det"]:
                                auc_txt = f"{r['auc']:.2f}" if r["auc"] is not None else t("ai_na")
                                st.caption(t("ai_stats", n=r["n"], neff=r["n_eff"], ft=pc(r["freq"]["target"]),
                                               fs=pc(r["freq"]["stop"]), f0=pc(r["freq"]["timeout"]), auc=auc_txt))
                            st.caption(t("ai_fractals", a=t("ai_fr_" + r["a_st"]), b=t("ai_fr_" + r["b_st"]),
                                           c=t("ai_fr_" + r["c_st"])))
                            st.caption(t("ai_setup", lag=r["lag"], h=r["h"], hmin=ALICE_HORIZON,
                                           ab=t("ai_cls_" + r["ab"]), cls=t("ai_cls_" + r["cls"])))
                            if r["freq_only"]:
                                st.caption(t("ai_freq_only", k=int(round(r["freq"]["target"] * r["n"])), n=r["n"]))
                            if r["pooled"]:
                                st.caption(t("ai_pooled"))
                            if not r["strict"] and r["cls"] == "minor":
                                st.caption(t("ai_live"))
                            if r["uplift"] is not None:
                                st.caption(t("ai_uplift", v=f"{r['uplift']:+.2f}"))
                            st.caption(t("ai_rel_" + r["reliability"]))
                        st.caption(t("ai_disclaimer"))


        if len(abc) >= 3:
            rA, rB, rC = abc[:3]
            side_buy = rB["y"] > rA["y"]
            r_tg = hosoda_targets(rA["y"], rB["y"], rC["y"])
            target_px = float(r_tg["N"])
            route_r = ASSET_ROUTER[asset_name]
            psize, pkey = point_size(route_r)
            unit = t(pkey)
            pval = pip_value_usd(asset_name, last_close, psize)
            atr_last = float(df["ATR"].iloc[-1])
            atr_c = atr_last if np.isfinite(atr_last) else 0.0
            if rC["t"] in df.index:
                cb = df.loc[rC["t"]]
                if np.isfinite(cb["ATR"]):
                    atr_c = float(cb["ATR"])
            stop_buf = STOP_BUFFER_ATR * atr_c
            stop_c = float(rC["y"]) - stop_buf if side_buy else float(rC["y"]) + stop_buf


            entry_mode = st.selectbox(t("entry_mode"), ["hosoda", "break_b", "market", "custom"],
                                      format_func=lambda k: t("entry_" + k), key="entry_mode")
            plan = armed if entry_mode == mode_now else trigger_plan(df, abc[:3], entry_mode, tf_name, is_fx, last_close)
            entry_px, stop_px, dec, conf_txt, expire_ts, bars_n, level_px = None, stop_c, "market", None, None, 0, None
            atr_show, buf_show, stop_src = atr_c, stop_buf, "c"
            if entry_mode in TRIG_WATCH_BARS:
                if plan is None or not plan.get("ok"):
                    why = (plan or {}).get("why", "ref_missing")
                    st.caption(t("trig_no_cloud") if why == "no_cloud" else t("trig_ref_missing"))
                    dec = "invalid"
                else:
                    dec = plan["dec"]
                    level_px, stop_px = plan["level"], plan["stop"]
                    expire_ts, bars_n = plan["expire"], plan["bars"]
                    atr_show, buf_show, stop_src = plan["atr_now"], plan["buf"], plan["stop_src"]
                    if plan["conf_t"] is not None:
                        conf_txt = f"{plan['conf_t']:%Y-%m-%d %H:%M}"
                    if dec == "expired":
                        st.caption(t("trig_expired_note", bars=bars_n))
                    else:
                        entry_px = plan["entry"]
            elif entry_mode == "market":
                entry_px = last_close
            else:
                st.session_state.setdefault("custom_entry", float(last_close))
                dec_c = price_digits(last_close)
                entry_px = float(st.number_input(t("entry_custom_label"), min_value=0.0,
                                                 step=10.0 ** (-dec_c), format=f"%.{dec_c}f", key="custom_entry"))
                if entry_px <= 0:
                    entry_px = None
                st.caption(t("entry_custom_hint"))


            risk_dist = abs(entry_px - stop_px) if (entry_px is not None and stop_px is not None) else None
            reward_dist = abs(target_px - entry_px) if entry_px is not None else None
            rr = (reward_dist / risk_dist) if (risk_dist is not None and risk_dist > 0) else None


            risk_rows = []
            if level_px is not None:
                risk_rows.append((t("trig_level"), fmt_price(level_px)))
            risk_rows.append((t("trig_decision"), t("dec_" + dec)))
            if plan and plan.get("ok") and plan["dist_atr"] is not None:
                risk_rows.append((t("trig_dist"), f"{plan['dist_atr']:.2f} ATR"))
            if entry_px is not None:
                lbl = t("risk_entry_plan") if dec in ("limit", "watch") else t("risk_entry")
                risk_rows.append((lbl, fmt_price(entry_px)))
            if conf_txt:
                risk_rows.append((t("trig_confirm"), conf_txt))
            elif dec == "watch":
                risk_rows.append((t("trig_confirm"), t("trig_confirm_wait")))
            if stop_px is not None:
                if stop_src == "cloud":
                    sl_lbl = t("risk_stop_cloud_buy" if side_buy else "risk_stop_cloud_sell")
                else:
                    sl_lbl = t("risk_stop_buy" if side_buy else "risk_stop_sell")
                risk_rows.append((sl_lbl, fmt_price(stop_px)))
            risk_rows.append((t("risk_target"), fmt_price(target_px)))
            if expire_ts is not None:
                risk_rows.append((t("trig_window"), str(bars_n)))
                risk_rows.append((t("trig_expire"), f"{expire_ts:%Y-%m-%d %H:%M}"))
            if entry_px is not None and risk_dist is not None:
                risk_rows.append((t("risk_risk"), f"{fmt_points(risk_dist, psize)} {unit}"))
                risk_rows.append((t("risk_reward"), f"{fmt_points(reward_dist, psize)} {unit}"))
                risk_rows.append((t("risk_rr"), f"1 : {rr:.2f}" if rr is not None else t("ai_na")))


            accent = ALICE_LIGHT_COLORS["green" if side_buy else "red"]
            head = t("risk_title") + " · " + t("risk_buy" if side_buy else "risk_sell")
            with st.container(border=True):
                _tbody = "".join(f"<tr><td class='rl'>{k}</td><td class='rv'>{v}</td></tr>" for k, v in risk_rows)
                st.markdown(
                    f"<div style='border-left:4px solid {accent};padding:2px 4px 2px 14px;'>"
                    f"<div class='risk-hd'>{head}</div><table class='risk-tb'>{_tbody}</table></div>",
                    unsafe_allow_html=True,
                )
            if dec == "watch" and level_px is not None:
                st.info(t("risk_wait", dir=t("risk_wait_above" if side_buy else "risk_wait_below"),
                          level=fmt_price(level_px)))


            if MOBILE:
                st.number_input(t("risk_pct_label"), min_value=0.1, max_value=100.0,
                                step=RISK_PCT_STEP, format="%.1f", key="risk_pct",
                                help=t("risk_pct_help"))
                deposit_widget()
            else:
                rc1, rc2, _rc3 = st.columns([1, 1, 2])
                with rc1:
                    st.number_input(t("risk_pct_label"), min_value=0.1, max_value=100.0,
                                    step=RISK_PCT_STEP, format="%.1f", key="risk_pct",
                                    help=t("risk_pct_help"))
                with rc2:
                    deposit_widget()


            risk_pct = float(st.session_state.get("risk_pct", RISK_PCT_DEFAULT))
            lot_ready = (entry_px is not None and rr is not None and pval > 0.0)
            lots, risk_usd, gain_usd = 0.0, 0.0, 0.0
            sym_clean_pre = mt5_symbol(asset_name)
            active_step = bybit_qty_step(sym_clean_pre) if bybit_mode else LOT_STEP
            if lot_ready:
                deposit_val = float(st.session_state.get("account_deposit", 0.0))
                risk_usd = deposit_val * (risk_pct / 100.0)
                pips_risk = risk_dist / psize
                pips_reward = reward_dist / psize
                loss_per_lot = pips_risk * pval
                raw_lots = (risk_usd / loss_per_lot) if loss_per_lot > 0.0 else 0.0
                lots = float(np.floor(raw_lots / active_step) * active_step)
                gain_usd = lots * pips_reward * pval
                lot_decimals = max(2, int(round(-np.log10(active_step))))
                lot_str = f"{lots:.{lot_decimals}f}"
                with st.container(border=True):
                    st.markdown(
                        "<div style='font-size:0.95rem;font-variant-numeric:tabular-nums;padding:2px 4px;'>"
                        + t("lot_line", lots=lot_str,
                            risk=fmt_money(lots * loss_per_lot, "USD"),
                            gain=fmt_money(gain_usd, "USD"))
                        + "</div>",
                        unsafe_allow_html=True,
                    )
            elif entry_px is not None:
                st.caption(t("risk_zero") if rr is None else t("lot_no_value"))


            send_clicked = False
            bybit_arm = False
            sym_clean_btn = mt5_symbol(asset_name)
            active_step_btn = bybit_qty_step(sym_clean_btn) if bybit_mode else LOT_STEP


            # ===== SPEC v3.04: ПЕЙВОЛЛ =====
            if PAYWALL_LOCKED:
                st.warning(t("auth_paywall"))


            if bybit_mode:
                bybit_arm = st.checkbox(t("bybit_confirm_trade"), key="bybit_confirm_arm")
                btn_label = t("bybit_exec_btn")
                btn_disabled = PAYWALL_LOCKED or (not lot_ready) or (lots < active_step_btn) or (not bybit_arm) or (dec in ("expired", "invalid", "watch"))
            else:
                btn_label = t("mt5_exec_btn")
                btn_disabled = PAYWALL_LOCKED or (not lot_ready) or (lots < active_step_btn) or (dec in ("expired", "invalid"))


            if _is_owner((st.session_state.get("auth_user") or {}).get("email")):
                send_clicked = st.button(btn_label, key="exec_order_btn", disabled=btn_disabled, **WIDE)


            if not lot_ready and dec not in ("expired", "invalid"):
                st.caption(t("mt5_need_entry"))
            if bybit_mode and lot_ready and not bybit_arm:
                st.caption(t("bybit_arm_required"))


            if send_clicked:
                sym_clean = mt5_symbol(asset_name)
                side_txt = "BUY" if side_buy else "SELL"
                order_id = f"{sym_clean}-{tf_name}-{int(pd.Timestamp.now().timestamp())}"
                dg = price_digits(last_close)
                if dec == "market":
                    otype_str = "Market"
                    exec_price = None
                elif dec == "limit":
                    otype_str = "Limit"
                    exec_price = round(float(entry_px), dg)
                else:
                    otype_str = "Market"
                    exec_price = None
                if bybit_mode:
                    bybit_side = "Buy" if side_buy else "Sell"
                    step = bybit_qty_step(sym_clean)
                    deposit_val = float(st.session_state.get("account_deposit", 0.0))
                    risk_usd = deposit_val * (risk_pct / 100.0)
                    pips_risk = risk_dist / psize
                    loss_per_lot = pips_risk * pval
                    raw_lots = (risk_usd / loss_per_lot) if loss_per_lot > 0.0 else 0.0
                    qty_eff = float(np.floor(raw_lots / step) * step)
                    if qty_eff < step:
                        qty_eff = step
                    decimals = max(0, int(round(-np.log10(step))))
                    qty_str = f"{qty_eff:.{decimals}f}"
                    sl_str = f"{round(float(stop_px), dg):.{dg}f}"
                    tp_str = f"{round(float(target_px), dg):.{dg}f}"
                    key, secret = _bybit_credentials()
                    is_dry_run = False
                    if not key or not secret:
                        is_dry_run = True
                    elif not wallet_live_flag:
                        is_dry_run = True
                    elif wallet_equity is not None and wallet_equity <= 0.0:
                        is_dry_run = True
                    if is_dry_run:
                        st.warning(t("bybit_sim_banner", sym=sym_clean, side=bybit_side, qty=qty_str))
                    else:
                        with st.spinner(t("bybit_sending")):
                            ok, code, msg = send_bybit_order(
                                sym=sym_clean, side=bybit_side, order_type=otype_str,
                                qty=qty_str, price=exec_price, sl=sl_str, tp=tp_str, order_id=order_id
                            )
                        if ok:
                            st.success(t("bybit_order_success", oid=order_id))
                        else:
                            st.error(t("bybit_order_err", code=code, msg=msg))
                else:
                    otype = dec if dec in ("market", "limit", "watch") else "market"
                    payload = {
                        "token": _mt5_secret(),
                        "id": order_id,
                        "symbol": sym_clean,
                        "side": side_txt,
                        "tf": tf_name,
                        "order_type": otype,
                        "trigger": round(float(level_px if level_px is not None else entry_px), dg),
                        "entry": round(float(entry_px), dg),
                        "sl": round(float(stop_px), dg),
                        "tp": round(float(target_px), dg),
                        "risk_percent": float(risk_pct),
                        "atr": round(float(atr_show), 8),
                        "comment": "Hosoda N",
                    }
                    if plan and plan.get("ok"):
                        payload["ref_time"] = f"{plan['ref_t']:%Y-%m-%d %H:%M}"
                    if expire_ts is not None:
                        payload["expire"] = f"{expire_ts:%Y-%m-%d %H:%M}"
                    confirm_label = t("tg_confirm_btn", sym=sym_clean, side=side_txt, lots=f"{lots:.2f}")
                    with st.spinner(t("mt5_sending")):
                        ok, err = send_mt5_order(payload, confirm_label)
                    if ok:
                        st.success(t("mt5_sent"))
                        st.caption(t("mt5_sent_id", oid=order_id, sym=sym_clean, side=side_txt,
                                       dec=t("dec_" + dec), lots=f"{lots:.2f}", risk=f"{risk_pct:.2f}"))
                        if otype == "watch":
                            st.caption(t("mt5_after_watch"))
                        elif otype == "limit":
                            st.caption(t("mt5_after_limit"))
                        st.caption(t("mt5_confirm_note"))
                    else:
                        st.error(t("mt5_err", detail=err))


        # ===== SPEC v3.80: ЭКСПОРТ ГРАФИКА-ОТЧЁТА В PNG ДЛЯ ВСЕХ КЛИЕНТОВ =====
        _tg_pts = [{"x": p_["x"], "y": p_["y"]} for p_ in pts] if len(pts) >= 3 else []
        _tg_abc = st.session_state.abc_points[:3]
        _tg_targets = hosoda_targets(*(p_["y"] for p_ in _tg_abc)) if len(_tg_abc) == 3 else {}
        _htf_arr_t, _htf_tf_t, _htf_missing_t = htf_info()
        _trend_val = float(_htf_arr_t[-1]) if (not _htf_missing_t and len(_htf_arr_t)) else 0.0
        _trend_key = {1.0: "tg_up", -1.0: "tg_down", 0.0: "tg_flat"}.get(_trend_val, "tg_na") if not _htf_missing_t else "tg_na"
        _rep_sig = (asset_name, tf_name, len(abc), str(df_plot.index[-1]))

        _footer_lines = [
            f"ICHIMOKU WAVE TERMINAL | {asset_label(asset_name)} ({tf_name}) | {df_plot.index[-1]:%Y-%m-%d %H:%M} | Feed: {feed_source()}",
            f"Price: {fmt_price(last_close)} | HTF ({_htf_tf_t}): {t(_trend_key)}"
            + (f" | Target N: {fmt_price(_tg_targets['N'])}" if _tg_targets else "")
            + (f" | Alice AI: {t('ai_light_' + ai_light)}" if ai_light else ""),
        ]
        if len(abc) >= 3 and entry_px is not None and stop_px is not None:
            _side_lbl = t("risk_buy") if side_buy else t("risk_sell")
            _rr_s = f"1:{rr:.2f}" if rr is not None else "n/a"
            _lot_s = f"{lots:.2f} lot" if lot_ready else "n/a"
            _footer_lines.append(
                f"Setup: {_side_lbl} | Entry: {fmt_price(entry_px)} | Stop: {fmt_price(stop_px)} | R:R {_rr_s} | Risk {risk_pct:.1f}% ({_lot_s})"
            )
        _footer_txt = "\n".join(_footer_lines)

        if png_top_clicked:
            with st.spinner(t("png_making")):
                try:
                    _png_buf = _render_chart_matplotlib(
                        df_plot, _tg_pts, _tg_targets,
                        f"{asset_label(asset_name)} | {tf_name}",
                        tf_name, is_fx, MOBILE, footer_text=_footer_txt,
                    )
                    _sym_fn = mt5_symbol(asset_name)
                    _ts_fn = df_plot.index[-1].strftime("%Y%m%d_%H%M")
                    st.session_state["ready_png_report"] = {
                        "sig": _rep_sig,
                        "bytes": _png_buf.getvalue(),
                        "name": f"IWT_{_sym_fn}_{tf_name}_{_ts_fn}.png",
                    }
                except Exception as _pe:
                    st.error(safe_err(_pe))

        _ready_rep = st.session_state.get("ready_png_report")
        if _ready_rep and _ready_rep.get("sig") == _rep_sig:
            _png_dl_slot.download_button(
                t("png_dl_btn"),
                data=_ready_rep["bytes"],
                file_name=_ready_rep["name"],
                mime="image/png",
                type="primary",
                key="png_dl_btn_top",
                **WIDE,
            )

            

        if _is_owner((st.session_state.get("auth_user") or {}).get("email")) and st.button(t("tg_button"), key="tg_send", **WIDE):
            token, chat_id = _tg_credentials()
            if not token or not chat_id:
                st.error(t("tg_no_secrets"))
            else:
                with st.spinner(t("tg_sending")):
                    tg_pts = [{"x": p_["x"], "y": p_["y"]} for p_ in pts] if len(pts) >= 3 else []
                    tg_abc = st.session_state.abc_points[:3]
                    tg_targets = hosoda_targets(*(p_["y"] for p_ in tg_abc)) if len(tg_abc) == 3 else {}
                    htf_arr_t, htf_tf_t, htf_missing_t = htf_info()
                    trend_key = {1.0: "tg_up", -1.0: "tg_down", 0.0: "tg_flat"}[float(htf_arr_t[-1])] if not htf_missing_t else "tg_na"
                    report = t(
                        "tg_report", symbol=asset_label(asset_name), tf=tf_name, bar=f"{df_plot.index[-1]:%Y-%m-%d %H:%M}",
                        price=fmt_price(last_close), htf=htf_tf_t, trend=t(trend_key),
                        target=fmt_price(tg_targets["N"]) if tg_targets else t("tg_na"),
                        verdict=t("ai_light_" + ai_light) if ai_light else t("tg_na"),
                        feed=feed_source())
                    png, _engine = render_chart_png(fig, df_plot, tg_pts, tg_targets,
                                                    f"{asset_label(asset_name)} | {tf_name}", tf_name, is_fx, MOBILE)
                    ok, err = send_telegram(token, chat_id, report, png)
                if not ok:
                    st.error(t("tg_err", detail=err))
                elif png is None:
                    st.warning(t("tg_sent_text"))
                else:
                    st.success(t("tg_sent"))


    if (event and event.selection and event.selection.get("points")
            and len(event.selection["points"]) == 1 and len(st.session_state.abc_points) < 4):
        clicked = event.selection["points"][0]
        x_val = clicked.get("x")
        if x_val is not None:
            rows = df_plot.loc[df_plot["x_idx"] == x_val]
            if not rows.empty:
                row = rows.iloc[0]
                curve = clicked.get("curve_number", clicked.get("curveNumber"))
                tname = None
                if isinstance(curve, (int, np.integer)) and 0 <= int(curve) < len(fig.data):
                    tname = fig.data[int(curve)].name
                price = None
                if tname in (t("chart_minor_high"), t("chart_major_high")):
                    price = float(row["High"])
                elif tname in (t("chart_minor_low"), t("chart_major_low")):
                    price = float(row["Low"])
                elif tname == cand_trace_name():
                    price = float(row["High"]) if (cand and cand["kind"] == "high") else float(row["Low"])
                elif tname == t("chart_price"):
                    y_val = clicked.get("y")
                    if y_val is None or abs(float(y_val) - row["High"]) <= abs(float(y_val) - row["Low"]):
                        price = float(row["High"])
                    else:
                        price = float(row["Low"])
                if price is not None and not any(p["t"] == row.name for p in st.session_state.abc_points):
                    st.session_state.abc_points.append({"t": row.name, "y": price})
                    sync_points_to_url()
                    st.rerun()


gc.collect()
