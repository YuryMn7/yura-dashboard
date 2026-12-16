"""Treasury & SaaS Billing Module — Ichimoku Wave Terminal.
SPEC v3.70 (MODULAR TREASURY: CRYPTOBOT API + TRIBUTE + LICENSE KEYS + OWNER CONSOLE).

Integrates cleanly with app.py without mutating analytical or data-feed modules.
Dependencies: requests, pandas, streamlit (standard project stack).
Secrets used (server-side only):
  - SUPABASE_URL, SUPABASE_SERVICE_KEY
  - CRYPTOBOT_TOKEN, CRYPTOBOT_TESTNET (optional, "true"/"false")
  - TRIBUTE_PRO_URL, TRIBUTE_VIP_URL (optional card/Stars checkout links)
  - TERMINAL_BASE_URL (optional return button URL inside CryptoBot)
"""
import json
import math
import re
import secrets
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests
import streamlit as st

_ST_VER = tuple(int(x) for x in re.findall(r"\d+", st.__version__)[:2])
WIDE = {"width": "stretch"} if _ST_VER >= (1, 50) else {"use_container_width": True}

CRYPTOBOT_API_MAIN = "https://pay.crypt.bot/api"
CRYPTOBOT_API_TEST = "https://testnet-pay.crypt.bot/api"
CRYPTOBOT_ACCEPTED_ASSETS = "USDT,TON,BTC,ETH,TRX,USDC"
INVOICE_TTL_SECONDS = 3600
REUSE_WINDOW_MINUTES = 30

PLANS = {
    "pro_49": {
        "code": "pro_49",
        "price_usd": 49.00,
        "days": 30,
        "badge": "PRO",
        "name": {"ru": "PRO Трейдер", "en": "PRO Trader"},
        "features": {
            "ru": [
                "Полный Радар по всем рыночным активам и ТФ",
                "Каноническое ядро Хосоды (A-B-C-O, V/N/E/NT, Кихон Суу)",
                "Нейросеть Alice AI (Zero-Lag оценка вероятности)",
                "Калькулятор проп-рисков и торговый шлюз MT5 (2FA Guardian)",
            ],
            "en": [
                "Full Multi-Asset Market Scanner (Radar) across all TFs",
                "Canonical Hosoda Engine (A-B-C-O, V/N/E/NT, Kihon Suu)",
                "Alice AI Zero-Lag Probability Inference",
                "Prop-Risk Calculator & MT5 (2FA Guardian) Execution",
            ],
        },
    },
    "vip_79": {
        "code": "vip_79",
        "price_usd": 79.00,
        "days": 30,
        "badge": "VIP",
        "name": {"ru": "Institutional Desk (VIP)", "en": "Institutional Desk (VIP)"},
        "features": {
            "ru": [
                "Все возможности тарифа PRO Трейдер",
                "Расширенная аналитика и контроль дневных лимитов просадки",
                "Ранний доступ к научному ядру Кучера (SK-FX / SK-Channel)",
                "Приоритетная поддержка Архитектора и кастомные настройки",
            ],
            "en": [
                "Everything in PRO Trader",
                "Extended Account Telemetry & Prop Drawdown Guardrails",
                "Early Access to Kucher SK-FX / SK-Channel Modules",
                "Priority Architect Support & Custom Onboarding",
            ],
        },
    },
}

TR_I18N = {
    "ru": {
        "sidebar_btn": "💎 Тарифы и продление PRO",
        "sidebar_admin_btn": "🏛 Казна Владельца (Admin)",
        "banner_expired": "Срок доступа истёк — торговое исполнение заблокировано. Оформите подписку, чтобы разблокировать ордера.",
        "banner_open_btn": "💎 Продлить подписку ($49 / $79)",
        "page_title": "Казна и управление подпиской",
        "back_btn": "← Вернуться в терминал",
        "status_lbl": "Текущий статус",
        "valid_until_lbl": "Действует до (UTC)",
        "days_left": "осталось {d} дн.",
        "status_owner": "PRO · ВЛАДЕЛЕЦ (Бессрочно)",
        "status_pro": "АКТИВНА ({tier})",
        "status_trial": "ТРИАЛ ({d} дн.)",
        "status_expired": "ИСТЕКЛА",
        "choose_plan": "Выберите тарифный план (30 дней):",
        "per_month": "/ 30 дней",
        "tab_crypto": "CryptoBot (USDT / TON / BTC)",
        "tab_tribute": "Карты / Telegram Stars (Tribute)",
        "tab_key": "Ключ активации",
        "cb_create_btn": "💎 Выставить счёт CryptoBot — ${price:.0f} ({plan})",
        "cb_creating": "Формируем защищённый счёт в CryptoBot...",
        "cb_inv_box": "Счёт #{eid} · к оплате ${amt:.2f} USD (USDT TRC20/TON, TON, BTC, ETH)",
        "cb_open_tg": "✈ Оплатить в Telegram (@CryptoBot)",
        "cb_open_web": "🌐 Оплатить в Web-приложении",
        "cb_check_btn": "🔄 Проверить оплату",
        "cb_checking": "Проверяем статус платежа в CryptoBot...",
        "cb_sync_btn": "Проверить все мои незавершённые счета",
        "cb_still_active": "Счёт #{eid} ещё не оплачен. Завершите перевод и нажмите «Проверить оплату».",
        "cb_expired": "Срок действия счёта #{eid} истёк. Создайте новый счёт.",
        "cb_no_token": "Оплата через CryptoBot временно не настроена (отсутствует CRYPTOBOT_TOKEN).",
        "cb_testnet_badge": "🧪 Включён тестовый режим CryptoTestnetBot (реальные деньги не списываются).",
        "db_no_service": "Модуль базы Казны не подключён: добавьте SUPABASE_SERVICE_KEY в секреты Streamlit.",
        "tribute_desc": "Оплата банковской картой (РФ / СНГ / Мир) или Telegram Stars через сервис Tribute.",
        "tribute_pay_btn": "💳 Перейти к оплате {plan} (${price:.0f}) в Tribute",
        "tribute_after": "После оплаты в Tribute вы получите ключ активации — введите его на соседней вкладке «Ключ активации».",
        "tribute_not_cfg": "Прямые ссылки Tribute пока не заданы (TRIBUTE_PRO_URL / TRIBUTE_VIP_URL). Используйте вкладку CryptoBot или ключ активации.",
        "key_label": "Введите код активации",
        "key_ph": "IWT-PRO-XXXX-XXXX",
        "key_btn": "🔑 Активировать ключ",
        "key_empty": "Введите код активации.",
        "key_invalid": "Ключ не найден. Проверьте правильность символов.",
        "key_used": "Этот ключ уже был использован ранее.",
        "activated_ok": "Доступ успешно активирован! Тариф {tier} продлён до {dt} UTC (+{days} дн.).",
        "already_credited": "Этот платёж уже был зачислен ранее. Подписка активна до {dt} UTC.",
        "admin_title": "🏛 Консоль Владельца (Казна)",
        "admin_tab_keys": "Генератор ключей",
        "admin_tab_invoices": "Журнал счетов",
        "admin_tab_grant": "Продлить по Email",
        "admin_gen_tier": "Тариф ключа",
        "admin_gen_days": "Срок (дней)",
        "admin_gen_note": "Примечание (клиент / Tribute / MQL5)",
        "admin_gen_btn": "Выпустить одноразовый ключ",
        "admin_gen_ok": "Ключ выпущен! Передайте его пользователю:",
        "admin_grant_email": "Email пользователя",
        "admin_grant_btn": "Начислить дни доступа",
        "admin_grant_ok": "Пользователю {email} начислено +{days} дн. ({tier}), действует до {dt}.",
        "admin_user_404": "Пользователь с таким Email не найден в базе Supabase Auth.",
        "admin_rev_paid": "Оплачено счетов",
        "admin_rev_sum": "Выручка (USD)",
        "admin_rev_keys": "Свободных ключей",
    },
    "en": {
        "sidebar_btn": "💎 Plans & PRO Billing",
        "sidebar_admin_btn": "🏛 Owner Treasury (Admin)",
        "banner_expired": "Subscription expired — trade execution is locked. Upgrade to unlock live order routing.",
        "banner_open_btn": "💎 Upgrade / Renew ($49 / $79)",
        "page_title": "Treasury & Subscription Management",
        "back_btn": "← Back to Terminal",
        "status_lbl": "Current Status",
        "valid_until_lbl": "Valid Until (UTC)",
        "days_left": "{d} days left",
        "status_owner": "PRO · OWNER (Lifetime)",
        "status_pro": "ACTIVE ({tier})",
        "status_trial": "TRIAL ({d}d)",
        "status_expired": "EXPIRED",
        "choose_plan": "Select your plan (30 days):",
        "per_month": "/ 30 days",
        "tab_crypto": "CryptoBot (USDT / TON / BTC)",
        "tab_tribute": "Cards / Telegram Stars (Tribute)",
        "tab_key": "Activation Key",
        "cb_create_btn": "💎 Create CryptoBot Invoice — ${price:.0f} ({plan})",
        "cb_creating": "Creating secure invoice via CryptoBot...",
        "cb_inv_box": "Invoice #{eid} · Due ${amt:.2f} USD (USDT TRC20/TON, TON, BTC, ETH)",
        "cb_open_tg": "✈ Pay in Telegram (@CryptoBot)",
        "cb_open_web": "🌐 Pay in Web App",
        "cb_check_btn": "🔄 Verify Payment",
        "cb_checking": "Checking payment status with CryptoBot...",
        "cb_sync_btn": "Check all my pending invoices",
        "cb_still_active": "Invoice #{eid} is still pending. Complete the transfer and click Verify Payment.",
        "cb_expired": "Invoice #{eid} has expired. Please create a new invoice.",
        "cb_no_token": "CryptoBot checkout is not configured yet (CRYPTOBOT_TOKEN missing).",
        "cb_testnet_badge": "🧪 CryptoTestnetBot sandbox mode active (no real funds charged).",
        "db_no_service": "Treasury DB key missing: add SUPABASE_SERVICE_KEY to Streamlit secrets.",
        "tribute_desc": "Pay via Bank Card or Telegram Stars through Tribute.",
        "tribute_pay_btn": "💳 Pay {plan} (${price:.0f}) via Tribute",
        "tribute_after": "After paying in Tribute, enter your activation key under the 'Activation Key' tab.",
        "tribute_not_cfg": "Tribute links are not configured yet (TRIBUTE_PRO_URL / TRIBUTE_VIP_URL). Use CryptoBot or an Activation Key.",
        "key_label": "Enter activation key",
        "key_ph": "IWT-PRO-XXXX-XXXX",
        "key_btn": "🔑 Activate Key",
        "key_empty": "Please enter an activation key.",
        "key_invalid": "Invalid activation key.",
        "key_used": "This activation key has already been redeemed.",
        "activated_ok": "Access activated! Plan {tier} extended until {dt} UTC (+{days} days).",
        "already_credited": "This payment was already credited. Active until {dt} UTC.",
        "admin_title": "🏛 Owner Treasury Console",
        "admin_tab_keys": "Key Generator",
        "admin_tab_invoices": "Invoices Ledger",
        "admin_tab_grant": "Grant by Email",
        "admin_gen_tier": "Key Plan Tier",
        "admin_gen_days": "Duration (days)",
        "admin_gen_note": "Note (client / Tribute / MQL5)",
        "admin_gen_btn": "Generate Single-Use Key",
        "admin_gen_ok": "Key generated! Share it with the customer:",
        "admin_grant_email": "User Email",
        "admin_grant_btn": "Grant Access Days",
        "admin_grant_ok": "Granted +{days} days ({tier}) to {email}, valid until {dt}.",
        "admin_user_404": "No user found with this email in Supabase Auth.",
        "admin_rev_paid": "Paid Invoices",
        "admin_rev_sum": "Revenue (USD)",
        "admin_rev_keys": "Unused Keys",
    },
}


def _tt(lang, key, **kw):
    d = TR_I18N.get(lang) or TR_I18N["en"]
    txt = d.get(key) or TR_I18N["en"].get(key, key)
    return txt.format(**kw) if kw else txt


def _secrets_cfg():
    def _g(k, default=""):
        try:
            return str(st.secrets.get(k, default) or "").strip()
        except Exception:
            return default

    return {
        "sb_url": _g("SUPABASE_URL").rstrip("/"),
        "sb_service": _g("SUPABASE_SERVICE_KEY"),
        "cb_token": _g("CRYPTOBOT_TOKEN"),
        "cb_test": _g("CRYPTOBOT_TESTNET").lower() in ("1", "true", "yes"),
        "tribute_pro": _g("TRIBUTE_PRO_URL"),
        "tribute_vip": _g("TRIBUTE_VIP_URL"),
        "base_url": _g("TERMINAL_BASE_URL"),
    }


def _mask_err(e):
    txt = e if isinstance(e, str) else f"{type(e).__name__}: {e}"
    cfg = _secrets_cfg()
    for s in (cfg["sb_service"], cfg["cb_token"]):
        if s and len(s) >= 6:
            txt = txt.replace(s, "***")
    return txt


def _sb_headers(service_key, prefer=None):
    h = {
        "apikey": service_key,
        "Authorization": f"Bearer {service_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if prefer:
        h["Prefer"] = prefer
    return h


def fetch_profile_service(user_id):
    cfg = _secrets_cfg()
    if not cfg["sb_url"] or not cfg["sb_service"] or not user_id:
        return None
    try:
        r = requests.get(
            f"{cfg['sb_url']}/rest/v1/profiles",
            params={"id": f"eq.{user_id}", "select": "*"},
            headers=_sb_headers(cfg["sb_service"]),
            timeout=8,
        )
        if r.status_code == 200:
            rows = r.json()
            if isinstance(rows, list) and rows:
                return rows[0]
    except Exception:
        pass
    return None


def _sb_rpc(fn_name, payload):
    cfg = _secrets_cfg()
    if not cfg["sb_url"] or not cfg["sb_service"]:
        return False, {"error": "db_no_service"}
    try:
        r = requests.post(
            f"{cfg['sb_url']}/rest/v1/rpc/{fn_name}",
            json=payload,
            headers=_sb_headers(cfg["sb_service"]),
            timeout=10,
        )
        if r.status_code not in (200, 201):
            return False, {"error": f"RPC HTTP {r.status_code}: {_mask_err(r.text[:160])}"}
        return True, r.json()
    except Exception as e:
        return False, {"error": _mask_err(e)}


def _cb_base(cfg):
    return CRYPTOBOT_API_TEST if cfg["cb_test"] else CRYPTOBOT_API_MAIN


def _cb_request(method, http_method="GET", params=None, json_body=None):
    cfg = _secrets_cfg()
    if not cfg["cb_token"]:
        return False, "no_token"
    url = f"{_cb_base(cfg)}/{method}"
    headers = {"Crypto-Pay-API-Token": cfg["cb_token"], "Accept": "application/json"}
    try:
        if http_method == "POST":
            r = requests.post(url, json=json_body, headers=headers, timeout=12)
        else:
            r = requests.get(url, params=params, headers=headers, timeout=12)
        res = r.json()
        if not isinstance(res, dict) or not res.get("ok"):
            err = res.get("error", {}) if isinstance(res, dict) else {}
            msg = err.get("name") or str(err) or f"HTTP {r.status_code}"
            return False, _mask_err(msg)
        return True, res.get("result")
    except Exception as e:
        return False, _mask_err(e)


def _find_recent_pending_invoice(user_id, plan_tier):
    cfg = _secrets_cfg()
    if not cfg["sb_url"] or not cfg["sb_service"]:
        return None
    since = (datetime.now(timezone.utc) - timedelta(minutes=REUSE_WINDOW_MINUTES)).isoformat()
    try:
        r = requests.get(
            f"{cfg['sb_url']}/rest/v1/invoices",
            params={
                "user_id": f"eq.{user_id}",
                "provider": "eq.cryptobot",
                "plan_tier": f"eq.{plan_tier}",
                "status": "eq.pending",
                "created_at": f"gte.{since}",
                "order": "created_at.desc",
                "limit": "1",
            },
            headers=_sb_headers(cfg["sb_service"]),
            timeout=8,
        )
        if r.status_code == 200:
            rows = r.json()
            if isinstance(rows, list) and rows:
                return rows[0]
    except Exception:
        pass
    return None


def _save_pending_invoice(user_id, plan_tier, inv):
    cfg = _secrets_cfg()
    if not cfg["sb_url"] or not cfg["sb_service"]:
        return False, "db_no_service"
    plan = PLANS[plan_tier]
    pay_url = inv.get("bot_invoice_url") or inv.get("pay_url") or ""
    row = {
        "user_id": str(user_id),
        "provider": "cryptobot",
        "external_id": str(inv["invoice_id"]),
        "plan_tier": plan_tier,
        "days_to_add": int(plan["days"]),
        "amount_usd": float(plan["price_usd"]),
        "status": "pending",
        "pay_url": pay_url,
        "raw_payload": inv,
    }
    try:
        r = requests.post(
            f"{cfg['sb_url']}/rest/v1/invoices",
            json=row,
            headers=_sb_headers(cfg["sb_service"], prefer="return=representation"),
            timeout=10,
        )
        if r.status_code in (200, 201):
            return True, None
        return False, f"DB HTTP {r.status_code}: {_mask_err(r.text[:160])}"
    except Exception as e:
        return False, _mask_err(e)


def _mark_invoice_expired(external_id):
    cfg = _secrets_cfg()
    if not cfg["sb_url"] or not cfg["sb_service"]:
        return
    try:
        requests.patch(
            f"{cfg['sb_url']}/rest/v1/invoices",
            params={"provider": "eq.cryptobot", "external_id": f"eq.{external_id}", "status": "eq.pending"},
            json={"status": "expired"},
            headers=_sb_headers(cfg["sb_service"]),
            timeout=6,
        )
    except Exception:
        pass


def verify_cryptobot_invoice(user_id, external_id):
    ok, res = _cb_request("getInvoices", "GET", params={"invoice_ids": str(external_id)})
    if not ok:
        return False, "api_error", res
    items = res.get("items", []) if isinstance(res, dict) else (res if isinstance(res, list) else [])
    target = None
    for item in items:
        if str(item.get("invoice_id")) == str(external_id):
            target = item
            break
    if target is None:
        return False, "not_found", None
    status = str(target.get("status", "active")).lower()
    if status == "paid":
        raw_pl = target.get("payload")
        if raw_pl:
            try:
                pl = json.loads(raw_pl)
                if str(pl.get("uid", "")) != str(user_id):
                    return False, "user_mismatch", None
            except Exception:
                return False, "payload_invalid", None
        rpc_ok, rpc_res = _sb_rpc(
            "activate_paid_invoice",
            {
                "p_provider": "cryptobot",
                "p_external_id": str(external_id),
                "p_user_id": str(user_id),
                "p_raw": target,
            },
        )
        if not rpc_ok or not rpc_res.get("ok"):
            return False, "rpc_error", (rpc_res or {}).get("error", "unknown")
        return True, "paid", rpc_res
    if status == "expired":
        _mark_invoice_expired(str(external_id))
        return True, "expired", target
    return True, "active", target


def create_or_reuse_cryptobot_invoice(user_id, user_email, plan_tier, lang):
    cfg = _secrets_cfg()
    if not cfg["sb_url"] or not cfg["sb_service"]:
        return False, _tt(lang, "db_no_service"), None
    if not cfg["cb_token"]:
        return False, _tt(lang, "cb_no_token"), None

    existing = _find_recent_pending_invoice(user_id, plan_tier)
    if existing:
        ext_id = str(existing["external_id"])
        v_ok, v_state, v_data = verify_cryptobot_invoice(user_id, ext_id)
        if v_ok and v_state == "paid":
            return True, "already_paid_sync", v_data
        if v_ok and v_state == "active" and isinstance(v_data, dict):
            return True, "active", {
                "invoice_id": ext_id,
                "amount_usd": float(existing["amount_usd"]),
                "plan_tier": plan_tier,
                "bot_url": v_data.get("bot_invoice_url") or v_data.get("pay_url") or existing.get("pay_url"),
                "web_url": v_data.get("web_app_invoice_url") or v_data.get("mini_app_invoice_url") or "",
            }

    plan = PLANS[plan_tier]
    pl = json.dumps({"uid": str(user_id), "plan": plan_tier, "email": str(user_email)}, separators=(",", ":"))
    body = {
        "currency_type": "fiat",
        "fiat": "USD",
        "accepted_assets": CRYPTOBOT_ACCEPTED_ASSETS,
        "amount": f"{plan['price_usd']:.2f}",
        "description": f"Ichimoku Wave Terminal — {plan['badge']} ({plan['days']}d)",
        "payload": pl,
        "allow_comments": False,
        "allow_anonymous": True,
        "expires_in": INVOICE_TTL_SECONDS,
    }
    if cfg["base_url"].startswith("https://"):
        body["paid_btn_name"] = "viewItem"
        body["paid_btn_url"] = cfg["base_url"]

    ok, inv = _cb_request("createInvoice", "POST", json_body=body)
    if not ok:
        return False, str(inv), None

    saved, err = _save_pending_invoice(user_id, plan_tier, inv)
    if not saved:
        return False, str(err), None

    return True, "active", {
        "invoice_id": str(inv["invoice_id"]),
        "amount_usd": float(plan["price_usd"]),
        "plan_tier": plan_tier,
        "bot_url": inv.get("bot_invoice_url") or inv.get("pay_url") or "",
        "web_url": inv.get("web_app_invoice_url") or inv.get("mini_app_invoice_url") or "",
    }


def sync_pending_invoices(user_id):
    cfg = _secrets_cfg()
    if not cfg["sb_url"] or not cfg["sb_service"] or not cfg["cb_token"]:
        return None
    try:
        r = requests.get(
            f"{cfg['sb_url']}/rest/v1/invoices",
            params={
                "user_id": f"eq.{user_id}",
                "provider": "eq.cryptobot",
                "status": "eq.pending",
                "order": "created_at.desc",
                "limit": "5",
            },
            headers=_sb_headers(cfg["sb_service"]),
            timeout=8,
        )
        if r.status_code != 200:
            return None
        rows = r.json()
        if not isinstance(rows, list) or not rows:
            return None
        ids = ",".join(str(x["external_id"]) for x in rows)
        ok, res = _cb_request("getInvoices", "GET", params={"invoice_ids": ids})
        if not ok:
            return None
        items = res.get("items", []) if isinstance(res, dict) else (res if isinstance(res, list) else [])
        for it in items:
            if str(it.get("status", "")).lower() == "paid":
                v_ok, v_state, v_data = verify_cryptobot_invoice(user_id, str(it["invoice_id"]))
                if v_ok and v_state == "paid":
                    return v_data
            elif str(it.get("status", "")).lower() == "expired":
                _mark_invoice_expired(str(it["invoice_id"]))
    except Exception:
        pass
    return None


def _inject_treasury_css():
    st.markdown(
        """<style>
.tr-status-card {
    border: 1px solid rgba(128, 128, 128, 0.25);
    background: var(--secondary-background-color);
    border-radius: 2px;
    padding: 12px 16px;
    margin: 0.4rem 0 1rem 0;
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
}
.tr-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
    margin: 0.6rem 0 1rem 0;
}
@media (max-width: 768px) {
    .tr-grid { grid-template-columns: 1fr; }
}
.tr-card {
    border: 1px solid rgba(128, 128, 128, 0.28);
    background: var(--secondary-background-color);
    border-radius: 2px;
    padding: 14px 16px;
    color: var(--text-color);
}
.tr-card-vip {
    border-left: 3px solid #a88a45;
}
.tr-card-pro {
    border-left: 3px solid #3f7d5c;
}
.tr-badge {
    font-size: 0.72rem; letter-spacing: 0.08em; font-weight: 700;
    text-transform: uppercase; opacity: 0.8;
}
.tr-name {
    font-size: 1.1rem; font-weight: 700; margin: 2px 0 6px 0;
}
.tr-price {
    font-size: 1.65rem; font-weight: 700; font-variant-numeric: tabular-nums;
    margin-bottom: 10px;
}
.tr-price span { font-size: 0.85rem; font-weight: 400; opacity: 0.65; }
.tr-feat {
    margin: 0; padding-left: 1.1rem; font-size: 0.86rem; line-height: 1.55; opacity: 0.9;
}
.tr-inv-box {
    border: 1px solid rgba(128, 128, 128, 0.3);
    border-left: 3px solid var(--primary-color);
    background: var(--secondary-background-color);
    border-radius: 2px;
    padding: 12px 14px;
    margin: 0.5rem 0;
    font-variant-numeric: tabular-nums;
}
</style>""",
        unsafe_allow_html=True,
    )


def _fmt_vu(v):
    ts = pd.to_datetime(v, utc=True, errors="coerce")
    if pd.isna(ts):
        return "—", 0
    now = pd.Timestamp.now(tz="UTC")
    days = max(0, int(math.ceil((ts - now).total_seconds() / 86400)))
    return ts.strftime("%Y-%m-%d %H:%M"), days


def render_sidebar_cta(sub_state, is_owner, lang, wide_kw):
    label = _tt(lang, "sidebar_admin_btn") if is_owner else _tt(lang, "sidebar_btn")
    if st.button(label, key="tr_sidebar_open", **wide_kw):
        st.session_state["show_treasury"] = True
        st.rerun()


def render_paywall_banner(lang, wide_kw, btn_key="tr_banner_open"):
    st.warning(_tt(lang, "banner_expired"))
    if st.button(_tt(lang, "banner_open_btn"), key=btn_key, **wide_kw):
        st.session_state["show_treasury"] = True
        st.rerun()


def _render_owner_console(owner_email, lang, wide_kw):
    cfg = _secrets_cfg()
    st.markdown("---")
    with st.expander(_tt(lang, "admin_title"), expanded=False):
        if not cfg["sb_url"] or not cfg["sb_service"]:
            st.warning(_tt(lang, "db_no_service"))
            return

        tab_k, tab_i, tab_g = st.tabs([
            _tt(lang, "admin_tab_keys"),
            _tt(lang, "admin_tab_invoices"),
            _tt(lang, "admin_tab_grant"),
        ])

        with tab_k:
            c1, c2 = st.columns(2)
            with c1:
                g_tier = st.selectbox(
                    _tt(lang, "admin_gen_tier"),
                    ["pro_49", "vip_79"],
                    format_func=lambda k: f"{PLANS[k]['badge']} (${PLANS[k]['price_usd']:.0f})",
                    key="tr_adm_tier",
                )
            with c2:
                g_days = st.number_input(_tt(lang, "admin_gen_days"), min_value=1, max_value=3650, value=30, step=1, key="tr_adm_days")
            g_note = st.text_input(_tt(lang, "admin_gen_note"), key="tr_adm_note", placeholder="Tribute Card / MQL5 Bundle")
            if st.button(_tt(lang, "admin_gen_btn"), key="tr_adm_gen", **wide_kw):
                prefix = "VIP" if g_tier == "vip_79" else "PRO"
                raw_hex = secrets.token_hex(4).upper()
                new_code = f"IWT-{prefix}-{raw_hex[:4]}-{raw_hex[4:]}"
                try:
                    r = requests.post(
                        f"{cfg['sb_url']}/rest/v1/license_keys",
                        json={
                            "code": new_code,
                            "plan_tier": g_tier,
                            "days_to_add": int(g_days),
                            "note": g_note.strip() or None,
                            "created_by": owner_email,
                        },
                        headers=_sb_headers(cfg["sb_service"]),
                        timeout=8,
                    )
                    if r.status_code in (200, 201):
                        st.success(_tt(lang, "admin_gen_ok"))
                        st.code(new_code, language=None)
                    else:
                        st.error(f"DB HTTP {r.status_code}: {_mask_err(r.text[:160])}")
                except Exception as e:
                    st.error(_mask_err(e))

            try:
                rk = requests.get(
                    f"{cfg['sb_url']}/rest/v1/license_keys",
                    params={"order": "created_at.desc", "limit": "15"},
                    headers=_sb_headers(cfg["sb_service"]),
                    timeout=8,
                )
                if rk.status_code == 200 and isinstance(rk.json(), list) and rk.json():
                    df_k = pd.DataFrame(rk.json())
                    cols = [c for c in ("code", "plan_tier", "days_to_add", "note", "redeemed_at") if c in df_k.columns]
                    st.dataframe(df_k[cols], hide_index=True, **wide_kw)
            except Exception:
                pass

        with tab_i:
            try:
                ri = requests.get(
                    f"{cfg['sb_url']}/rest/v1/invoices",
                    params={"order": "created_at.desc", "limit": "30"},
                    headers=_sb_headers(cfg["sb_service"]),
                    timeout=8,
                )
                if ri.status_code == 200 and isinstance(ri.json(), list):
                    rows = ri.json()
                    paid_rows = [x for x in rows if x.get("status") == "paid"]
                    rev = sum(float(x.get("amount_usd") or 0) for x in paid_rows)
                    m1, m2 = st.columns(2)
                    m1.metric(_tt(lang, "admin_rev_paid"), len(paid_rows))
                    m2.metric(_tt(lang, "admin_rev_sum"), f"${rev:,.2f}")
                    if rows:
                        df_i = pd.DataFrame(rows)
                        cols = [c for c in ("created_at", "provider", "plan_tier", "amount_usd", "status", "external_id") if c in df_i.columns]
                        st.dataframe(df_i[cols], hide_index=True, **wide_kw)
            except Exception as e:
                st.error(_mask_err(e))

        with tab_g:
            ge_mail = st.text_input(_tt(lang, "admin_grant_email"), key="tr_adm_email")
            c1, c2 = st.columns(2)
            with c1:
                ge_tier = st.selectbox("Tier", ["pro_49", "vip_79"], key="tr_adm_grant_tier")
            with c2:
                ge_days = st.number_input("Days", min_value=1, max_value=3650, value=30, step=1, key="tr_adm_grant_days")
            if st.button(_tt(lang, "admin_grant_btn"), key="tr_adm_grant_btn", **wide_kw):
                if ge_mail.strip():
                    ok, res = _sb_rpc(
                        "admin_grant_days_by_email",
                        {"p_email": ge_mail.strip(), "p_plan_tier": ge_tier, "p_days": int(ge_days)},
                    )
                    if ok and res.get("ok"):
                        dt_s, _ = _fmt_vu(res.get("valid_until"))
                        st.success(_tt(lang, "admin_grant_ok", email=ge_mail.strip(), days=int(ge_days), tier=PLANS[ge_tier]["badge"], dt=dt_s))
                    elif (res or {}).get("error") == "user_not_found":
                        st.error(_tt(lang, "admin_user_404"))
                    else:
                        st.error((res or {}).get("error", "Error"))


def render_treasury_page(user, profile, is_owner, lang, wide_kw, mobile=False, on_refresh_profile=None):
    _inject_treasury_css()
    cfg = _secrets_cfg()
    uid = (user or {}).get("id")
    email = str((user or {}).get("email") or "—")

    flash = st.session_state.pop("treasury_flash", None)
    if flash:
        st.success(flash)

    top_c1, top_c2 = st.columns([3, 1] if not mobile else [1, 1])
    with top_c1:
        st.markdown(f"<h2 class='app-title'>{_tt(lang, 'page_title')}</h2>", unsafe_allow_html=True)
    with top_c2:
        if st.button(_tt(lang, "back_btn"), key="tr_back_btn", **wide_kw):
            st.session_state["show_treasury"] = False
            st.rerun()

    vu_str, days_left = _fmt_vu((profile or {}).get("valid_until"))
    sub_raw = str((profile or {}).get("subscription_status", "trial")).lower()
    tier_raw = str((profile or {}).get("plan_tier", "trial")).upper()
    if is_owner:
        st_badge = f"🟢 {_tt(lang, 'status_owner')}"
        st_color = "#3f7d5c"
    elif sub_raw == "active" and days_left > 0:
        t_lbl = "VIP" if "VIP" in tier_raw else "PRO"
        st_badge = f"🟢 {_tt(lang, 'status_pro', tier=t_lbl)} · {_tt(lang, 'days_left', d=days_left)}"
        st_color = "#3f7d5c"
    elif sub_raw == "trial" and days_left > 0:
        st_badge = f"🟡 {_tt(lang, 'status_trial', d=days_left)}"
        st_color = "#a88a45"
    else:
        st_badge = f"🔴 {_tt(lang, 'status_expired')}"
        st_color = "#9a5252"

    st.markdown(
        f"<div class='tr-status-card'>"
        f"<div><div style='font-size:0.75rem;opacity:0.65;'>{_tt(lang, 'status_lbl')} · {email}</div>"
        f"<div style='font-weight:700;color:{st_color};margin-top:2px;'>{st_badge}</div></div>"
        f"<div style='text-align:right;'><div style='font-size:0.75rem;opacity:0.65;'>{_tt(lang, 'valid_until_lbl')}</div>"
        f"<div style='font-weight:600;font-variant-numeric:tabular-nums;'>{vu_str}</div></div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    cards_html = ["<div class='tr-grid'>"]
    for code in ("pro_49", "vip_79"):
        p = PLANS[code]
        cls = "tr-card-vip" if code == "vip_79" else "tr-card-pro"
        feats = "".join(f"<li>{f}</li>" for f in p["features"].get(lang, p["features"]["en"]))
        cards_html.append(
            f"<div class='tr-card {cls}'>"
            f"<div class='tr-badge'>{p['badge']}</div>"
            f"<div class='tr-name'>{p['name'].get(lang, p['name']['en'])}</div>"
            f"<div class='tr-price'>${p['price_usd']:.0f} <span>{_tt(lang, 'per_month')}</span></div>"
            f"<ul class='tr-feat'>{feats}</ul>"
            f"</div>"
        )
    cards_html.append("</div>")
    st.markdown("".join(cards_html), unsafe_allow_html=True)

    st.session_state.setdefault("treasury_plan", "pro_49")
    plan_tier = st.radio(
        _tt(lang, "choose_plan"),
        ["pro_49", "vip_79"],
        horizontal=True,
        format_func=lambda k: f"{PLANS[k]['name'].get(lang, PLANS[k]['name']['en'])} — ${PLANS[k]['price_usd']:.0f}",
        key="treasury_plan",
    )
    sel_plan = PLANS[plan_tier]

    tab_cb, tab_tr, tab_key = st.tabs([
        _tt(lang, "tab_crypto"),
        _tt(lang, "tab_tribute"),
        _tt(lang, "tab_key"),
    ])

    with tab_cb:
        if cfg["cb_test"]:
            st.info(_tt(lang, "cb_testnet_badge"))
        if not cfg["sb_service"]:
            st.warning(_tt(lang, "db_no_service"))
        if not cfg["cb_token"]:
            st.warning(_tt(lang, "cb_no_token"))

        if st.button(
            _tt(lang, "cb_create_btn", price=sel_plan["price_usd"], plan=sel_plan["badge"]),
            key="tr_cb_create",
            disabled=(not cfg["cb_token"] or not cfg["sb_service"]),
            **wide_kw,
        ):
            with st.spinner(_tt(lang, "cb_creating")):
                ok, state, data = create_or_reuse_cryptobot_invoice(uid, email, plan_tier, lang)
            if ok and state == "already_paid_sync":
                if on_refresh_profile:
                    on_refresh_profile()
                dt_s, _ = _fmt_vu((data or {}).get("valid_until"))
                st.session_state.pop("treasury_active_inv", None)
                st.session_state["treasury_flash"] = _tt(
                    lang, "activated_ok",
                    tier=PLANS.get((data or {}).get("plan_tier", plan_tier), sel_plan)["badge"],
                    dt=dt_s,
                    days=(data or {}).get("days", 30),
                )
                st.rerun()
            elif ok and state == "active":
                st.session_state["treasury_active_inv"] = data
            else:
                st.error(str(state))

        act = st.session_state.get("treasury_active_inv")
        if act:
            st.markdown(
                f"<div class='tr-inv-box'>"
                f"<b>{_tt(lang, 'cb_inv_box', eid=act['invoice_id'], amt=act['amount_usd'])}</b>"
                f"</div>",
                unsafe_allow_html=True,
            )
            b1, b2 = st.columns(2)
            with b1:
                if act.get("bot_url"):
                    st.link_button(_tt(lang, "cb_open_tg"), act["bot_url"], **wide_kw)
            with b2:
                if act.get("web_url"):
                    st.link_button(_tt(lang, "cb_open_web"), act["web_url"], **wide_kw)

            if st.button(_tt(lang, "cb_check_btn"), key="tr_cb_check", type="primary", **wide_kw):
                with st.spinner(_tt(lang, "cb_checking")):
                    v_ok, v_state, v_data = verify_cryptobot_invoice(uid, act["invoice_id"])
                if v_ok and v_state == "paid":
                    if on_refresh_profile:
                        on_refresh_profile()
                    st.session_state.pop("treasury_active_inv", None)
                    dt_s, _ = _fmt_vu((v_data or {}).get("valid_until"))
                    key_msg = "already_credited" if (v_data or {}).get("already_paid") else "activated_ok"
                    st.session_state["treasury_flash"] = _tt(
                        lang, key_msg,
                        tier=PLANS.get((v_data or {}).get("plan_tier", plan_tier), sel_plan)["badge"],
                        dt=dt_s,
                        days=(v_data or {}).get("days", 30),
                    )
                    st.rerun()
                elif v_ok and v_state == "active":
                    st.info(_tt(lang, "cb_still_active", eid=act["invoice_id"]))
                elif v_ok and v_state == "expired":
                    st.session_state.pop("treasury_active_inv", None)
                    st.warning(_tt(lang, "cb_expired", eid=act["invoice_id"]))
                else:
                    st.error(str(v_data or v_state))

        if cfg["cb_token"] and cfg["sb_service"]:
            if st.button(_tt(lang, "cb_sync_btn"), key="tr_cb_sync", **wide_kw):
                with st.spinner(_tt(lang, "cb_checking")):
                    synced = sync_pending_invoices(uid)
                if synced:
                    if on_refresh_profile:
                        on_refresh_profile()
                    dt_s, _ = _fmt_vu(synced.get("valid_until"))
                    st.session_state["treasury_flash"] = _tt(
                        lang, "activated_ok",
                        tier=PLANS.get(synced.get("plan_tier", plan_tier), sel_plan)["badge"],
                        dt=dt_s,
                        days=synced.get("days", 30),
                    )
                    st.rerun()
                else:
                    st.info(_tt(lang, "cb_still_active", eid="—"))

    with tab_tr:
        st.caption(_tt(lang, "tribute_desc"))
        t_url = cfg["tribute_vip"] if plan_tier == "vip_79" else cfg["tribute_pro"]
        if t_url:
            st.link_button(
                _tt(lang, "tribute_pay_btn", plan=sel_plan["badge"], price=sel_plan["price_usd"]),
                t_url,
                **wide_kw,
            )
            st.info(_tt(lang, "tribute_after"))
        else:
            st.info(_tt(lang, "tribute_not_cfg"))

    with tab_key:
        k_in = st.text_input(_tt(lang, "key_label"), placeholder=_tt(lang, "key_ph"), key="tr_key_input")
        if st.button(_tt(lang, "key_btn"), key="tr_key_submit", disabled=(not cfg["sb_service"]), **wide_kw):
            code_clean = k_in.strip()
            if not code_clean:
                st.warning(_tt(lang, "key_empty"))
            else:
                ok, res = _sb_rpc("redeem_license_key", {"p_code": code_clean, "p_user_id": str(uid)})
                if ok and res.get("ok"):
                    if on_refresh_profile:
                        on_refresh_profile()
                    dt_s, _ = _fmt_vu(res.get("valid_until"))
                    t_b = PLANS.get(res.get("plan_tier", "pro_49"), PLANS["pro_49"])["badge"]
                    st.session_state["treasury_flash"] = _tt(lang, "activated_ok", tier=t_b, dt=dt_s, days=res.get("days", 30))
                    st.rerun()
                else:
                    err = (res or {}).get("error", "error")
                    if err == "invalid_key":
                        st.error(_tt(lang, "key_invalid"))
                    elif err == "already_redeemed":
                        st.error(_tt(lang, "key_used"))
                    else:
                        st.error(str(err))

    if is_owner:
        _render_owner_console(email, lang, wide_kw)
