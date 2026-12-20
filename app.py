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
COMMISSION_RATE = 0.15

OTP_STORE = {}

SERVICES = [
    {"id": "ride", "name": "Ride", "title": "SwiftGo Ride", "category": "ride", "icon": "🚗", "label": "ကား / ဆိုင်ကယ် ခရီးစဉ်", "base_fare": 3000, "per_km": 800},
    {"id": "food", "name": "Food", "title": "SwiftGo Food", "category": "delivery", "icon": "🍔", "label": "စားသောက်ဆိုင် ပို့ဆောင်ရေး", "base_fare": 2500, "per_km": 600},
    {"id": "mart", "name": "Mart", "title": "SwiftGo Mart", "category": "delivery", "icon": "🛒", "label": "ကုန်ခြောက် / ဆေးဆိုင် ပို့ဆောင်ရေး", "base_fare": 2000, "per_km": 500},
    {"id": "express", "name": "Express", "title": "SwiftGo Express", "category": "delivery", "icon": "📦", "label": "ပါဆယ်ပို့ဆောင်ရေး", "base_fare": 2200, "per_km": 550},
]

PAYMENT_CHANNELS = ["KPay", "WavePay", "AYA Pay", "CB Pay", "KBZ Bank", "AYA Bank", "CB Bank", "Cash"]

DEFAULT_DRIVERS = [
    {
        "id": "drv_1",
        "role": "driver",
        "name": "Driver Alpha",
        "phone": "09880163068",
        "email": "driver1@swiftgo.app",
        "address": "Yangon",
        "nrc": "12/OKK(N)000001",
        "photo_data": "",
        "lat": 16.842,
        "lng": 96.178,
        "vehicle": "Car",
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
        "name": "Driver Beta",
        "phone": "09770001102",
        "email": "driver2@swiftgo.app",
        "address": "Yangon",
        "nrc": "12/TGG(N)000002",
        "photo_data": "",
        "lat": 16.828,
        "lng": 96.166,
        "vehicle": "Car",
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
        "name": "Driver Gamma",
        "phone": "09770001103",
        "email": "driver3@swiftgo.app",
        "address": "Yangon",
        "nrc": "12/SCL(N)000003",
        "photo_data": "",
        "lat": 16.805,
        "lng": 96.155,
        "vehicle": "Bike",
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
        "name": "Driver Delta",
        "phone": "09770001104",
        "email": "driver4@swiftgo.app",
        "address": "Yangon",
        "nrc": "12/MGD(N)000004",
        "photo_data": "",
        "lat": 16.782,
        "lng": 96.158,
        "vehicle": "Car",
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
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <style>
    :root {
      --grab: #00b14f;
      --grab-dark: #008c3e;
      --grab-soft: #e6f8ee;
      --bg: #f3f5f4;
      --card: #ffffff;
      --text: #1c1e1d;
      --muted: #67706b;
      --border: #e3e8e5;
    }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, BlinkMacSystemFont, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); }

    .logo-wrap { display: flex; align-items: center; gap: 10px; }
    .logo-img {
      width: 42px; height: 42px; border-radius: 10px;
      object-fit: cover; background: #fff; padding: 2px;
      box-shadow: 0 2px 6px rgba(0,0,0,0.08);
    }
    .logo-fallback {
      width: 42px; height: 42px; border-radius: 10px;
      background: #fff; color: var(--grab-dark);
      display: grid; place-items: center;
      font-weight: 900; font-size: 20px;
      box-shadow: 0 2px 6px rgba(0,0,0,0.08);
    }

    #authGate {
      min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px;
      background: linear-gradient(160deg, #00b14f 0%, #007d37 45%, #f3f5f4 45%);
    }
    .auth-card {
      width: 100%; max-width: 480px; background: #fff; border-radius: 22px; padding: 24px;
      box-shadow: 0 18px 40px rgba(0, 0, 0, 0.14);
    }
    .auth-card h2 { margin: 0; font-size: 22px; color: var(--grab-dark); }
    .auth-sub { margin: 6px 0 14px; color: var(--muted); font-size: 13px; }
    .role-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 12px; }
    .role-btn {
      padding: 10px; border-radius: 12px; border: 2px solid var(--border);
      background: #fff; font-weight: 700; font-size: 13px; cursor: pointer;
    }
    .role-btn.active { border-color: var(--grab); background: var(--grab-soft); color: var(--grab-dark); }
    .auth-tabs {
      display: grid; grid-template-columns: 1fr 1fr; gap: 6px;
      background: #f1f4f2; padding: 4px; border-radius: 12px; margin-bottom: 12px;
    }
    .auth-tab {
      border: none; background: transparent; padding: 9px; border-radius: 9px;
      font-weight: 700; font-size: 12px; color: var(--muted); cursor: pointer;
    }
    .auth-tab.active { background: #fff; color: var(--grab-dark); box-shadow: 0 2px 6px rgba(0,0,0,0.06); }
    .otp-banner {
      display: none; margin-top: 8px; background: #fff8e1; border: 1px dashed #f5b400;
      border-radius: 10px; padding: 8px; font-size: 12px; color: #7c5800; text-align: center; font-weight: 700;
    }
    .btn-primary {
      width: 100%; border: none; border-radius: 12px; background: var(--grab); color: #fff;
      padding: 12px; font-size: 14px; font-weight: 700; cursor: pointer; margin-top: 12px;
    }
    .btn-primary:hover { background: var(--grab-dark); }
    .btn-outline {
      width: 100%; border: 1.5px solid var(--border); border-radius: 12px; background: #fff; color: var(--text);
      padding: 10px; font-size: 13px; font-weight: 700; cursor: pointer; margin-top: 8px;
    }
    .btn-sm {
      padding: 6px 10px; border-radius: 8px; border: none; font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .btn-accept { background: var(--grab); color: #fff; }
    .btn-next { background: #eef2ef; color: var(--text); }

    #mainApp { display: none; }
    .app-header {
      background: linear-gradient(135deg, var(--grab), var(--grab-dark)); color: #fff;
      padding: 16px 20px 22px; border-bottom-left-radius: 22px; border-bottom-right-radius: 22px;
    }
    .header-top {
      max-width: 1140px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center;
      flex-wrap: wrap; gap: 10px;
    }
    .brand h1 { margin: 0; font-size: 20px; }
    .brand small { display: block; opacity: 0.9; font-size: 11px; }
    .header-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .pill-btn {
      border: 1px solid rgba(255,255,255,0.65); background: transparent; color: #fff;
      padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .pill-btn.active { background: #fff; color: var(--grab-dark); }

    .container {
      max-width: 1140px; margin: 16px auto 30px; padding: 0 16px;
      display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 18px;
    }
    @media (max-width: 880px) { .container { grid-template-columns: 1fr; } }

    .card {
      background: var(--card); border-radius: 18px; padding: 18px;
      border: 1px solid var(--border); box-shadow: 0 6px 20px rgba(0,0,0,0.04); margin-bottom: 16px;
    }
    .card h3 { margin: 0 0 12px; font-size: 15px; }

    .service-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 12px; }
    @media (max-width: 520px) { .service-grid { grid-template-columns: repeat(2, 1fr); } }
    .svc-tile {
      border: 2px solid transparent; background: #f6f8f7; border-radius: 16px;
      padding: 12px 8px; text-align: center; cursor: pointer; transition: 0.15s ease;
    }
    .svc-tile.active { background: var(--grab-soft); border-color: var(--grab); }
    .svc-icon {
      width: 44px; height: 44px; margin: 0 auto 6px; border-radius: 14px; background: #fff;
      display: grid; place-items: center; font-size: 22px; box-shadow: 0 3px 10px rgba(0,0,0,0.06);
    }
    .svc-tile strong { display: block; font-size: 13px; color: var(--text); }
    .svc-tile small { font-size: 10px; color: var(--muted); }

    .flow-panel {
      margin-top: 12px; padding: 14px; border-radius: 14px;
      border: 1.5px solid var(--border); background: #fafcfb;
    }
    .flow-title { font-size: 13px; font-weight: 800; color: var(--grab-dark); margin-bottom: 8px; }

    label { display: block; font-size: 12px; font-weight: 700; margin-top: 8px; margin-bottom: 4px; color: #313b35; }
    input, select, textarea {
      width: 100%; padding: 9px 12px; border: 1.5px solid var(--border);
      border-radius: 10px; font-size: 13px; background: #fff;
    }
    input:focus, select:focus, textarea:focus { outline: none; border-color: var(--grab); }
    #map { height: 280px; border-radius: 14px; border: 1px solid var(--border); }

    .pay-info {
      margin-top: 8px; background: #f4fbf6; border: 1px solid #ccefd8;
      border-radius: 10px; padding: 10px 12px; font-size: 12px;
    }
    .fare-box {
      background: var(--grab-soft); border: 1.5px solid #b5ebc9; border-radius: 14px;
      padding: 14px; margin-top: 14px; display: flex; justify-content: space-between; align-items: center; gap: 10px;
    }
    .fare-box strong { font-size: 20px; color: var(--grab-dark); }

    .driver-only { display: none; }
    body.driver-mode .driver-only { display: block; }
    body.driver-mode .customer-only { display: none; }
    .driver-box {
      margin-top: 10px; background: #f0f9ff; border: 1px solid #bae0fd;
      border-radius: 12px; padding: 12px; font-size: 13px;
    }
    .driver-box .row { display: flex; justify-content: space-between; padding: 4px 0; }
    .driver-box .cut { color: #c0392b; font-weight: 600; }
    .driver-box .net { border-top: 1px dashed #8cc5f2; margin-top: 6px; padding-top: 6px; color: var(--grab-dark); font-weight: 700; font-size: 14px; }

    .dispatch-box {
      margin-top: 12px; padding: 12px; border-radius: 12px;
      background: #fffbeb; border: 1px solid #fde68a; font-size: 12px;
    }
    .order-item { border-bottom: 1px solid #eef2ef; padding: 10px 0; font-size: 13px; }
    .order-item:last-child { border-bottom: none; }
    .badge { background: #fff3cd; color: #856404; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }
    .badge-ok { background: #dcfce7; color: #166534; }
    .wallet-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    @media (max-width: 520px) { .wallet-grid { grid-template-columns: 1fr; } }
    .preview-thumb { width: 56px; height: 56px; object-fit: cover; border-radius: 10px; border: 1px solid var(--border); margin-top: 6px; display: none; }
  </style>
</head>
<body>

  <div id="authGate">
    <div class="auth-card">
      <div class="logo-wrap">
        <img src="/static/logo.png" alt="SwiftGo" class="logo-img"
             onerror="this.style.display='none'; document.getElementById('authFb').style.display='grid';" />
        <div id="authFb" class="logo-fallback" style="display:none;">S</div>
        <h2>SwiftGo</h2>
      </div>
      <p class="auth-sub">အကောင့်ဖွင့်ရန် အမျိုးအစား (Customer / Driver) ရွေးချယ်ပြီး Form ဖြည့်ပါ။</p>

      <div class="role-row">
        <button type="button" class="role-btn active" id="roleCustomerBtn" onclick="setRegRole('customer')">Customer Account</button>
        <button type="button" class="role-btn" id="roleDriverBtn" onclick="setRegRole('driver')">Driver Account</button>
      </div>

      <div class="auth-tabs">
        <button type="button" class="auth-tab active" id="tabPhone" onclick="switchAuthTab('phone')">📱 ဖုန်းနံပါတ် + OTP</button>
        <button type="button" class="auth-tab" id="tabGmail" onclick="switchAuthTab('gmail')">✉️ Gmail ချိတ်ဆက်ရန်</button>
      </div>

      <div id="phoneAuthBox">
        <label>ဖုန်းနံပါတ်</label>
        <input id="authPhone" />
        <button type="button" class="btn-outline" onclick="requestOtp()">OTP Code ပို့မည်</button>
        <div class="otp-banner" id="otpBanner"></div>
        <div id="otpVerifyArea" style="display:none; margin-top:8px;">
          <label>ရရှိသော OTP Code (၆ လုံး)</label>
          <input id="authOtp" maxlength="6" />
          <button type="button" class="btn-outline" onclick="verifyOtpCode()">OTP အတည်ပြုမည်</button>
        </div>
      </div>

      <div id="gmailAuthBox" style="display:none;">
        <label>Gmail လိပ်စာ</label>
        <input id="authEmail" type="email" />
        <label>ဖုန်းနံပါတ် (ချိတ်ဆက်ရန်)</label>
        <input id="authEmailPhone" />
      </div>

      <label>အမည်</label>
      <input id="regName" />

      <label>မှတ်ပုံတင် (NRC / ID Card အမှတ်)</label>
      <input id="regNrc" />

      <label>နေရပ်လိပ်စာ</label>
      <input id="regAddress" />

      <label>ပုံ (Photo)</label>
      <input id="regPhotoFile" type="file" accept="image/*" onchange="handlePhotoUpload(event)" />
      <img id="regPhotoPreview" class="preview-thumb" alt="Preview" />

      <div id="driverExtraFields" style="display:none; margin-top:8px; padding:10px; border-radius:12px; background:#f6faf7; border:1px solid var(--border);">
        <div class="flow-title">Driver Payment / Bank ချိတ်ဆက်ရန်</div>
        <label>KPay</label><input id="drvKpay" />
        <label>WavePay</label><input id="drvWavepay" />
        <label>AYA Pay / CB Pay</label><input id="drvOtherPay" />
        <label>ဘဏ်အကောင့် (KBZ / AYA / CB)</label><input id="drvBank" />
      </div>

      <button type="button" class="btn-primary" onclick="completeRegistration()">အကောင့်ဖွင့်ပြီး ဝင်မည်</button>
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
          <button type="button" class="pill-btn active" id="btnCustomer" onclick="setMode('customer')">Customer View</button>
          <button type="button" class="pill-btn" id="btnDriver" onclick="setMode('driver')">Driver View</button>
          <button type="button" class="pill-btn" onclick="logout()">ထွက်မည်</button>
        </div>
      </div>
    </div>

    <div class="container">
      <div>
        <div class="card">
          <h3>ဝန်ဆောင်မှု သီးခြားရွေးချယ်ပါ</h3>
          <div class="service-grid">
            {% for s in services %}
            <button type="button" class="svc-tile {% if loop.first %}active{% endif %}"
                    data-id="{{ s.id }}" data-category="{{ s.category }}"
                    data-title="{{ s.title }}" data-label="{{ s.label }}"
                    data-base="{{ s.base_fare }}" data-km="{{ s.per_km }}">
              <div class="svc-icon">{{ s.icon }}</div>
              <strong>{{ s.name }}</strong>
              <small>{{ s.desc }}</small>
            </button>
            {% endfor %}
          </div>

          <label>အမည်</label>
          <input id="customer_name" />

          <label>ဖုန်းနံပါတ်</label>
          <input id="phone" />

          <div class="flow-panel" id="ridePanel">
            <div class="flow-title">🚗 Ride သီးသန့်</div>
            <label>စတင်ထွက်ခွာမည့်နေရာ (Pickup)</label>
            <input id="ride_pickup" />
            <label>သွားမည့်နေရာ (Dropoff)</label>
            <input id="ride_dropoff" />
            <label>မှတ်ချက်</label>
            <input id="ride_note" />
          </div>

          <div class="flow-panel" id="deliveryPanel" style="display:none;">
            <div class="flow-title" id="deliveryHeading">📦 Delivery သီးသန့်</div>
            <label>ပစ္စည်းထွက်ခွာမည့်နေရာ (Pickup)</label>
            <input id="deliv_pickup" />
            <label>ပစ္စည်းပို့ဆောင်မည့်နေရာ (Dropoff)</label>
            <input id="deliv_dropoff" />
            <label>ပို့ဆောင်မည့် ပစ္စည်းအသေးစိတ်</label>
            <textarea id="deliv_note" rows="2"></textarea>
          </div>

          <div class="flow-panel">
            <div class="flow-title">💳 ကိုယ်ပိုင် Payment / Bank ချိတ်ဆက်ရန် (စလစ်တင်စရာမလိုပါ)</div>
            <div class="wallet-grid">
              <div><label>KPay</label><input id="userKpay" onchange="saveUserPayments()" /></div>
              <div><label>WavePay</label><input id="userWavepay" onchange="saveUserPayments()" /></div>
              <div><label>AYA Pay / CB Pay</label><input id="userOtherPay" onchange="saveUserPayments()" /></div>
              <div><label>Bank Account</label><input id="userBank" onchange="saveUserPayments()" /></div>
            </div>
            <label>အသုံးပြုမည့် ငွေပေးချေမှုနည်းလမ်း (Auto)</label>
            <select id="payment" onchange="updatePaymentNote()">
              {% for ch in payment_channels %}
              <option value="{{ ch }}">{{ ch }}</option>
              {% endfor %}
            </select>
            <div class="pay-info" id="payNote"></div>
          </div>

          <div class="fare-box">
            <div>
              <div>အကွာအဝေး: <strong id="distText">3.50 km</strong></div>
              <small style="color:var(--muted);">Map Marker နှစ်ခုကို ရွှေ့နိုင်ပါသည်</small>
            </div>
            <div style="text-align:right;">
              <div style="font-size:11px; color:var(--muted);">ကျသင့်ငွေ (Auto)</div>
              <strong id="fareText">5,800 MMK</strong>
            </div>
          </div>

          <div class="driver-box driver-only">
            <div class="row"><span>စုစုပေါင်း:</span><strong id="drvTotal">0 MMK</strong></div>
            <div class="row cut"><span>Admin ကော်မရှင် ({{ commission_pct }}%):</span><span id="drvCut">- 0 MMK</span></div>
            <div class="row net"><span>Driver ရမည့်ငွေ:</span><span id="drvNet">0 MMK</span></div>
          </div>

          <button type="button" class="btn-primary" id="submitBtn" onclick="submitOrder()">အနီးအနား ကားခေါ်မည်</button>
          <div id="msg" style="margin-top:10px; font-size:13px; font-weight:600;"></div>

          <div class="dispatch-box" id="dispatchBox" style="display:none;">
            <div class="flow-title" id="dispatchTitle">Nearby Dispatch Queue</div>
            <div id="dispatchBody"></div>
          </div>
        </div>
      </div>

      <div>
        <div class="card">
          <h3>မြေပုံ (Leaflet + OpenStreetMap)</h3>
          <div id="map"></div>
        </div>

        <div class="card">
          <h3>လတ်တလော အော်ဒါများ</h3>
          <div id="ordersBox">
            {% for o in orders %}
            <div class="order-item">
              <strong>{{ o.id }}</strong> · <span class="badge {% if o.status == 'Accepted' %}badge-ok{% endif %}">{{ o.status }}</span><br/>
              {{ o.service }} — {{ o.customer_name }}<br/>
              <span class="customer-only">ကျသင့်ငွေ: <strong>{{ o.fare_mmk }} MMK</strong></span>
              <div class="driver-only" style="margin-top:4px; background:#f0f9ff; padding:6px 8px; border-radius:6px; border:1px solid #d0e8fc;">
                စုစုပေါင်း: <strong>{{ o.fare_mmk }} MMK</strong> |
                <span style="color:#c0392b;">Admin ({{ commission_pct }}%): -{{ o.commission_mmk }} MMK</span><br/>
                <span style="color:#008c3e; font-weight:700;">Driver ရငွေ: {{ o.driver_payout_mmk }} MMK</span>
              </div>
              <small style="color:var(--muted);">{{ o.pickup }} ➡️ {{ o.dropoff }} · {{ o.payment_summary }}</small>
            </div>
            {% else %}
            <div style="color:var(--muted); font-size:13px;">အော်ဒါ မရှိသေးပါ။</div>
            {% endfor %}
          </div>
        </div>
      </div>
    </div>
  </div>

  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script>
    const COMM_RATE = Number("{{ commission_pct }}") / 100;
    const COMM_PCT = Math.round(COMM_RATE * 100);
    const DRIVERS_POOL = {{ drivers_json | tojson }};

    let regRole = "customer";
    let authMethod = "phone";
    let otpVerified = false;
    let photoBase64 = "";
    let currentOrderId = null;

    let selectedService = {
      id: "{{ services[0].id }}",
      category: "{{ services[0].category }}",
      title: "{{ services[0].title }}",
      label: "{{ services[0].label }}",
      base: Number("{{ services[0].base_fare }}"),
      perKm: Number("{{ services[0].per_km }}")
    };
    let currentKm = 3.5;
    let currentFare = 0;
    let map, pickupMarker, dropoffMarker, routeLine;
    let mapInitialized = false;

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
      el.style.color = isErr ? "#c0392b" : "#008c3e";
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
      if (!phone) return showAuthMsg("ဖုန်းနံပါတ် ထည့်ပေးပါ။", true);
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
      showAuthMsg("OTP ပို့ပြီးပါပြီ။", false);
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
      showAuthMsg("OTP အတည်ပြုပြီးပါပြီ။", false);
    }

    async function completeRegistration() {
      const name = document.getElementById("regName").value.trim();
      const nrc = document.getElementById("regNrc").value.trim();
      const address = document.getElementById("regAddress").value.trim();
      const phone = authMethod === "phone"
        ? document.getElementById("authPhone").value.trim()
        : document.getElementById("authEmailPhone").value.trim();
      const email = authMethod === "gmail" ? document.getElementById("authEmail").value.trim() : "";

      if (authMethod === "phone" && !otpVerified) {
        return showAuthMsg("ဖုန်း OTP အရင်အတည်ပြုပေးပါ။", true);
      }
      if (!name || !phone || !nrc || !address) {
        return showAuthMsg("အမည်၊ ဖုန်း၊ မှတ်ပုံတင်နှင့် နေရပ်လိပ်စာ ပြည့်စုံစွာ ဖြည့်ပေးပါ။", true);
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
          photo_data: photoBase64, payments
        })
      });
      const data = await res.json();
      if (!data.ok) return showAuthMsg(data.error, true);
      enterApp(data.user);
    }

    function enterApp(user) {
      localStorage.setItem("swiftgo_user", JSON.stringify(user));
      document.getElementById("authGate").style.display = "none";
      document.getElementById("mainApp").style.display = "block";
      document.getElementById("userLabel").textContent =
        `${user.name} · ${(user.role || "customer").toUpperCase()} · NRC: ${user.nrc || "-"}`;
      document.getElementById("customer_name").value = user.name || "";
      document.getElementById("phone").value = user.phone || "";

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
      syncServicePanel();
      recalcFare();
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
      document.getElementById("mainApp").style.display = "none";
      document.getElementById("authGate").style.display = "flex";
    }

    function setMode(mode) {
      document.body.classList.toggle("driver-mode", mode === "driver");
      document.getElementById("btnDriver").classList.toggle("active", mode === "driver");
      document.getElementById("btnCustomer").classList.toggle("active", mode !== "driver");
    }

    function syncServicePanel() {
      const isRide = selectedService.category === "ride";
      document.getElementById("ridePanel").style.display = isRide ? "block" : "none";
      document.getElementById("deliveryPanel").style.display = isRide ? "none" : "block";
      document.getElementById("deliveryHeading").textContent = `${selectedService.title} — ${selectedService.label}`;
      document.getElementById("submitBtn").textContent = isRide ? "အနီးအနား ကားခေါ်မည်" : "အနီးအနား ပို့ဆောင်မည်";
    }

    function updatePaymentNote() {
      const ch = document.getElementById("payment").value;
      const raw = localStorage.getItem("swiftgo_user");
      const user = raw ? JSON.parse(raw) : {};
      const acc = (user.payments && user.payments[ch]) ? user.payments[ch] : "";
      const fareStr = currentFare.toLocaleString() + " MMK";
      document.getElementById("payNote").innerHTML =
        `<strong>${ch}</strong> · Auto ကျသင့်ငွေ: <strong>${fareStr}</strong>` +
        (acc ? ` · ချိတ်ထားသော အကောင့်: <strong>${acc}</strong>` : "");
    }

    document.querySelectorAll(".svc-tile").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".svc-tile").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        selectedService = {
          id: btn.dataset.id,
          category: btn.dataset.category,
          title: btn.dataset.title,
          label: btn.dataset.label,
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
      map = L.map("map").setView([16.825, 96.165], 12);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap"
      }).addTo(map);
      pickupMarker = L.marker([16.844, 96.182], { draggable: true }).addTo(map).bindPopup("Pickup").openPopup();
      dropoffMarker = L.marker([16.775, 96.159], { draggable: true }).addTo(map).bindPopup("Dropoff");
      routeLine = L.polyline([pickupMarker.getLatLng(), dropoffMarker.getLatLng()], {
        color: "#00b14f", weight: 4
      }).addTo(map);
      pickupMarker.on("drag", recalcFare);
      dropoffMarker.on("drag", recalcFare);
    }

    function recalcFare() {
      if (!pickupMarker || !dropoffMarker) return;
      const p = pickupMarker.getLatLng();
      const d = dropoffMarker.getLatLng();
      routeLine.setLatLngs([p, d]);
      currentKm = Math.max(1.0, Number((haversineKm(p, d) * 1.25).toFixed(2)));
      currentFare = Math.round(selectedService.base + (currentKm * selectedService.perKm));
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
        body.innerHTML = `<div>Accepted by: <strong>${order.assigned_driver}</strong></div>`;
        return;
      }
      if (!currentDrv) {
        body.innerHTML = `<div>အနီးအနား ကားများ အားလုံး ကျော်သွားပါပြီ။ ပြန်ခေါ်နိုင်ပါသည်။</div>`;
        return;
      }
      body.innerHTML = `
        <div style="margin-bottom:8px;">
          Offer (${idx + 1}/${list.length}): <strong>${currentDrv.name}</strong> (${currentDrv.dist_km} km) · ${currentDrv.payment_acc}
        </div>
        <div style="display:flex; gap:8px;">
          <button type="button" class="btn-sm btn-accept" onclick="dispatchAction('${order.id}', 'accept')">Accept</button>
          <button type="button" class="btn-sm btn-next" onclick="dispatchAction('${order.id}', 'next')">Next Driver</button>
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
      if (data.ok) renderDispatch(data.order);
    }

    async function submitOrder() {
      const msgEl = document.getElementById("msg");
      const isRide = selectedService.category === "ride";
      const pickup = isRide ? document.getElementById("ride_pickup").value : document.getElementById("deliv_pickup").value;
      const dropoff = isRide ? document.getElementById("ride_dropoff").value : document.getElementById("deliv_dropoff").value;
      const item_note = isRide ? document.getElementById("ride_note").value : document.getElementById("deliv_note").value;
      const pLat = pickupMarker ? pickupMarker.getLatLng().lat : 16.844;
      const pLng = pickupMarker ? pickupMarker.getLatLng().lng : 96.182;

      const raw = localStorage.getItem("swiftgo_user");
      const user = raw ? JSON.parse(raw) : {};
      const ch = document.getElementById("payment").value;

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
          distance_km: currentKm,
          pickup_lat: pLat,
          pickup_lng: pLng
        })
      });
      const data = await res.json();
      if (!data.ok) {
        msgEl.style.color = "#c0392b";
        msgEl.textContent = data.error;
        return;
      }
      currentOrderId = data.order.id;
      msgEl.style.color = "#008c3e";
      msgEl.textContent = `${data.order.id} · ${data.order.payment_summary} — ${data.order.fare_mmk.toLocaleString()} MMK`;
      renderDispatch(data.order);

      const box = document.getElementById("ordersBox");
      const div = document.createElement("div");
      div.className = "order-item";
      div.innerHTML = `
        <strong>${data.order.id}</strong> · <span class="badge">${data.order.status}</span><br/>
        ${data.order.service} — ${data.order.customer_name}<br/>
        <span class="customer-only">ကျသင့်ငွေ: <strong>${data.order.fare_mmk.toLocaleString()} MMK</strong></span>
        <div class="driver-only" style="margin-top:4px; background:#f0f9ff; padding:6px 8px; border-radius:6px; border:1px solid #d0e8fc;">
          စုစုပေါင်း: <strong>${data.order.fare_mmk.toLocaleString()} MMK</strong> |
          <span style="color:#c0392b;">Admin (${COMM_PCT}%): -${data.order.commission_mmk.toLocaleString()} MMK</span><br/>
          <span style="color:#008c3e; font-weight:700;">Driver ရငွေ: ${data.order.driver_payout_mmk.toLocaleString()} MMK</span>
        </div>
        <small style="color:var(--muted);">${data.order.pickup} ➡️ ${data.order.dropoff} · ${data.order.payment_summary}</small>
      `;
      box.prepend(div);
    }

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
            "dist_km": dist,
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


@app.route("/")
def index():
    orders = load_json(ORDERS_FILE)
    users = load_json(USERS_FILE)
    custom_drivers = [u for u in users if u.get("role") == "driver"]
    return render_template_string(
        PAGE_TEMPLATE,
        services=SERVICES,
        payment_channels=PAYMENT_CHANNELS,
        drivers_json=DEFAULT_DRIVERS + custom_drivers,
        orders=list(reversed(orders[-10:])),
        commission_pct=int(COMMISSION_RATE * 100),
    )


@app.route("/api/auth/send-otp", methods=["POST"])
def send_otp():
    data = request.get_json(force=True) or {}
    phone = (data.get("phone") or "").strip()
    if len(phone) < 7:
        return jsonify({"ok": False, "error": "ဖုန်းနံပါတ် ထည့်ပေးပါ။"}), 400
    otp = str(random.randint(100000, 999999))
    OTP_STORE[phone] = otp
    return jsonify({"ok": True, "demo_otp": otp})


@app.route("/api/auth/check-otp", methods=["POST"])
def check_otp():
    data = request.get_json(force=True) or {}
    phone = (data.get("phone") or "").strip()
    otp = (data.get("otp") or "").strip()
    if OTP_STORE.get(phone) != otp:
        return jsonify({"ok": False, "error": "OTP မမှန်ပါ။"}), 400
    OTP_STORE.pop(phone, None)
    return jsonify({"ok": True})


@app.route("/api/auth/register", methods=["POST"])
def register_account():
    data = request.get_json(force=True) or {}
    role = "driver" if data.get("role") == "driver" else "customer"
    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    email = (data.get("email") or "").strip().lower()
    nrc = (data.get("nrc") or "").strip()
    address = (data.get("address") or "").strip()
    photo_data = data.get("photo_data") or ""
    payments = data.get("payments") or {}

    if not name or not phone or not nrc or not address:
        return jsonify({"ok": False, "error": "အချက်အလက် ပြည့်စုံစွာ ဖြည့်ပေးပါ။"}), 400

    users = load_json(USERS_FILE)
    user = {
        "id": f"usr_{int(datetime.now().timestamp())}",
        "role": role,
        "name": name,
        "phone": phone,
        "email": email,
        "nrc": nrc,
        "address": address,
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
    service_id = data.get("service_id", "ride")
    service = next((s for s in SERVICES if s["id"] == service_id), SERVICES[0])
    customer_name = (data.get("customer_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    pickup = (data.get("pickup") or "").strip()
    dropoff = (data.get("dropoff") or "").strip()
    item_note = (data.get("item_note") or "").strip()
    channel = (data.get("payment_channel") or "KPay").strip()
    user_payments = data.get("user_payments") or {}
    distance_km = float(data.get("distance_km") or 2.5)
    p_lat = float(data.get("pickup_lat") or 16.844)
    p_lng = float(data.get("pickup_lng") or 96.182)

    if not customer_name or not phone:
        return jsonify({"ok": False, "error": "အမည်နှင့် ဖုန်းနံပါတ် ထည့်ပေးပါ။"}), 400

    fare = int(round(service["base_fare"] + (distance_km * service["per_km"])))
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
        f"ဝန်ဆောင်မှု: {order['service']} ({order['distance_km']} km)\n"
        f"အမည်: {order['customer_name']} ({order['phone']})\n"
        f"လမ်းကြောင်း: {order['pickup']} ➡️ {order['dropoff']}\n"
        f"မှတ်ချက်: {order['item_note'] or '-'}\n"
        f"ငွေရှင်းပုံ: {order['payment_summary']}\n"
        f"ကျသင့်ငွေ: {order['fare_mmk']:,} MMK\n"
        f"ကော်မရှင် ({int(COMMISSION_RATE * 100)}%): {order['commission_mmk']:,} MMK\n"
        f"Driver ရငွေ: {order['driver_payout_mmk']:,} MMK"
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


@app.route("/health")
def health():
    return "OK", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
