import os
import json
import random
import math
import urllib.request
import urllib.parse
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

ORDERS_FILE = "orders.json"
USERS_FILE = "users.json"
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "").strip()
ADMIN_PIN = os.environ.get("ADMIN_PIN", "2009").strip()
COMMISSION_RATE = 0.15

OTP_STORE = {}

SERVICES = [
    {
        "id": "taxi",
        "name": "TAXI",
        "title": "SwiftGo TAXI",
        "category": "taxi",
        "base_fare": 3000,
        "per_km": 800,
        "badge_bg": "linear-gradient(135deg, #22c55e, #059669)",
        "show_label": False,
        "svg": """<svg width="34" height="34" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="12.5" y="6.5" width="11" height="4.2" rx="1.8" fill="#111827"/>
          <path d="M13.8 8.6H22.2" stroke="#facc15" stroke-width="1.4" stroke-linecap="round"/>
          <path d="M6.5 21.5L8.9 13.2C9.4 11.6 10.8 10.5 12.5 10.5H23.5C25.2 10.5 26.6 11.6 27.1 13.2L29.5 21.5V26.5H25.8V24.2H10.2V26.5H6.5V21.5Z" fill="#facc15"/>
          <path d="M10.4 14H25.6L26.8 18.2H9.2L10.4 14Z" fill="#1e293b"/>
          <rect x="9.5" y="20.2" width="4.2" height="2.2" rx="1.1" fill="#ffffff"/>
          <rect x="22.3" y="20.2" width="4.2" height="2.2" rx="1.1" fill="#ffffff"/>
          <rect x="15.2" y="20.6" width="5.6" height="1.5" rx="0.75" fill="#111827"/>
        </svg>""",
    },
    {
        "id": "food",
        "name": "Food",
        "title": "SwiftGo Food",
        "category": "delivery",
        "base_fare": 2500,
        "per_km": 600,
        "badge_bg": "linear-gradient(135deg, #fb923c, #ef4444)",
        "show_label": True,
        "svg": """<svg width="34" height="34" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M18.5 7.5C20.2 9.4 17.1 11.2 18.8 13" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>
          <circle cx="18" cy="14.5" r="2.1" fill="#ffffff"/>
          <path d="M7.5 23.5C7.5 17.8 12.2 13.8 18 13.8C23.8 13.8 28.5 17.8 28.5 23.5H7.5Z" fill="#ffffff"/>
          <path d="M12.2 21.2C12.8 18.8 14.5 17 16.8 16.3" stroke="#fb923c" stroke-width="1.8" stroke-linecap="round"/>
          <rect x="5" y="24.5" width="26" height="3.2" rx="1.6" fill="#ffffff"/>
        </svg>""",
    },
    {
        "id": "mart",
        "name": "Mart",
        "title": "SwiftGo Mart",
        "category": "delivery",
        "base_fare": 2000,
        "per_km": 500,
        "badge_bg": "linear-gradient(135deg, #10b981, #0d9488)",
        "show_label": False,
        "svg": """<svg width="34" height="34" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M13 12.5V9.8C13 7 15.2 5 18 5C20.8 5 23 7 23 9.8V12.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
          <path d="M8.5 12.5H27.5L29 29.5H7L8.5 12.5Z" fill="#ffffff"/>
          <path d="M12.5 17.5H14.5L15.6 22.8H22.2L23.4 18.6H15" stroke="#0d9488" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="16.5" cy="25.2" r="1.2" fill="#0d9488"/>
          <circle cx="21.5" cy="25.2" r="1.2" fill="#0d9488"/>
        </svg>""",
    },
]

PAYMENT_CHANNELS = ["KPay", "WavePay", "AYA Pay", "CB Pay", "KBZ Bank", "AYA Bank", "CB Bank", "Cash"]

DEFAULT_DRIVERS = [
    {
        "id": "drv_1",
        "role": "driver",
        "name": "Ko Kyaw Zin",
        "phone": "09880163068",
        "email": "driver1@swiftgo.app",
        "address": "Yangon",
        "nrc": "12/OKK(N)000001",
        "car_type": "Toyota Prius (Hybrid)",
        "car_plate": "YGN-7G/4821",
        "rating": 4.9,
        "photo_data": "",
        "lat": 16.852,
        "lng": 96.192,
        "payments": {
            "KPay": "09880163068",
            "WavePay": "09880163068",
            "AYA Pay": "09880163068",
            "CB Pay": "09880163068",
            "KBZ Bank": "KBZ-001",
            "AYA Bank": "AYA-001",
            "CB Bank": "CB-001",
            "Cash": "Cash",
        },
    },
    {
        "id": "drv_2",
        "role": "driver",
        "name": "Ko Mg Mg",
        "phone": "09770001102",
        "email": "driver2@swiftgo.app",
        "address": "Yangon",
        "nrc": "12/TGG(N)000002",
        "car_type": "Honda Fit (Sedan)",
        "car_plate": "YGN-9L/2390",
        "rating": 4.8,
        "photo_data": "",
        "lat": 16.835,
        "lng": 96.175,
        "payments": {
            "KPay": "09770001102",
            "WavePay": "09770001102",
            "AYA Pay": "09770001102",
            "CB Pay": "09770001102",
            "KBZ Bank": "KBZ-002",
            "AYA Bank": "AYA-002",
            "CB Bank": "CB-002",
            "Cash": "Cash",
        },
    },
    {
        "id": "drv_3",
        "role": "driver",
        "name": "Ko Thu Ra",
        "phone": "09770001103",
        "email": "driver3@swiftgo.app",
        "address": "Yangon",
        "nrc": "12/SCL(N)000003",
        "car_type": "Suzuki Swift",
        "car_plate": "YGN-5K/9104",
        "rating": 4.7,
        "photo_data": "",
        "lat": 16.812,
        "lng": 96.165,
        "payments": {
            "KPay": "09770001103",
            "WavePay": "09770001103",
            "AYA Pay": "09770001103",
            "CB Pay": "09770001103",
            "KBZ Bank": "KBZ-003",
            "AYA Bank": "AYA-003",
            "CB Bank": "CB-003",
            "Cash": "Cash",
        },
    },
    {
        "id": "drv_4",
        "role": "driver",
        "name": "Ko Htet Aung",
        "phone": "09770001104",
        "email": "driver4@swiftgo.app",
        "address": "Yangon",
        "nrc": "12/MGD(N)000004",
        "car_type": "Toyota Fielder",
        "car_plate": "YGN-4N/6675",
        "rating": 4.9,
        "photo_data": "",
        "lat": 16.790,
        "lng": 96.155,
        "payments": {
            "KPay": "09770001104",
            "WavePay": "09770001104",
            "AYA Pay": "09770001104",
            "CB Pay": "09770001104",
            "KBZ Bank": "KBZ-004",
            "AYA Bank": "AYA-004",
            "CB Bank": "CB-004",
            "Cash": "Cash",
        },
    },
]

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="my">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SwiftGo</title>
  <link rel="icon" type="image/png" href="/static/logo.png" />
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <style>
    :root {
      --grab: #00b14f;
      --grab-dark: #007a36;
      --grab-soft: rgba(0, 177, 79, 0.10);
      --bg: #eef3f0;
      --card: #ffffff;
      --text: #152019;
      --muted: #5b6b62;
      --border: #dce6e0;
      --panel: #f7faf8;
      --shadow: 0 12px 28px rgba(13, 42, 25, 0.08);
    }
    body.dark-mode {
      --grab-soft: rgba(16, 212, 102, 0.14);
      --bg: #0b110d;
      --card: #131c16;
      --text: #f0f6f2;
      --muted: #93a69b;
      --border: #233329;
      --panel: #101813;
      --shadow: 0 14px 32px rgba(0, 0, 0, 0.45);
    }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, BlinkMacSystemFont, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); transition: background 0.2s ease, color 0.2s ease; }

    .logo-wrap { display: flex; align-items: center; gap: 10px; }
    .logo-img {
      height: 44px; width: auto; max-width: 140px; border-radius: 12px;
      object-fit: contain; background: #ffffff; padding: 4px 8px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.14);
    }
    .logo-fallback {
      width: 44px; height: 44px; border-radius: 12px;
      background: linear-gradient(135deg, #ffffff, #e6f8ee);
      color: var(--grab-dark); display: grid; place-items: center;
      font-weight: 900; font-size: 21px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.14);
    }

    #authGate {
      min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px;
      background: radial-gradient(circle at top right, #18cf68 0%, #008c3e 42%, var(--bg) 42%);
    }
    .auth-card {
      width: 100%; max-width: 500px; background: var(--card); border-radius: 24px; padding: 26px;
      box-shadow: var(--shadow); border: 1px solid var(--border);
    }
    .auth-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }
    .auth-card h2 { margin: 0; font-size: 23px; font-weight: 900; color: var(--grab-dark); }
    .auth-sub { margin: 8px 0 14px; color: var(--muted); font-size: 13px; }
    .lang-row { display: inline-flex; gap: 4px; background: var(--panel); padding: 3px; border-radius: 999px; border: 1px solid var(--border); }
    .lang-btn {
      border: none; background: transparent; padding: 5px 11px; border-radius: 999px;
      font-size: 11px; font-weight: 800; color: var(--muted); cursor: pointer;
    }
    .lang-btn.active { background: linear-gradient(135deg, var(--grab), var(--grab-dark)); color: #fff; }
    .header-actions .lang-row { background: rgba(255,255,255,0.16); border-color: rgba(255,255,255,0.22); }
    .header-actions .lang-btn { color: #fff; }
    .header-actions .lang-btn.active { background: #fff; color: var(--grab-dark); }

    .role-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 12px; }
    .role-btn {
      padding: 11px; border-radius: 14px; border: 1.5px solid var(--border);
      background: var(--panel); color: var(--text); font-weight: 800; font-size: 13px; cursor: pointer;
    }
    .role-btn.active { border-color: var(--grab); background: var(--grab-soft); color: var(--grab-dark); }
    .auth-tabs {
      display: grid; grid-template-columns: 1fr 1fr; gap: 6px;
      background: var(--panel); padding: 4px; border-radius: 13px; margin-bottom: 12px; border: 1px solid var(--border);
    }
    .auth-tab {
      border: none; background: transparent; padding: 9px; border-radius: 10px;
      font-weight: 700; font-size: 12px; color: var(--muted); cursor: pointer;
    }
    .auth-tab.active { background: var(--card); color: var(--grab-dark); box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
    .otp-banner {
      display: none; margin-top: 8px; background: #fff8e1; border: 1px dashed #f5b400;
      border-radius: 10px; padding: 8px; font-size: 12px; color: #7c5800; text-align: center; font-weight: 800;
    }
    .btn-primary {
      width: 100%; border: none; border-radius: 14px;
      background: linear-gradient(135deg, var(--grab), var(--grab-dark)); color: #fff;
      padding: 13px; font-size: 14px; font-weight: 800; cursor: pointer; margin-top: 12px;
      box-shadow: 0 8px 18px rgba(0, 177, 79, 0.25);
    }
    .btn-primary:hover { filter: brightness(1.04); }
    .btn-outline {
      width: 100%; border: 1.5px solid var(--border); border-radius: 12px; background: var(--card); color: var(--text);
      padding: 10px; font-size: 13px; font-weight: 700; cursor: pointer; margin-top: 8px;
    }
    .btn-sm {
      padding: 6px 11px; border-radius: 9px; border: none; font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .btn-accept { background: linear-gradient(135deg, var(--grab), var(--grab-dark)); color: #fff; }
    .btn-next { background: var(--panel); color: var(--text); border: 1px solid var(--border); }

    #mainApp { display: none; }
    .app-header {
      background: linear-gradient(135deg, #00b14f 0%, #006b2f 100%); color: #fff;
      padding: 16px 22px 24px; border-bottom-left-radius: 26px; border-bottom-right-radius: 26px;
      box-shadow: 0 10px 26px rgba(0, 107, 47, 0.22);
    }
    .header-top {
      max-width: 1160px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center;
      flex-wrap: wrap; gap: 10px;
    }
    .brand h1 { margin: 0; font-size: 21px; font-weight: 900; }
    .brand small { display: block; opacity: 0.92; font-size: 11px; }
    .header-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .pill-btn {
      border: 1px solid rgba(255,255,255,0.45); background: rgba(255,255,255,0.10); color: #fff;
      padding: 6px 13px; border-radius: 999px; font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .pill-btn.active { background: #fff; color: var(--grab-dark); border-color: #fff; }

    .container {
      max-width: 1160px; margin: 18px auto 34px; padding: 0 16px;
      display: grid; grid-template-columns: 1.12fr 0.88fr; gap: 20px;
    }
    @media (max-width: 880px) { .container { grid-template-columns: 1fr; } }

    .card {
      background: var(--card); border-radius: 20px; padding: 20px;
      border: 1px solid var(--border); box-shadow: var(--shadow); margin-bottom: 18px;
    }
    .card h3 { margin: 0 0 14px; font-size: 15px; font-weight: 800; }

    .service-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 14px; }
    @media (max-width: 520px) { .service-grid { grid-template-columns: 1fr; } }
    .svc-tile {
      border: 1.5px solid var(--border); background: var(--panel); border-radius: 18px;
      padding: 14px 8px; text-align: center; cursor: pointer; transition: 0.16s ease;
    }
    .svc-tile:hover { transform: translateY(-2px); border-color: var(--grab); }
    .svc-tile.active { background: var(--grab-soft); border-color: var(--grab); box-shadow: 0 6px 16px rgba(0, 177, 79, 0.14); }
    .svc-icon {
      width: 58px; height: 58px; margin: 0 auto 6px; border-radius: 16px;
      display: grid; place-items: center;
      box-shadow: 0 6px 14px rgba(0, 0, 0, 0.14);
    }
    .svc-tile strong { display: block; font-size: 13px; font-weight: 800; margin-top: 2px; }

    .pay-logo-strip {
      display: flex; gap: 7px; flex-wrap: wrap; margin-bottom: 10px;
    }
    .pay-logo-badge {
      display: inline-flex; align-items: center; gap: 6px;
      padding: 5px 11px; border-radius: 999px; font-size: 11.5px; font-weight: 800;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
    }
    .pay-icon-box {
      width: 18px; height: 18px; border-radius: 5px; display: inline-grid; place-items: center;
      background: #ffffff; flex-shrink: 0;
    }
    .lbl-with-logo { display: flex; align-items: center; gap: 6px; margin-top: 9px; margin-bottom: 4px; font-size: 12px; font-weight: 700; }
    .pay-dot {
      width: 15px; height: 15px; border-radius: 4px; display: inline-grid; place-items: center;
      font-size: 9px; font-weight: 900; color: #fff;
    }

    .flow-panel {
      margin-top: 12px; padding: 14px; border-radius: 16px;
      border: 1px solid var(--border); background: var(--panel);
    }
    .flow-title { font-size: 13px; font-weight: 800; color: var(--grab-dark); margin-bottom: 8px; }

    label { display: block; font-size: 12px; font-weight: 700; margin-top: 9px; margin-bottom: 4px; color: var(--text); }
    input, select, textarea {
      width: 100%; padding: 10px 12px; border: 1.5px solid var(--border);
      border-radius: 12px; font-size: 13px; background: var(--card); color: var(--text);
    }
    input:focus, select:focus, textarea:focus { outline: none; border-color: var(--grab); }
    #map { height: 300px; border-radius: 16px; border: 1px solid var(--border); }

    .live-banner {
      margin-top: 12px; padding: 14px; border-radius: 16px;
      background: var(--grab-soft); border: 1.5px solid var(--grab);
      font-size: 13px; font-weight: 800; display: none;
    }
    .live-sub { font-size: 12px; font-weight: 600; color: var(--muted); margin-top: 4px; }

    .assigned-driver-card {
      margin-top: 12px; padding: 14px; border-radius: 16px;
      background: var(--card); border: 1.5px solid var(--grab);
      display: none; flex-direction: column; gap: 10px;
      box-shadow: 0 8px 20px rgba(0, 177, 79, 0.12);
    }
    .drv-top { display: flex; align-items: center; gap: 12px; }
    .drv-avatar {
      width: 62px; height: 62px; border-radius: 16px; object-fit: cover;
      border: 2px solid var(--grab); flex-shrink: 0; background: var(--panel);
    }
    .drv-avatar-fb {
      width: 62px; height: 62px; border-radius: 16px;
      background: linear-gradient(135deg, var(--grab), var(--grab-dark)); color: #fff;
      display: grid; place-items: center; font-weight: 900; font-size: 20px; flex-shrink: 0;
    }
    .drv-meta-line { font-size: 12px; color: var(--muted); margin-top: 3px; }
    .drv-plate-pill {
      display: inline-block; margin-top: 5px; padding: 3px 9px; border-radius: 8px;
      background: #fef3c7; color: #78350f; font-weight: 900; font-size: 12px; border: 1px solid #f59e0b;
    }
    .quick-chat-row { display: flex; gap: 6px; flex-wrap: wrap; }
    .quick-chip {
      border: 1px solid var(--border); background: var(--panel); color: var(--text);
      padding: 5px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; cursor: pointer;
    }
    .quick-chip:hover { border-color: var(--grab); background: var(--grab-soft); }
    .chat-log { font-size: 12px; color: var(--grab-dark); font-weight: 700; min-height: 16px; }
    .star-row { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }

    .rewards-bar {
      display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;
      padding: 10px 12px; border-radius: 14px; background: var(--panel); border: 1px solid var(--border);
      margin-bottom: 12px; font-size: 12px;
    }
    .saved-loc-row { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px; }

    .pay-info {
      margin-top: 8px; background: var(--grab-soft); border: 1px solid var(--border);
      border-radius: 11px; padding: 10px 12px; font-size: 12px;
      display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
    }
    .fare-box {
      background: var(--grab-soft); border: 1.5px solid var(--grab); border-radius: 16px;
      padding: 14px; margin-top: 14px; display: flex; justify-content: space-between; align-items: center; gap: 10px;
    }
    .fare-box strong { font-size: 21px; font-weight: 900; color: var(--grab-dark); }

    .admin-only { display: none; }
    .non-admin-only { display: block; }
    body.admin-mode .admin-only { display: block; }
    body.admin-mode .non-admin-only { display: none; }
    body.admin-mode .container { grid-template-columns: 1fr; }

    .driver-only { display: none; }
    body.driver-mode:not(.admin-mode) .driver-only { display: block; }
    body.driver-mode:not(.admin-mode) .customer-only { display: none; }

    .driver-box {
      margin-top: 10px; background: var(--panel); border: 1px solid var(--border);
      border-radius: 12px; padding: 12px; font-size: 13px;
    }
    .driver-box .row { display: flex; justify-content: space-between; padding: 4px 0; }
    .driver-box .cut { color: #ef4444; font-weight: 600; }
    .driver-box .net { border-top: 1px dashed var(--border); margin-top: 6px; padding-top: 6px; color: var(--grab-dark); font-weight: 700; font-size: 14px; }

    .dispatch-box {
      margin-top: 12px; padding: 12px; border-radius: 14px;
      background: var(--panel); border: 1px solid var(--border); font-size: 12px;
    }
    .order-item { border-bottom: 1px solid var(--border); padding: 10px 0; font-size: 13px; }
    .order-item:last-child { border-bottom: none; }
    .badge { background: #fef3c7; color: #92400e; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }
    .badge-ok { background: #dcfce7; color: #166534; }
    .wallet-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    @media (max-width: 520px) { .wallet-grid { grid-template-columns: 1fr; } }
    .preview-thumb { width: 64px; height: 64px; object-fit: cover; border-radius: 12px; border: 1.5px solid var(--grab); margin-top: 6px; display: none; }
    .stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 14px; }
    @media (max-width: 600px) { .stats-grid { grid-template-columns: 1fr; } }
    .stat-box { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 12px; }
    .stat-box small { color: var(--muted); display: block; font-size: 11px; }
    .stat-box strong { font-size: 18px; color: var(--grab-dark); }
  </style>
</head>
<body>

  <div id="authGate">
    <div class="auth-card">
      <div class="auth-top">
        <div class="logo-wrap">
          <img src="/static/logo.png" alt="SwiftGo" class="logo-img"
               onerror="this.style.display='none'; document.getElementById('authFb').style.display='grid';" />
          <div id="authFb" class="logo-fallback" style="display:none;">S</div>
          <h2>SwiftGo</h2>
        </div>
        <div class="lang-row">
          <button type="button" class="lang-btn active" id="authLangMy" onclick="setLang('my')">မြန်မာ</button>
          <button type="button" class="lang-btn" id="authLangEn" onclick="setLang('en')">EN</button>
          <button type="button" class="lang-btn" onclick="toggleDarkMode()">Dark</button>
        </div>
      </div>
      <p class="auth-sub" id="t_auth_sub">အကောင့်ဖွင့်ပြီး TAXI ခေါ်ယူနိုင်ပါသည်။</p>

      <div class="role-row">
        <button type="button" class="role-btn active" id="roleCustomerBtn" onclick="setRegRole('customer')">Customer Account</button>
        <button type="button" class="role-btn" id="roleDriverBtn" onclick="setRegRole('driver')">Driver Account</button>
      </div>

      <div class="auth-tabs">
        <button type="button" class="auth-tab active" id="tabPhone" onclick="switchAuthTab('phone')">Phone + OTP</button>
        <button type="button" class="auth-tab" id="tabGmail" onclick="switchAuthTab('gmail')">Gmail</button>
      </div>

      <div id="phoneAuthBox">
        <label id="t_lbl_phone_auth">ဖုန်းနံပါတ်</label>
        <input id="authPhone" />
        <button type="button" class="btn-outline" id="t_btn_send_otp" onclick="requestOtp()">OTP Code ပို့မည်</button>
        <div class="otp-banner" id="otpBanner"></div>
        <div id="otpVerifyArea" style="display:none; margin-top:8px;">
          <label id="t_lbl_otp_code">OTP Code (6 digits)</label>
          <input id="authOtp" maxlength="6" />
          <button type="button" class="btn-outline" id="t_btn_verify_otp" onclick="verifyOtpCode()">OTP အတည်ပြုမည်</button>
        </div>
      </div>

      <div id="gmailAuthBox" style="display:none;">
        <label id="t_lbl_email_auth">Gmail လိပ်စာ</label>
        <input id="authEmail" type="email" />
        <label id="t_lbl_gmail_phone">ဖုန်းနံပါတ်</label>
        <input id="authEmailPhone" />
      </div>

      <label id="t_lbl_reg_name">အမည်</label>
      <input id="regName" />

      <label id="t_lbl_invite_code">Referral Invite Code (Optional - Bonus Points)</label>
      <input id="regInviteCode" />

      <div id="driverExtraFields" style="display:none; margin-top:10px; padding:12px; border-radius:14px; background:var(--panel); border:1px solid var(--border);">
        <label id="t_lbl_drv_photo">ယာဉ်မောင်းမျက်နှာပုံ (Driver Photo - မဖြစ်မနေထည့်ရန်)</label>
        <input id="regPhotoFile" type="file" accept="image/*" onchange="handlePhotoUpload(event)" />
        <img id="regPhotoPreview" class="preview-thumb" alt="Driver Photo" />

        <label id="t_lbl_car_type">ကားအမျိုးအစား (Car Type)</label>
        <input id="regCarType" />

        <label id="t_lbl_car_plate">ကားနံပါတ် (Car Plate)</label>
        <input id="regCarPlate" />

        <label id="t_lbl_reg_nrc">မှတ်ပုံတင် (NRC / ID Card)</label>
        <input id="regNrc" />

        <label id="t_lbl_reg_addr">နေရပ်လိပ်စာ</label>
        <input id="regAddress" />

        <div class="flow-title" style="margin-top:10px;" id="t_drv_pay_title">Driver Payment / Bank ချိတ်ဆက်ရန်</div>
        <label>KPay</label><input id="drvKpay" />
        <label>WavePay</label><input id="drvWavepay" />
        <label>AYA Pay / CB Pay</label><input id="drvOtherPay" />
        <label id="t_lbl_drv_bank">ဘဏ်အကောင့် (KBZ / AYA / CB)</label><input id="drvBank" />
      </div>

      <button type="button" class="btn-primary" id="t_btn_register" onclick="completeRegistration()">အကောင့်ဖွင့်ပြီး ဝင်မည်</button>
      <div id="authMsg" style="margin-top:10px; font-size:13px; font-weight:600; text-align:center;"></div>
    </div>
  </div>

  <div id="mainApp">
    <div class="app-header">
      <div class="header-top">
        <div class="brand logo-wrap">
          <img src="/static/logo.png" alt="SwiftGo" class="logo-img"
               onerror="this.style.display='none'; document.getElementById('hdrFb').style.display='grid';" />
          <div id="hdrFb" class="logo-fallback" style="display:none;">S</div>
          <div>
            <h1>SwiftGo</h1>
            <small id="userLabel"></small>
          </div>
        </div>
        <div class="header-actions">
          <div class="lang-row">
            <button type="button" class="lang-btn active" id="appLangMy" onclick="setLang('my')">မြန်မာ</button>
            <button type="button" class="lang-btn" id="appLangEn" onclick="setLang('en')">EN</button>
          </div>
          <button type="button" class="pill-btn" onclick="toggleDarkMode()">Dark</button>
          <button type="button" class="pill-btn active" id="btnCustomer" onclick="setMode('customer')">Customer</button>
          <button type="button" class="pill-btn" id="btnDriver" onclick="setMode('driver')">Driver</button>
          <button type="button" class="pill-btn" id="btnAdmin" onclick="openAdminLogin()">Admin</button>
          <button type="button" class="pill-btn non-admin-only" style="background:#dc2626; border-color:#dc2626;" onclick="triggerSos()">SOS</button>
          <button type="button" class="pill-btn" id="t_btn_logout" onclick="logout()">Logout</button>
        </div>
      </div>
    </div>

    <div class="container">
      <div class="non-admin-only">
        <div class="card">
          <div class="rewards-bar" id="rewardsBar">
            <div>Referral Code: <strong id="myRefCode">-</strong></div>
            <div>Points: <strong id="myPoints">0</strong> pts</div>
            <button type="button" class="btn-sm btn-accept" id="redeemBtn" onclick="redeemPoints()">Redeem 100 pts (-1,000 MMK)</button>
          </div>

          <h3 id="t_sec_service">ဝန်ဆောင်မှု ရွေးချယ်ပါ</h3>
          <div class="service-grid">
            {% for s in services %}
            <button type="button" class="svc-tile {% if loop.first %}active{% endif %}"
                    data-id="{{ s.id }}" data-category="{{ s.category }}"
                    data-title="{{ s.title }}"
                    data-base="{{ s.base_fare }}" data-km="{{ s.per_km }}">
              <div class="svc-icon" style="background:{{ s.badge_bg }};">{{ s.svg | safe }}</div>
              {% if s.show_label %}
              <strong>{{ s.name }}</strong>
              {% endif %}
            </button>
            {% endfor %}
          </div>

          <label id="t_lbl_name">အမည်</label>
          <input id="customer_name" />

          <label id="t_lbl_phone">ဖုန်းနံပါတ်</label>
          <input id="phone" />

          <div class="flow-panel" id="taxiPanel">
            <div class="flow-title" id="t_taxi_panel">TAXI / တက္ကစီ ခရီးစဉ်</div>
            <label id="t_lbl_taxi_pickup">စတင်ထွက်ခွာမည့်နေရာ (Pickup)</label>
            <input id="taxi_pickup" />
            <label id="t_lbl_taxi_dropoff">သွားမည့်နေရာ (Dropoff)</label>
            <input id="taxi_dropoff" />
            <div class="saved-loc-row">
              <button type="button" class="quick-chip" onclick="useSavedLoc('home')">Home</button>
              <button type="button" class="quick-chip" onclick="useSavedLoc('work')">Work</button>
              <button type="button" class="quick-chip" onclick="saveCurrentLoc('home')">Save Home</button>
              <button type="button" class="quick-chip" onclick="saveCurrentLoc('work')">Save Work</button>
            </div>
            <label id="t_lbl_taxi_note">မှတ်ချက်</label>
            <input id="taxi_note" />
          </div>

          <div class="flow-panel" id="deliveryPanel" style="display:none;">
            <div class="flow-title" id="deliveryHeading">Delivery</div>
            <label id="t_lbl_deliv_pickup">ပစ္စည်းထွက်ခွာမည့်နေရာ (Pickup)</label>
            <input id="deliv_pickup" />
            <label id="t_lbl_deliv_dropoff">ပစ္စည်းပို့ဆောင်မည့်နေရာ (Dropoff)</label>
            <input id="deliv_dropoff" />
            <label id="t_lbl_deliv_note">ပစ္စည်းအသေးစိတ်</label>
            <textarea id="deliv_note" rows="2"></textarea>
          </div>

          <div class="flow-panel">
            <div class="flow-title" id="t_pay_panel">ကိုယ်ပိုင် Payment / Bank (Auto)</div>
            <div class="pay-logo-strip" id="payLogoStrip"></div>
            <div class="wallet-grid">
              <div>
                <div class="lbl-with-logo"><span class="pay-dot" style="background:#0056d2;">K</span><span>KPay</span></div>
                <input id="userKpay" onchange="saveUserPayments()" />
              </div>
              <div>
                <div class="lbl-with-logo"><span class="pay-dot" style="background:#ffd400;color:#111;">W</span><span>WavePay</span></div>
                <input id="userWavepay" onchange="saveUserPayments()" />
              </div>
              <div>
                <div class="lbl-with-logo"><span class="pay-dot" style="background:#d32f2f;">A</span><span>AYA / CB Pay</span></div>
                <input id="userOtherPay" onchange="saveUserPayments()" />
              </div>
              <div>
                <div class="lbl-with-logo"><span class="pay-dot" style="background:#008c3e;">B</span><span id="t_lbl_user_bank">ဘဏ်အကောင့်</span></div>
                <input id="userBank" onchange="saveUserPayments()" />
              </div>
            </div>
            <label id="t_lbl_pay_method">ငွေပေးချေမှုနည်းလမ်း</label>
            <select id="payment" onchange="updatePaymentNote()">
              {% for ch in payment_channels %}
              <option value="{{ ch }}">{{ ch }}</option>
              {% endfor %}
            </select>
            <label id="t_lbl_promo">Promo Code (SWIFT10 / GO500 / REWARD1000)</label>
            <input id="promoCode" oninput="recalcFare()" />
            <div class="pay-info" id="payNote"></div>
          </div>

          <div class="fare-box">
            <div>
              <div><span id="t_dist_lbl">အကွာအဝေး</span>: <strong id="distText">3.50 km</strong></div>
              <small id="t_map_hint" style="color:var(--muted);">Map Marker နှစ်ခုကို ရွှေ့ကြည့်နိုင်ပါသည်</small>
            </div>
            <div style="text-align:right;">
              <div id="t_fare_lbl" style="font-size:11px; color:var(--muted);">ကျသင့်ငွေ (Auto)</div>
              <strong id="fareText">5,800 MMK</strong>
            </div>
          </div>

          <div class="driver-box driver-only">
            <div class="row"><span id="t_drv_total_lbl">စုစုပေါင်း</span><strong id="drvTotal">0 MMK</strong></div>
            <div class="row cut"><span id="t_drv_cut_lbl">Admin ({{ commission_pct }}%)</span><span id="drvCut">- 0 MMK</span></div>
            <div class="row net"><span id="t_drv_net_lbl">Driver ရငွေ</span><span id="drvNet">0 MMK</span></div>
          </div>

          <button type="button" class="btn-primary" id="submitBtn" onclick="submitOrder()">TAXI ခေါ်မည်</button>
          <div id="msg" style="margin-top:8px; font-size:12px; font-weight:700; text-align:center;"></div>

          <div class="live-banner" id="liveBanner">
            <div id="liveStatusText"></div>
            <div class="live-sub" id="liveLocText"></div>
          </div>

          <div class="assigned-driver-card" id="assignedDriverCard">
            <div class="drv-top">
              <img id="assignedDrvImg" class="drv-avatar" alt="Driver" style="display:none;" />
              <div id="assignedDrvFb" class="drv-avatar-fb">DRV</div>
              <div>
                <strong id="assignedDrvName" style="font-size:15px;"></strong>
                <div class="drv-meta-line" id="assignedDrvCarType"></div>
                <div class="drv-plate-pill" id="assignedDrvPlate"></div>
              </div>
            </div>

            <div class="quick-chat-row">
              <button type="button" class="quick-chip" onclick="sendQuickMsg('အိမ်ရှေ့ရောက်နေပါပြီ။')">အိမ်ရှေ့ရောက်နေပါပြီ</button>
              <button type="button" class="quick-chip" onclick="sendQuickMsg('ခဏစောင့်ပေးပါ။')">ခဏစောင့်ပေးပါ</button>
              <button type="button" class="quick-chip" onclick="sendQuickMsg('ဘယ်နားမှာလဲခင်ဗျ။')">ဘယ်နားမှာလဲ</button>
            </div>
            <div class="chat-log" id="chatLog"></div>

            <div class="star-row">
              <span style="font-size:12px; font-weight:700;">Rate Driver:</span>
              <button type="button" class="quick-chip" onclick="rateDriver(5)">5 ⭐</button>
              <button type="button" class="quick-chip" onclick="rateDriver(4)">4 ⭐</button>
              <button type="button" class="quick-chip" onclick="rateDriver(3)">3 ⭐</button>
              <span id="ratingResult" style="font-size:12px; font-weight:800; color:var(--grab-dark);"></span>
            </div>
          </div>

          <div class="dispatch-box" id="dispatchBox" style="display:none;">
            <div class="flow-title" id="t_dispatch_title">အနီးအနား TAXI များ (Nearby Dispatch)</div>
            <div id="dispatchBody"></div>
          </div>
        </div>
      </div>

      <div class="non-admin-only">
        <div class="card">
          <h3 id="t_sec_map">မြေပုံ (ကားရောက်ရှိနေရာ Live ပြသမှု)</h3>
          <div id="map"></div>
        </div>

        <div class="card">
          <h3 id="t_sec_orders">အော်ဒါများ</h3>
          <div id="ordersBox">
            {% for o in orders %}
            <div class="order-item" id="order-{{ o.id }}">
              <strong>{{ o.id }}</strong> · <span class="badge {% if o.status in ['Accepted', 'Arrived', 'On the Way', 'Completed'] %}badge-ok{% endif %}">{{ o.status }}</span><br/>
              {{ o.service }} — {{ o.customer_name }}<br/>
              <span class="customer-only"><strong>{{ o.fare_mmk }} MMK</strong></span>
              <div class="driver-only" style="margin-top:4px; background:var(--panel); padding:6px 8px; border-radius:6px; border:1px solid var(--border);">
                <strong>{{ o.fare_mmk }} MMK</strong> |
                <span style="color:#ef4444;">Admin ({{ commission_pct }}%): -{{ o.commission_mmk }} MMK</span> |
                <span style="color:#008c3e; font-weight:700;">Net: {{ o.driver_payout_mmk }} MMK</span>
              </div>
              <small style="color:var(--muted);">{{ o.pickup }} ➡️ {{ o.dropoff }} · {{ o.payment_summary }}</small>
              <div style="margin-top:6px; display:flex; gap:6px; flex-wrap:wrap;">
                <button type="button" class="btn-sm btn-accept" onclick="setOrderStatus('{{ o.id }}', 'Arrived')">Arrived</button>
                <button type="button" class="btn-sm btn-accept" onclick="setOrderStatus('{{ o.id }}', 'On the Way')">On the Way</button>
                <button type="button" class="btn-sm btn-accept" onclick="setOrderStatus('{{ o.id }}', 'Completed')">Completed</button>
                <button type="button" class="btn-sm btn-next" onclick="setOrderStatus('{{ o.id }}', 'Cancelled')">Cancel</button>
              </div>
            </div>
            {% else %}
            <div id="t_no_orders" style="color:var(--muted); font-size:13px;">အော်ဒါ မရှိသေးပါ။</div>
            {% endfor %}
          </div>
        </div>
      </div>

      <div class="admin-only">
        <div class="card">
          <h3>Admin Dashboard (Admin Only)</h3>
          <div class="stats-grid">
            <div class="stat-box">
              <small>Total Orders</small>
              <strong>{{ orders | length }}</strong>
            </div>
            <div class="stat-box">
              <small>Admin Commission ({{ commission_pct }}%)</small>
              <strong>{{ total_commission }} MMK</strong>
            </div>
            <div class="stat-box">
              <small>Total Driver Payout</small>
              <strong>{{ total_driver_payout }} MMK</strong>
            </div>
          </div>

          <h4>All Orders</h4>
          {% for o in orders %}
          <div class="order-item" id="adm-order-{{ o.id }}">
            <strong>{{ o.id }}</strong> · <span class="badge {% if o.status in ['Accepted', 'Arrived', 'On the Way', 'Completed'] %}badge-ok{% endif %}">{{ o.status }}</span><br/>
            {{ o.service }} — {{ o.customer_name }} ({{ o.phone }})<br/>
            Fare: <strong>{{ o.fare_mmk }} MMK</strong> |
            Admin ({{ commission_pct }}%): <strong>{{ o.commission_mmk }} MMK</strong> |
            Driver Net: <strong>{{ o.driver_payout_mmk }} MMK</strong><br/>
            <small style="color:var(--muted);">{{ o.pickup }} ➡️ {{ o.dropoff }} · {{ o.payment_summary }}</small>
          </div>
          {% else %}
          <div style="color:var(--muted); font-size:13px;">No orders.</div>
          {% endfor %}

          <h4 style="margin-top:16px;">Registered Accounts ({{ users | length }})</h4>
          {% for u in users %}
          <div class="order-item">
            <strong>{{ u.name }}</strong> · <span class="badge">{{ u.role }}</span><br/>
            Phone: {{ u.phone }} · Ref: {{ u.ref_code or '-' }} · Points: {{ u.points or 0 }}{% if u.car_type %} · Car: {{ u.car_type }} ({{ u.car_plate }}){% endif %}
          </div>
          {% else %}
          <div style="color:var(--muted); font-size:13px;">No registered accounts yet.</div>
          {% endfor %}
        </div>
      </div>
    </div>
  </div>

  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script>
    const COMM_RATE = Number("{{ commission_pct }}") / 100;
    const COMM_PCT = Math.round(COMM_RATE * 100);
    const SERVER_ADMIN_PIN = "{{ admin_pin }}";

    const PAY_META = {
      "KPay": {
        pillBg: "#0056d2", pillFg: "#ffffff",
        svg: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none"><rect width="16" height="16" rx="3" fill="#0056d2"/><text x="8" y="11.5" text-anchor="middle" fill="#fff" font-size="9" font-weight="900">K</text></svg>`
      },
      "WavePay": {
        pillBg: "#ffd400", pillFg: "#111827",
        svg: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none"><circle cx="8" cy="8" r="7" fill="#0284c7"/><path d="M4.5 9.2C5.8 6.5 8.5 6 11.5 8" stroke="#ffd400" stroke-width="1.8" stroke-linecap="round"/></svg>`
      },
      "AYA Pay": {
        pillBg: "#d32f2f", pillFg: "#ffffff",
        svg: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M3 13L8 3L13 13H10.5L8 8L5.5 13H3Z" fill="#d32f2f"/></svg>`
      },
      "CB Pay": {
        pillBg: "#1565c0", pillFg: "#ffffff",
        svg: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M2.5 11C4.5 6.5 11.5 6.5 13.5 11" stroke="#facc15" stroke-width="2"/><path d="M4.5 11.5C6 8.5 10 8.5 11.5 11.5" stroke="#1565c0" stroke-width="2"/></svg>`
      },
      "KBZ Bank": {
        pillBg: "#0047ab", pillFg: "#ffffff",
        svg: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M8 2.2L13.5 13H2.5L8 2.2Z" stroke="#0047ab" stroke-width="1.8" fill="none"/><path d="M8 6.2L10.6 11.5H5.4L8 6.2Z" fill="#d32f2f"/></svg>`
      },
      "AYA Bank": {
        pillBg: "#b71c1c", pillFg: "#ffffff",
        svg: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none"><circle cx="8" cy="8" r="6.5" fill="#b71c1c"/><path d="M4.5 11L8 4.8L11.5 11" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/></svg>`
      },
      "CB Bank": {
        pillBg: "#0d47a1", pillFg: "#ffffff",
        svg: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M2.5 11C4.5 6.5 11.5 6.5 13.5 11" stroke="#facc15" stroke-width="2"/><path d="M4.5 11.5C6 8.5 10 8.5 11.5 11.5" stroke="#0d47a1" stroke-width="2"/></svg>`
      },
      "Cash": {
        pillBg: "#008c3e", pillFg: "#ffffff",
        svg: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none"><rect x="1.5" y="4" width="13" height="8" rx="1.5" stroke="#008c3e" stroke-width="1.6"/><circle cx="8" cy="8" r="1.8" fill="#008c3e"/></svg>`
      }
    };

    function renderPayLogoBadge(ch) {
      const m = PAY_META[ch] || { pillBg: "#008c3e", pillFg: "#ffffff", svg: "" };
      return `<span class="pay-logo-badge" style="background:${m.pillBg};color:${m.pillFg};"><span class="pay-icon-box">${m.svg}</span><span>${ch}</span></span>`;
    }

    function initPayLogoStrip() {
      const strip = document.getElementById("payLogoStrip");
      if (!strip) return;
      strip.innerHTML = Object.keys(PAY_META).map(ch => renderPayLogoBadge(ch)).join("");
    }

    const I18N = {
      my: {
        auth_sub: "အကောင့်ဖွင့်ပြီး TAXI ခေါ်ယူနိုင်ပါသည်။",
        phone_auth: "ဖုန်းနံပါတ်",
        send_otp: "OTP Code ပို့မည်",
        otp_code: "OTP Code (6 digits)",
        verify_otp: "OTP အတည်ပြုမည်",
        email_auth: "Gmail လိပ်စာ",
        gmail_phone: "ဖုန်းနံပါတ်",
        reg_name: "အမည်",
        invite_code: "Referral Invite Code (Optional - Bonus Points)",
        drv_photo: "ယာဉ်မောင်းမျက်နှာပုံ (Driver Photo - မဖြစ်မနေထည့်ရန်)",
        car_type: "ကားအမျိုးအစား (Car Type)",
        car_plate: "ကားနံပါတ် (Car Plate)",
        reg_nrc: "မှတ်ပုံတင် (NRC / ID Card)",
        reg_addr: "နေရပ်လိပ်စာ",
        drv_pay_title: "Driver Payment / Bank ချိတ်ဆက်ရန်",
        drv_bank: "ဘဏ်အကောင့် (KBZ / AYA / CB)",
        register: "အကောင့်ဖွင့်ပြီး ဝင်မည်",
        logout: "ထွက်မည်",
        sec_service: "ဝန်ဆောင်မှု ရွေးချယ်ပါ",
        lbl_name: "အမည်",
        lbl_phone: "ဖုန်းနံပါတ်",
        taxi_panel: "TAXI / တက္ကစီ ခရီးစဉ်",
        taxi_pickup: "စတင်ထွက်ခွာမည့်နေရာ (Pickup)",
        taxi_dropoff: "သွားမည့်နေရာ (Dropoff)",
        taxi_note: "မှတ်ချက်",
        deliv_pickup: "ပစ္စည်းထွက်ခွာမည့်နေရာ (Pickup)",
        deliv_dropoff: "ပစ္စည်းပို့ဆောင်မည့်နေရာ (Dropoff)",
        deliv_note: "ပစ္စည်းအသေးစိတ်",
        pay_panel: "ကိုယ်ပိုင် Payment / Bank (Auto)",
        user_bank: "ဘဏ်အကောင့်",
        pay_method: "ငွေပေးချေမှုနည်းလမ်း",
        promo_lbl: "Promo Code (SWIFT10 / GO500 / REWARD1000)",
        dist_lbl: "အကွာအဝေး",
        map_hint: "Map Marker နှစ်ခုကို ရွှေ့ကြည့်နိုင်ပါသည်",
        fare_lbl: "ကျသင့်ငွေ (Auto)",
        drv_total_lbl: "စုစုပေါင်း",
        drv_cut_lbl: `Admin (${COMM_PCT}%)`,
        drv_net_lbl: "Driver ရငွေ",
        dispatch_title: "အနီးအနား TAXI များ (Nearby Dispatch)",
        sec_map: "မြေပုံ (ကားရောက်ရှိနေရာ Live ပြသမှု)",
        sec_orders: "အော်ဒါများ",
        no_orders: "အော်ဒါ မရှိသေးပါ။"
      },
      en: {
        auth_sub: "Create an account and request a TAXI.",
        phone_auth: "Phone Number",
        send_otp: "Send OTP Code",
        otp_code: "OTP Code (6 digits)",
        verify_otp: "Verify OTP",
        email_auth: "Gmail Address",
        gmail_phone: "Phone Number",
        reg_name: "Full Name",
        invite_code: "Referral Invite Code (Optional)",
        drv_photo: "Driver Face Photo (Required)",
        car_type: "Car Type",
        car_plate: "Car Plate",
        reg_nrc: "NRC / ID Card Number",
        reg_addr: "Address",
        drv_pay_title: "Driver Payment / Bank Accounts",
        drv_bank: "Bank Account (KBZ / AYA / CB)",
        register: "Create Account & Enter",
        logout: "Logout",
        sec_service: "Select Service",
        lbl_name: "Name",
        lbl_phone: "Phone",
        taxi_panel: "TAXI",
        taxi_pickup: "Pickup Location",
        taxi_dropoff: "Dropoff Location",
        taxi_note: "Note",
        deliv_pickup: "Pickup Location",
        deliv_dropoff: "Dropoff Location",
        deliv_note: "Item Details",
        pay_panel: "Payment / Bank (Auto)",
        user_bank: "Bank Account",
        pay_method: "Payment Method",
        promo_lbl: "Promo Code (SWIFT10 / GO500 / REWARD1000)",
        dist_lbl: "Distance",
        map_hint: "Drag both markers on the map to adjust distance",
        fare_lbl: "Fare (Auto)",
        drv_total_lbl: "Total",
        drv_cut_lbl: `Admin (${COMM_PCT}%)`,
        drv_net_lbl: "Driver Net",
        dispatch_title: "Nearby Dispatch",
        sec_map: "Map (Live Taxi Location)",
        sec_orders: "Orders",
        no_orders: "No orders yet."
      }
    };

    let currentLang = localStorage.getItem("swiftgo_lang") || "my";
    let regRole = "customer";
    let authMethod = "phone";
    let otpVerified = false;
    let photoBase64 = "";

    let selectedService = {
      id: "{{ services[0].id }}",
      category: "{{ services[0].category }}",
      title: "{{ services[0].title }}",
      base: Number("{{ services[0].base_fare }}"),
      perKm: Number("{{ services[0].per_km }}")
    };
    let currentKm = 3.5;
    let currentFare = 0;
    let map, pickupMarker, dropoffMarker, routeLine, taxiMarker, taxiApproachLine;
    let taxiSimTimer = null;
    let mapInitialized = false;

    function toggleDarkMode() {
      document.body.classList.toggle("dark-mode");
      localStorage.setItem("swiftgo_dark", document.body.classList.contains("dark-mode") ? "1" : "0");
    }

    if (localStorage.getItem("swiftgo_dark") === "1") {
      document.body.classList.add("dark-mode");
    }

    function setLang(lang) {
      currentLang = lang;
      localStorage.setItem("swiftgo_lang", lang);
      document.getElementById("authLangMy").classList.toggle("active", lang === "my");
      document.getElementById("authLangEn").classList.toggle("active", lang === "en");
      document.getElementById("appLangMy").classList.toggle("active", lang === "my");
      document.getElementById("appLangEn").classList.toggle("active", lang === "en");

      const t = I18N[lang];
      const mapIds = {
        t_auth_sub: "auth_sub", t_lbl_phone_auth: "phone_auth", t_btn_send_otp: "send_otp",
        t_lbl_otp_code: "otp_code", t_btn_verify_otp: "verify_otp", t_lbl_email_auth: "email_auth",
        t_lbl_gmail_phone: "gmail_phone", t_lbl_reg_name: "reg_name", t_lbl_invite_code: "invite_code",
        t_lbl_drv_photo: "drv_photo", t_lbl_car_type: "car_type", t_lbl_car_plate: "car_plate",
        t_lbl_reg_nrc: "reg_nrc", t_lbl_reg_addr: "reg_addr", t_drv_pay_title: "drv_pay_title",
        t_lbl_drv_bank: "drv_bank", t_btn_register: "register", t_btn_logout: "logout",
        t_sec_service: "sec_service", t_lbl_name: "lbl_name", t_lbl_phone: "lbl_phone",
        t_taxi_panel: "taxi_panel", t_lbl_taxi_pickup: "taxi_pickup", t_lbl_taxi_dropoff: "taxi_dropoff",
        t_lbl_taxi_note: "taxi_note", t_lbl_deliv_pickup: "deliv_pickup", t_lbl_deliv_dropoff: "deliv_dropoff",
        t_lbl_deliv_note: "deliv_note", t_pay_panel: "pay_panel", t_lbl_user_bank: "user_bank",
        t_lbl_pay_method: "pay_method", t_lbl_promo: "promo_lbl", t_dist_lbl: "dist_lbl",
        t_map_hint: "map_hint", t_fare_lbl: "fare_lbl", t_drv_total_lbl: "drv_total_lbl",
        t_drv_cut_lbl: "drv_cut_lbl", t_drv_net_lbl: "drv_net_lbl", t_dispatch_title: "dispatch_title",
        t_sec_map: "sec_map", t_sec_orders: "sec_orders"
      };
      for (const [elId, key] of Object.entries(mapIds)) {
        const el = document.getElementById(elId);
        if (el && t[key]) el.textContent = t[key];
      }
      const noOrd = document.getElementById("t_no_orders");
      if (noOrd) noOrd.textContent = t.no_orders;

      syncServicePanel();
      updatePaymentNote();
    }

    function setRegRole(role) {
      regRole = role;
      document.getElementById("roleCustomerBtn").classList.toggle("active", role === "customer");
      document.getElementById("roleDriverBtn").classList.toggle("active", role === "driver");
      document.getElementById("driverExtraFields").style.display = role === "driver" ? "block" : "none";
    }

    function switchAuthTab(tab) {
      authMethod = tab;
      document.getElementById("tabPhone").classList.toggle("active", tab === "phone");
      document.getElementById("tabGmail").classList.toggle("active", tab === "gmail");
      document.getElementById("phoneAuthBox").style.display = tab === "phone" ? "block" : "none";
      document.getElementById("gmailAuthBox").style.display = tab === "gmail" ? "block" : "none";
      document.getElementById("authMsg").textContent = "";
    }

    function showAuthMsg(text, isErr) {
      const el = document.getElementById("authMsg");
      el.style.color = isErr ? "#ef4444" : "#008c3e";
      el.textContent = text;
    }

    function handlePhotoUpload(ev) {
      const file = ev.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        photoBase64 = reader.result;
        const img = document.getElementById("regPhotoPreview");
        img.src = photoBase64;
        img.style.display = "block";
      };
      reader.readAsDataURL(file);
    }

    async function requestOtp() {
      const phone = document.getElementById("authPhone").value.trim();
      if (!phone) return showAuthMsg(currentLang === "en" ? "Enter phone number." : "ဖုန်းနံပါတ် ထည့်ပေးပါ။", true);
      const res = await fetch("/api/auth/send-otp", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone })
      });
      const data = await res.json();
      if (!data.ok) return showAuthMsg(data.error, true);
      const banner = document.getElementById("otpBanner");
      banner.style.display = "block";
      banner.textContent = `OTP Code: ${data.demo_otp}`;
      document.getElementById("otpVerifyArea").style.display = "block";
      showAuthMsg(currentLang === "en" ? "OTP sent." : "OTP ပို့ပြီးပါပြီ။", false);
    }

    async function verifyOtpCode() {
      const phone = document.getElementById("authPhone").value.trim();
      const otp = document.getElementById("authOtp").value.trim();
      const res = await fetch("/api/auth/check-otp", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone, otp })
      });
      const data = await res.json();
      if (!data.ok) return showAuthMsg(data.error, true);
      otpVerified = true;
      showAuthMsg(currentLang === "en" ? "OTP verified." : "OTP အတည်ပြုပြီးပါပြီ။", false);
    }

    async function completeRegistration() {
      const name = document.getElementById("regName").value.trim();
      const phone = authMethod === "phone"
        ? document.getElementById("authPhone").value.trim()
        : document.getElementById("authEmailPhone").value.trim();
      const email = authMethod === "gmail" ? document.getElementById("authEmail").value.trim() : "";
      const inviteCode = document.getElementById("regInviteCode").value.trim();

      if (authMethod === "phone" && !otpVerified) {
        return showAuthMsg(currentLang === "en" ? "Verify phone OTP first." : "ဖုန်း OTP အရင်အတည်ပြုပေးပါ။", true);
      }
      if (!name || !phone) {
        return showAuthMsg(currentLang === "en" ? "Name and phone are required." : "အမည်နှင့် ဖုန်းနံပါတ် ဖြည့်ပေးပါ။", true);
      }

      const carType = regRole === "driver" ? document.getElementById("regCarType").value.trim() : "";
      const carPlate = regRole === "driver" ? document.getElementById("regCarPlate").value.trim() : "";
      const nrc = regRole === "driver" ? document.getElementById("regNrc").value.trim() : "";
      const address = regRole === "driver" ? document.getElementById("regAddress").value.trim() : "";

      if (regRole === "driver") {
        if (!photoBase64) {
          return showAuthMsg(currentLang === "en" ? "Driver photo is required." : "ယာဉ်မောင်းမျက်နှာပုံ မဖြစ်မနေ ထည့်ပေးပါ။", true);
        }
        if (!carType || !carPlate) {
          return showAuthMsg(currentLang === "en" ? "Car type and car plate are required." : "ကားအမျိုးအစားနှင့် ကားနံပါတ် ဖြည့်ပေးပါ။", true);
        }
      }

      const payments = {
        KPay: document.getElementById("drvKpay").value.trim(),
        WavePay: document.getElementById("drvWavepay").value.trim(),
        "AYA Pay": document.getElementById("drvOtherPay").value.trim(),
        "CB Pay": document.getElementById("drvOtherPay").value.trim(),
        "KBZ Bank": document.getElementById("drvBank").value.trim(),
        "AYA Bank": document.getElementById("drvBank").value.trim(),
        "CB Bank": document.getElementById("drvBank").value.trim(),
        Cash: "Cash",
      };

      const res = await fetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          role: regRole, name, phone, email, nrc, address,
          invite_code: inviteCode,
          car_type: carType, car_plate: carPlate,
          photo_data: regRole === "driver" ? photoBase64 : "",
          payments
        })
      });
      const data = await res.json();
      if (!data.ok) return showAuthMsg(data.error, true);
      enterApp(data.user);
    }

    function refreshRewardsUI(user) {
      document.getElementById("myRefCode").textContent = user.ref_code || "SG-USER";
      document.getElementById("myPoints").textContent = String(user.points || 0);
    }

    function enterApp(user) {
      user.ref_code = user.ref_code || ("SG-" + (user.name || "USER").replace(/[^a-zA-Z0-9]/g, "").slice(0, 6).toUpperCase());
      user.points = typeof user.points === "number" ? user.points : 50;
      localStorage.setItem("swiftgo_user", JSON.stringify(user));

      document.getElementById("authGate").style.display = "none";
      document.getElementById("mainApp").style.display = "block";
      document.getElementById("userLabel").textContent = `${user.name} · ${(user.role || "customer").toUpperCase()}`;
      document.getElementById("customer_name").value = user.name || "";
      document.getElementById("phone").value = user.phone || "";
      refreshRewardsUI(user);
      initPayLogoStrip();

      const up = user.payments || {};
      document.getElementById("userKpay").value = up.KPay || "";
      document.getElementById("userWavepay").value = up.WavePay || "";
      document.getElementById("userOtherPay").value = up["AYA Pay"] || up["CB Pay"] || "";
      document.getElementById("userBank").value = up["KBZ Bank"] || up["AYA Bank"] || up["CB Bank"] || "";

      setMode(user.role === "driver" ? "driver" : "customer");
      if (!mapInitialized) {
        initMap();
        mapInitialized = true;
      } else {
        setTimeout(() => map.invalidateSize(), 150);
      }
      setLang(currentLang);
      recalcFare();
    }

    function redeemPoints() {
      const raw = localStorage.getItem("swiftgo_user");
      if (!raw) return;
      const user = JSON.parse(raw);
      const pts = Number(user.points || 0);
      if (pts < 100) {
        alert("100 Points လိုအပ်ပါသည်။");
        return;
      }
      user.points = pts - 100;
      localStorage.setItem("swiftgo_user", JSON.stringify(user));
      refreshRewardsUI(user);
      document.getElementById("promoCode").value = "REWARD1000";
      recalcFare();
    }

    function saveCurrentLoc(tag) {
      const loc = document.getElementById("taxi_dropoff").value.trim() || document.getElementById("taxi_pickup").value.trim();
      if (!loc) return alert("နေရာအမည် ထည့်ပေးပါ။");
      localStorage.setItem("swiftgo_loc_" + tag, loc);
      alert(`${tag.toUpperCase()} Saved: ${loc}`);
    }

    function useSavedLoc(tag) {
      const loc = localStorage.getItem("swiftgo_loc_" + tag);
      if (!loc) return alert(`${tag.toUpperCase()} မရှိသေးပါ။`);
      document.getElementById("taxi_dropoff").value = loc;
    }

    function sendQuickMsg(text) {
      document.getElementById("chatLog").textContent = `Sent: ${text}`;
    }

    function rateDriver(stars) {
      document.getElementById("ratingResult").textContent = `${stars} ⭐ Rated`;
    }

    function saveUserPayments() {
      const raw = localStorage.getItem("swiftgo_user");
      if (!raw) return;
      const user = JSON.parse(raw);
      const other = document.getElementById("userOtherPay").value.trim();
      const bank = document.getElementById("userBank").value.trim();
      user.payments = {
        KPay: document.getElementById("userKpay").value.trim(),
        WavePay: document.getElementById("userWavepay").value.trim(),
        "AYA Pay": other,
        "CB Pay": other,
        "KBZ Bank": bank,
        "AYA Bank": bank,
        "CB Bank": bank,
        Cash: "Cash",
      };
      localStorage.setItem("swiftgo_user", JSON.stringify(user));
      updatePaymentNote();
    }

    function logout() {
      localStorage.removeItem("swiftgo_user");
      if (taxiSimTimer) clearInterval(taxiSimTimer);
      document.body.classList.remove("admin-mode");
      document.getElementById("mainApp").style.display = "none";
      document.getElementById("authGate").style.display = "flex";
    }

    function openAdminLogin() {
      const pin = prompt("Admin PIN:");
      if (pin === null) return;
      if (pin.trim() !== SERVER_ADMIN_PIN) {
        alert("Invalid Admin PIN");
        return;
      }
      setMode("admin");
    }

    function setMode(mode) {
      const isAdmin = mode === "admin";
      document.body.classList.toggle("admin-mode", isAdmin);
      document.body.classList.toggle("driver-mode", mode === "driver");

      document.getElementById("btnAdmin").classList.toggle("active", isAdmin);
      document.getElementById("btnDriver").classList.toggle("active", mode === "driver");
      document.getElementById("btnCustomer").classList.toggle("active", mode === "customer");

      if (isAdmin) {
        document.getElementById("userLabel").textContent = "ADMIN PANEL (ADMIN ONLY)";
      } else {
        const raw = localStorage.getItem("swiftgo_user");
        if (raw) {
          const user = JSON.parse(raw);
          document.getElementById("userLabel").textContent = `${user.name} · ${(user.role || "customer").toUpperCase()}`;
        }
        if (map) setTimeout(() => map.invalidateSize(), 120);
      }
    }

    function syncServicePanel() {
      const isTaxi = selectedService.category === "taxi";
      document.getElementById("taxiPanel").style.display = isTaxi ? "block" : "none";
      document.getElementById("deliveryPanel").style.display = isTaxi ? "none" : "block";
      document.getElementById("deliveryHeading").textContent = selectedService.title;
      document.getElementById("submitBtn").textContent = currentLang === "en"
        ? (isTaxi ? "Request TAXI" : "Request Delivery")
        : (isTaxi ? "TAXI ခေါ်မည်" : "ပစ္စည်းပို့အော်ဒါတင်မည်");
    }

    function updatePaymentNote() {
      const ch = document.getElementById("payment").value;
      const raw = localStorage.getItem("swiftgo_user");
      const user = raw ? JSON.parse(raw) : {};
      const acc = (user.payments && user.payments[ch]) ? user.payments[ch] : "";
      const fareStr = currentFare.toLocaleString() + " MMK";
      document.getElementById("payNote").innerHTML =
        `${renderPayLogoBadge(ch)} <strong>${fareStr}</strong>` +
        (acc ? ` · <strong>${acc}</strong>` : "");
    }

    document.querySelectorAll(".svc-tile").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".svc-tile").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        selectedService = {
          id: btn.dataset.id,
          category: btn.dataset.category,
          title: btn.dataset.title,
          base: Number(btn.dataset.base),
          perKm: Number(btn.dataset.km)
        };
        syncServicePanel();
        recalcFare();
      });
    });

    function haversineKm(a, b) {
      const R = 6371;
      const dLat = (b.lat - a.lat) * Math.PI / 180;
      const dLng = (b.lng - a.lng) * Math.PI / 180;
      const s1 = Math.sin(dLat / 2) ** 2 +
        Math.cos(a.lat * Math.PI / 180) * Math.cos(b.lat * Math.PI / 180) *
        Math.sin(dLng / 2) ** 2;
      return R * 2 * Math.atan2(Math.sqrt(s1), Math.sqrt(1 - s1));
    }

    function initMap() {
      map = L.map("map", { attributionControl: false }).setView([16.825, 96.165], 12);
      L.control.attribution({ prefix: false }).addTo(map);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "OpenStreetMap"
      }).addTo(map);
      pickupMarker = L.marker([16.844, 96.182], { draggable: true }).addTo(map).bindPopup("Pickup").openPopup();
      dropoffMarker = L.marker([16.775, 96.159], { draggable: true }).addTo(map).bindPopup("Dropoff");
      routeLine = L.polyline([pickupMarker.getLatLng(), dropoffMarker.getLatLng()], {
        color: "#00b14f", weight: 4
      }).addTo(map);
      pickupMarker.on("drag", recalcFare);
      dropoffMarker.on("drag", recalcFare);
    }

    function showAssignedDriverCard(drv) {
      const card = document.getElementById("assignedDriverCard");
      const img = document.getElementById("assignedDrvImg");
      const fb = document.getElementById("assignedDrvFb");
      const nameEl = document.getElementById("assignedDrvName");
      const typeEl = document.getElementById("assignedDrvCarType");
      const plateEl = document.getElementById("assignedDrvPlate");

      card.style.display = "flex";
      const starTxt = drv.rating ? ` (${drv.rating} ⭐)` : "";
      nameEl.textContent = `ယာဉ်မောင်း: ${drv.name || "Driver"}${starTxt}`;
      typeEl.textContent = `ကားအမျိုးအစား: ${drv.car_type || "Standard TAXI"}`;
      plateEl.textContent = `ကားနံပါတ်: ${drv.car_plate || "YGN-0000"}`;

      if (drv.photo_data) {
        img.src = drv.photo_data;
        img.style.display = "block";
        fb.style.display = "none";
      } else {
        img.style.display = "none";
        fb.style.display = "grid";
        fb.textContent = (drv.name || "DR").slice(0, 2).toUpperCase();
      }
    }

    function startTaxiApproach(drv) {
      if (taxiSimTimer) clearInterval(taxiSimTimer);
      if (!map || !pickupMarker) return;

      showAssignedDriverCard(drv);

      const target = pickupMarker.getLatLng();
      let curLat = Number(drv.lat || (target.lat + 0.015));
      let curLng = Number(drv.lng || (target.lng + 0.015));

      const avatarHtml = drv.photo_data
        ? `<img src="${drv.photo_data}" style="width:26px;height:26px;border-radius:50%;object-fit:cover;border:2px solid #00b14f;" />`
        : `<span style="background:#008c3e;color:#fff;padding:2px 6px;border-radius:999px;font-size:10px;font-weight:800;">TAXI</span>`;

      const taxiIcon = L.divIcon({
        className: "",
        html: `<div style="display:inline-flex;align-items:center;gap:5px;background:#fef3c7;color:#111;border:2px solid #008c3e;border-radius:999px;padding:3px 8px;font-weight:800;font-size:11px;white-space:nowrap;box-shadow:0 4px 10px rgba(0,0,0,0.25);">${avatarHtml}<span>${drv.car_plate || "TAXI"}</span></div>`,
        iconSize: [96, 32],
        iconAnchor: [48, 16]
      });

      if (taxiMarker) map.removeLayer(taxiMarker);
      if (taxiApproachLine) map.removeLayer(taxiApproachLine);

      taxiMarker = L.marker([curLat, curLng], { icon: taxiIcon })
        .addTo(map)
        .bindPopup(`${drv.name} · ${drv.car_type || "TAXI"} (${drv.car_plate || ""})`)
        .openPopup();
      taxiApproachLine = L.polyline([[curLat, curLng], [target.lat, target.lng]], {
        color: "#00b14f", weight: 3, dashArray: "6,6"
      }).addTo(map);

      const banner = document.getElementById("liveBanner");
      const statusEl = document.getElementById("liveStatusText");
      const locEl = document.getElementById("liveLocText");
      banner.style.display = "block";

      taxiSimTimer = setInterval(() => {
        const dest = pickupMarker.getLatLng();
        const dLat = dest.lat - curLat;
        const dLng = dest.lng - curLng;
        const distDeg = Math.hypot(dLat, dLng);

        if (distDeg < 0.0004) {
          curLat = dest.lat;
          curLng = dest.lng;
          taxiMarker.setLatLng([curLat, curLng]);
          taxiApproachLine.setLatLngs([[curLat, curLng], [dest.lat, dest.lng]]);
          statusEl.textContent = `ကားရပါပြီ · ${drv.name} (${drv.car_plate || ""}) ကားရောက်နေပါပြီ။`;
          locEl.textContent = `GPS: ${curLat.toFixed(5)}, ${curLng.toFixed(5)} · 0.00 km`;
          clearInterval(taxiSimTimer);
          return;
        }

        curLat += dLat * 0.14;
        curLng += dLng * 0.14;
        taxiMarker.setLatLng([curLat, curLng]);
        taxiApproachLine.setLatLngs([[curLat, curLng], [dest.lat, dest.lng]]);
        const kmLeft = haversineKm({ lat: curLat, lng: curLng }, dest).toFixed(2);
        statusEl.textContent = `ကားရပါပြီ · ကားလာနေပါပြီ (${drv.name})`;
        locEl.textContent = `ကားရောက်ရှိနေရာ GPS: ${curLat.toFixed(5)}, ${curLng.toFixed(5)} · ကျန်အကွာအဝေး: ${kmLeft} km`;
      }, 900);
    }

    function applyPromo(rawFare) {
      const code = (document.getElementById("promoCode").value || "").trim().toUpperCase();
      if (code === "SWIFT10") return Math.max(1000, Math.round(rawFare * 0.90));
      if (code === "GO500" || code === "REWARD1000") return Math.max(1000, rawFare - (code === "REWARD1000" ? 1000 : 500));
      return rawFare;
    }

    function recalcFare() {
      if (!pickupMarker || !dropoffMarker) return;
      const p = pickupMarker.getLatLng();
      const d = dropoffMarker.getLatLng();
      routeLine.setLatLngs([p, d]);
      currentKm = Math.max(1.0, Number((haversineKm(p, d) * 1.25).toFixed(2)));
      const rawFare = Math.round(selectedService.base + (currentKm * selectedService.perKm));
      currentFare = applyPromo(rawFare);
      const comm = Math.round(currentFare * COMM_RATE);
      const driverPay = currentFare - comm;
      document.getElementById("distText").textContent = currentKm.toFixed(2) + " km";
      document.getElementById("fareText").textContent = currentFare.toLocaleString() + " MMK";
      document.getElementById("drvTotal").textContent = currentFare.toLocaleString() + " MMK";
      document.getElementById("drvCut").textContent = `- ${comm.toLocaleString()} MMK`;
      document.getElementById("drvNet").textContent = `${driverPay.toLocaleString()} MMK`;
      updatePaymentNote();
    }

    function renderDispatch(order) {
      const box = document.getElementById("dispatchBox");
      const body = document.getElementById("dispatchBody");
      box.style.display = "block";
      const list = order.nearby_drivers || [];
      const idx = order.dispatch_index || 0;
      const currentDrv = list[idx];

      if (order.status === "Accepted") {
        body.innerHTML = `<div>ကားရပါပြီ · ကားလာနေပါပြီ: <strong>${order.assigned_driver}</strong></div>`;
        return;
      }
      if (!currentDrv) {
        body.innerHTML = `<div>${currentLang === "en" ? "No more nearby taxis." : "အနီးအနား TAXI များ ကုန်သွားပါပြီ။"}</div>`;
        return;
      }
      body.innerHTML = `
        <div style="margin-bottom:8px;">
          (${idx + 1}/${list.length}) <strong>${currentDrv.name}</strong> (${currentDrv.car_type || "TAXI"} · ${currentDrv.car_plate || ""}) · ${currentDrv.dist_km} km
        </div>
        <div style="display:flex; gap:8px;">
          <button type="button" class="btn-sm btn-accept" onclick="dispatchAction('${order.id}', 'accept')">Accept</button>
          <button type="button" class="btn-sm btn-next" onclick="dispatchAction('${order.id}', 'next')">Next</button>
        </div>
      `;
    }

    async function dispatchAction(orderId, action) {
      const res = await fetch("/api/order/dispatch", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ order_id: orderId, action })
      });
      const data = await res.json();
      if (data.ok) {
        renderDispatch(data.order);
        if (data.order.status === "Accepted") {
          setOrderStatus(orderId, "Accepted", false);
          const list = data.order.nearby_drivers || [];
          const idx = data.order.dispatch_index || 0;
          const drv = list[idx] || {};
          startTaxiApproach(drv);
        }
      }
    }

    async function setOrderStatus(orderId, status, callApi = true) {
      if (callApi) {
        await fetch("/api/order/status", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ order_id: orderId, status })
        });
      }
      const el = document.getElementById("order-" + orderId);
      if (el) {
        const badge = el.querySelector(".badge");
        if (badge) {
          badge.textContent = status;
          badge.classList.toggle("badge-ok", ["Accepted", "Arrived", "On the Way", "Completed"].includes(status));
        }
      }
      if (status === "Completed") {
        const raw = localStorage.getItem("swiftgo_user");
        if (raw) {
          const user = JSON.parse(raw);
          user.points = Number(user.points || 0) + 25;
          localStorage.setItem("swiftgo_user", JSON.stringify(user));
          refreshRewardsUI(user);
        }
      }
    }

    async function triggerSos() {
      const pLat = pickupMarker ? pickupMarker.getLatLng().lat : 16.825;
      const pLng = pickupMarker ? pickupMarker.getLatLng().lng : 96.165;
      const raw = localStorage.getItem("swiftgo_user");
      const user = raw ? JSON.parse(raw) : {};
      await fetch("/api/sos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: user.name || "User", phone: user.phone || "", lat: pLat, lng: pLng })
      });
      alert(currentLang === "en" ? "SOS alert sent." : "SOS အရေးပေါ်သတိပေးချက် ပို့ပြီးပါပြီ။");
    }

    async function submitOrder() {
      const msgEl = document.getElementById("msg");
      const banner = document.getElementById("liveBanner");
      const statusEl = document.getElementById("liveStatusText");
      const locEl = document.getElementById("liveLocText");
      document.getElementById("assignedDriverCard").style.display = "none";

      const isTaxi = selectedService.category === "taxi";
      const pickup = isTaxi ? document.getElementById("taxi_pickup").value : document.getElementById("deliv_pickup").value;
      const dropoff = isTaxi ? document.getElementById("taxi_dropoff").value : document.getElementById("deliv_dropoff").value;
      const item_note = isTaxi ? document.getElementById("taxi_note").value : document.getElementById("deliv_note").value;
      const pLat = pickupMarker ? pickupMarker.getLatLng().lat : 16.844;
      const pLng = pickupMarker ? pickupMarker.getLatLng().lng : 96.182;

      const raw = localStorage.getItem("swiftgo_user");
      const user = raw ? JSON.parse(raw) : {};
      const ch = document.getElementById("payment").value;

      banner.style.display = "block";
      statusEl.textContent = "TAXI ခေါ်နေပါတယ်၊ ခဏစောင့်ပေးပါ။";
      locEl.textContent = `Pickup GPS: ${pLat.toFixed(5)}, ${pLng.toFixed(5)}`;

      const res = await fetch("/api/order", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          service_id: selectedService.id,
          customer_name: document.getElementById("customer_name").value,
          phone: document.getElementById("phone").value,
          pickup, dropoff, item_note,
          payment_channel: ch,
          user_payments: user.payments || {},
          promo_code: document.getElementById("promoCode").value,
          distance_km: currentKm,
          pickup_lat: pLat,
          pickup_lng: pLng
        })
      });
      const data = await res.json();
      if (!data.ok) {
        msgEl.style.color = "#ef4444";
        msgEl.textContent = data.error;
        return;
      }
      msgEl.style.color = "#008c3e";
      msgEl.textContent = `${data.order.id} · ${data.order.payment_summary} — ${data.order.fare_mmk.toLocaleString()} MMK`;
      renderDispatch(data.order);

      const box = document.getElementById("ordersBox");
      const div = document.createElement("div");
      div.className = "order-item";
      div.id = "order-" + data.order.id;
      div.innerHTML = `
        <strong>${data.order.id}</strong> · <span class="badge">${data.order.status}</span><br/>
        ${data.order.service} — ${data.order.customer_name}<br/>
        <span class="customer-only"><strong>${data.order.fare_mmk.toLocaleString()} MMK</strong></span>
        <div class="driver-only" style="margin-top:4px; background:var(--panel); padding:6px 8px; border-radius:6px; border:1px solid var(--border);">
          <strong>${data.order.fare_mmk.toLocaleString()} MMK</strong> |
          <span style="color:#ef4444;">Admin (${COMM_PCT}%): -${data.order.commission_mmk.toLocaleString()} MMK</span> |
          <span style="color:#008c3e; font-weight:700;">Net: ${data.order.driver_payout_mmk.toLocaleString()} MMK</span>
        </div>
        <small style="color:var(--muted);">${data.order.pickup} ➡️ ${data.order.dropoff} · ${data.order.payment_summary}</small>
        <div style="margin-top:6px; display:flex; gap:6px; flex-wrap:wrap;">
          <button type="button" class="btn-sm btn-accept" onclick="setOrderStatus('${data.order.id}', 'Arrived')">Arrived</button>
          <button type="button" class="btn-sm btn-accept" onclick="setOrderStatus('${data.order.id}', 'On the Way')">On the Way</button>
          <button type="button" class="btn-sm btn-accept" onclick="setOrderStatus('${data.order.id}', 'Completed')">Completed</button>
          <button type="button" class="btn-sm btn-next" onclick="setOrderStatus('${data.order.id}', 'Cancelled')">Cancel</button>
        </div>
      `;
      box.prepend(div);
    }

    initPayLogoStrip();
    setLang(currentLang);
    const savedUser = localStorage.getItem("swiftgo_user");
    if (savedUser) {
      try {
        enterApp(JSON.parse(savedUser));
      } catch (e) {
        localStorage.removeItem("swiftgo_user");
      }
    }
  </script>
</body>
</html>
"""


def load_json(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def haversine_py(lat1, lng1, lat2, lng2):
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng / 2) ** 2
    return round(r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def build_nearby_drivers(lat, lng, channel):
    users = load_json(USERS_FILE)
    custom_drivers = [u for u in users if u.get("role") == "driver"]
    pool = []
    seen_ids = set()
    for d in DEFAULT_DRIVERS + custom_drivers:
        did = d.get("id") or d.get("phone")
        if did in seen_ids:
            continue
        seen_ids.add(did)
        d_lat = float(d.get("lat", 16.825))
        d_lng = float(d.get("lng", 96.165))
        dist = haversine_py(lat, lng, d_lat, d_lng)
        acc = (d.get("payments") or {}).get(channel) or d.get("phone") or channel
        pool.append({
            "id": did,
            "name": d.get("name", "Driver"),
            "car_type": d.get("car_type") or "Standard TAXI",
            "car_plate": d.get("car_plate") or "YGN-0000",
            "rating": d.get("rating") or 4.8,
            "photo_data": d.get("photo_data") or "",
            "dist_km": dist,
            "lat": d_lat,
            "lng": d_lng,
            "payment_acc": acc,
        })
    pool.sort(key=lambda x: x["dist_km"])
    return pool[:5]


def send_telegram_alert(text):
    if not BOT_TOKEN or not ADMIN_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = urllib.parse.urlencode({"chat_id": ADMIN_CHAT_ID, "text": text}).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=payload, method="POST")
        urllib.request.urlopen(req, timeout=5)
    except Exception:
        pass


def calc_final_fare(base_fare, per_km, distance_km, promo_code):
    raw_fare = int(round(base_fare + (distance_km * per_km)))
    code = (promo_code or "").strip().upper()
    if code == "SWIFT10":
        return max(1000, int(round(raw_fare * 0.90)))
    if code == "GO500":
        return max(1000, raw_fare - 500)
    if code == "REWARD1000":
        return max(1000, raw_fare - 1000)
    return raw_fare


@app.route("/")
def index():
    orders = load_json(ORDERS_FILE)
    users = load_json(USERS_FILE)
    ordered_list = list(reversed(orders))
    total_commission = sum(int(o.get("commission_mmk") or 0) for o in orders)
    total_driver_payout = sum(int(o.get("driver_payout_mmk") or 0) for o in orders)
    return render_template_string(
        PAGE_TEMPLATE,
        services=SERVICES,
        payment_channels=PAYMENT_CHANNELS,
        orders=ordered_list[:20],
        users=list(reversed(users))[:20],
        total_commission=f"{total_commission:,}",
        total_driver_payout=f"{total_driver_payout:,}",
        admin_pin=ADMIN_PIN,
        commission_pct=int(COMMISSION_RATE * 100),
    )


@app.route("/api/auth/send-otp", methods=["POST"])
def send_otp():
    data = request.get_json(force=True) or {}
    phone = (data.get("phone") or "").strip()
    if len(phone) < 7:
        return jsonify({"ok": False, "error": "Invalid phone number."}), 400
    otp = str(random.randint(100000, 999999))
    OTP_STORE[phone] = otp
    return jsonify({"ok": True, "demo_otp": otp})


@app.route("/api/auth/check-otp", methods=["POST"])
def check_otp():
    data = request.get_json(force=True) or {}
    phone = (data.get("phone") or "").strip()
    otp = (data.get("otp") or "").strip()
    if OTP_STORE.get(phone) != otp:
        return jsonify({"ok": False, "error": "Invalid OTP."}), 400
    OTP_STORE.pop(phone, None)
    return jsonify({"ok": True})


@app.route("/api/auth/register", methods=["POST"])
def register_account():
    data = request.get_json(force=True) or {}
    role = "driver" if data.get("role") == "driver" else "customer"
    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    email = (data.get("email") or "").strip().lower()
    invite_code = (data.get("invite_code") or "").strip().upper()
    nrc = (data.get("nrc") or "").strip()
    address = (data.get("address") or "").strip()
    car_type = (data.get("car_type") or "").strip()
    car_plate = (data.get("car_plate") or "").strip()
    photo_data = data.get("photo_data") or ""
    payments = data.get("payments") or {}

    if not name or not phone:
        return jsonify({"ok": False, "error": "Name and phone are required."}), 400
    if role == "driver" and (not photo_data or not car_type or not car_plate):
        return jsonify({"ok": False, "error": "Driver photo, car type, and car plate are required."}), 400

    users = load_json(USERS_FILE)
    ref_code = f"SG-{random.randint(1000, 9999)}"
    points = 100 if invite_code else 50

    user = {
        "id": f"usr_{int(datetime.now().timestamp())}",
        "role": role,
        "name": name,
        "phone": phone,
        "email": email,
        "ref_code": ref_code,
        "invited_by": invite_code,
        "points": points,
        "nrc": nrc,
        "address": address,
        "car_type": car_type,
        "car_plate": car_plate,
        "photo_data": photo_data,
        "payments": payments,
        "lat": 16.825,
        "lng": 96.165,
    }
    users.append(user)
    save_json(USERS_FILE, users)
    return jsonify({"ok": True, "user": user})


@app.route("/api/order", methods=["POST"])
def create_order():
    data = request.get_json(force=True) or {}
    service_id = data.get("service_id", "taxi")
    service = next((s for s in SERVICES if s["id"] == service_id), SERVICES[0])
    customer_name = (data.get("customer_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    pickup = (data.get("pickup") or "").strip()
    dropoff = (data.get("dropoff") or "").strip()
    item_note = (data.get("item_note") or "").strip()
    channel = (data.get("payment_channel") or "KPay").strip()
    user_payments = data.get("user_payments") or {}
    promo_code = (data.get("promo_code") or "").strip()
    distance_km = float(data.get("distance_km") or 2.5)
    p_lat = float(data.get("pickup_lat") or 16.844)
    p_lng = float(data.get("pickup_lng") or 96.182)

    if not customer_name or not phone:
        return jsonify({"ok": False, "error": "Name and phone are required."}), 400

    fare = calc_final_fare(service["base_fare"], service["per_km"], distance_km, promo_code)
    commission_mmk = int(round(fare * COMMISSION_RATE))
    driver_payout_mmk = fare - commission_mmk
    nearby = build_nearby_drivers(p_lat, p_lng, channel)
    first_drv = nearby[0] if nearby else None

    user_acc = user_payments.get(channel) or ""
    drv_acc = first_drv["payment_acc"] if first_drv else ""
    payment_summary = f"{channel}" + (f" (User: {user_acc})" if user_acc else "") + (f" -> {drv_acc}" if drv_acc else "")

    order = {
        "id": f"SG-{int(datetime.now().timestamp())}",
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "service": service["title"],
        "customer_name": customer_name,
        "phone": phone,
        "pickup": pickup,
        "dropoff": dropoff,
        "item_note": item_note,
        "promo_code": promo_code.upper(),
        "distance_km": round(distance_km, 2),
        "fare_mmk": fare,
        "commission_mmk": commission_mmk,
        "driver_payout_mmk": driver_payout_mmk,
        "payment_channel": channel,
        "payment_summary": payment_summary,
        "nearby_drivers": nearby,
        "dispatch_index": 0,
        "assigned_driver": "",
        "status": "Searching Driver",
    }
    orders = load_json(ORDERS_FILE)
    orders.append(order)
    save_json(ORDERS_FILE, orders)

    tg_msg = (
        f"🆕 SwiftGo ({order['id']})\n"
        f"Service: {order['service']} ({order['distance_km']} km)\n"
        f"Customer: {order['customer_name']} ({order['phone']})\n"
        f"Route: {order['pickup']} ➡️ {order['dropoff']}\n"
        f"Note: {order['item_note'] or '-'}\n"
        f"Promo: {order['promo_code'] or '-'}\n"
        f"Payment: {order['payment_summary']}\n"
        f"Fare: {order['fare_mmk']:,} MMK\n"
        f"Commission ({int(COMMISSION_RATE * 100)}%): {order['commission_mmk']:,} MMK\n"
        f"Driver Net: {order['driver_payout_mmk']:,} MMK"
    )
    send_telegram_alert(tg_msg)
    return jsonify({"ok": True, "order": order})


@app.route("/api/order/dispatch", methods=["POST"])
def dispatch_order():
    data = request.get_json(force=True) or {}
    order_id = data.get("order_id")
    action = data.get("action")
    orders = load_json(ORDERS_FILE)
    target = next((o for o in orders if o.get("id") == order_id), None)
    if not target:
        return jsonify({"ok": False, "error": "Order not found"}), 404

    nearby = target.get("nearby_drivers") or []
    idx = int(target.get("dispatch_index") or 0)

    if action == "accept" and idx < len(nearby):
        target["status"] = "Accepted"
        target["assigned_driver"] = nearby[idx]["name"]
    elif action == "next":
        target["dispatch_index"] = idx + 1

    save_json(ORDERS_FILE, orders)
    return jsonify({"ok": True, "order": target})


@app.route("/api/order/status", methods=["POST"])
def update_order_status():
    data = request.get_json(force=True) or {}
    order_id = data.get("order_id")
    status = (data.get("status") or "").strip()
    orders = load_json(ORDERS_FILE)
    target = next((o for o in orders if o.get("id") == order_id), None)
    if not target:
        return jsonify({"ok": False, "error": "Order not found"}), 404
    target["status"] = status
    save_json(ORDERS_FILE, orders)
    send_telegram_alert(f"ℹ️ SwiftGo ({order_id}) Status -> {status}")
    return jsonify({"ok": True, "order": target})


@app.route("/api/sos", methods=["POST"])
def sos_alert():
    data = request.get_json(force=True) or {}
    name = data.get("name") or "User"
    phone = data.get("phone") or ""
    lat = data.get("lat")
    lng = data.get("lng")
    send_telegram_alert(f"🚨 SOS ALERT from {name} ({phone})\nLocation: {lat}, {lng}")
    return jsonify({"ok": True})


@app.route("/health")
def health():
    return "OK", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
