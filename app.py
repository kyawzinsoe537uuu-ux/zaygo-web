import os
import json
import random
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

PAYMENT_OPTIONS = [
    {"value": "ငွေသား (နေရာရောက်မှပေး)", "label": "ငွေသား — နေရာရောက်မှပေးမည် (Auto)", "channel": "Cash", "driver_linked": False},
    {"value": "KPay (နေရာရောက်မှပေး)", "label": "KPay — နေရာရောက်မှပေးမည် (Auto)", "channel": "KPay", "driver_linked": False},
    {"value": "WavePay (နေရာရောက်မှပေး)", "label": "WavePay — နေရာရောက်မှပေးမည် (Auto)", "channel": "WavePay", "driver_linked": False},
    {"value": "KPay (Driver Linked)", "label": "KPay — ကားသမား Payment နှင့် ချိတ်ဆက်ပြီး", "channel": "KPay", "driver_linked": True},
    {"value": "WavePay (Driver Linked)", "label": "WavePay — ကားသမား Payment နှင့် ချိတ်ဆက်ပြီး", "channel": "WavePay", "driver_linked": True},
    {"value": "AYA Pay (Driver Linked)", "label": "AYA Pay — ကားသမား Payment နှင့် ချိတ်ဆက်ပြီး", "channel": "AYA Pay", "driver_linked": True},
    {"value": "CB Pay (Driver Linked)", "label": "CB Pay — ကားသမား Payment နှင့် ချိတ်ဆက်ပြီး", "channel": "CB Pay", "driver_linked": True},
    {"value": "KBZ Bank (Driver Linked)", "label": "KBZ Bank — ကားသမား ဘဏ်နှင့် ချိတ်ဆက်ပြီး", "channel": "KBZ Bank", "driver_linked": True},
    {"value": "AYA Bank (Driver Linked)", "label": "AYA Bank — ကားသမား ဘဏ်နှင့် ချိတ်ဆက်ပြီး", "channel": "AYA Bank", "driver_linked": True},
    {"value": "CB Bank (Driver Linked)", "label": "CB Bank — ကားသမား ဘဏ်နှင့် ချိတ်ဆက်ပြီး", "channel": "CB Bank", "driver_linked": True},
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

    .logo-img {
      width: 42px;
      height: 42px;
      border-radius: 10px;
      object-fit: cover;
      background: #fff;
      padding: 2px;
      box-shadow: 0 2px 6px rgba(0,0,0,0.08);
    }

    #authGate {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
      background: linear-gradient(160deg, #00b14f 0%, #007d37 52%, #f3f5f4 52%);
    }
    .auth-card {
      width: 100%;
      max-width: 420px;
      background: #fff;
      border-radius: 22px;
      padding: 28px 24px;
      box-shadow: 0 18px 40px rgba(0, 0, 0, 0.14);
    }
    .auth-logo { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
    .auth-logo h2 { margin: 0; font-size: 24px; color: var(--grab-dark); }
    .auth-sub { margin: 0 0 20px; color: var(--muted); font-size: 13px; }
    .auth-tabs {
      display: grid; grid-template-columns: 1fr 1fr; gap: 6px;
      background: #f1f4f2; padding: 4px; border-radius: 12px; margin-bottom: 16px;
    }
    .auth-tab {
      border: none; background: transparent; padding: 10px;
      border-radius: 9px; font-weight: 700; font-size: 13px;
      color: var(--muted); cursor: pointer;
    }
    .auth-tab.active { background: #fff; color: var(--grab-dark); box-shadow: 0 2px 6px rgba(0,0,0,0.06); }
    .otp-banner {
      display: none;
      margin-top: 10px;
      background: #fff8e1;
      border: 1px dashed #f5b400;
      border-radius: 10px;
      padding: 10px;
      font-size: 13px;
      color: #7c5800;
      text-align: center;
      font-weight: 700;
    }
    .btn-primary {
      width: 100%; border: none; border-radius: 12px;
      background: var(--grab); color: #fff;
      padding: 13px; font-size: 15px; font-weight: 700;
      cursor: pointer; margin-top: 12px;
    }
    .btn-primary:hover { background: var(--grab-dark); }
    .btn-outline {
      width: 100%; border: 1.5px solid var(--border); border-radius: 12px;
      background: #fff; color: var(--text);
      padding: 12px; font-size: 14px; font-weight: 700;
      cursor: pointer; margin-top: 10px;
    }

    #mainApp { display: none; }
    .app-header {
      background: linear-gradient(135deg, var(--grab), var(--grab-dark));
      color: #fff;
      padding: 16px 20px 26px;
      border-bottom-left-radius: 22px;
      border-bottom-right-radius: 22px;
    }
    .header-top {
      max-width: 1080px; margin: 0 auto;
      display: flex; justify-content: space-between; align-items: center;
      flex-wrap: wrap; gap: 10px;
    }
    .brand { display: flex; align-items: center; gap: 10px; }
    .brand h1 { margin: 0; font-size: 20px; }
    .brand small { display: block; opacity: 0.9; font-size: 11px; }
    .header-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .pill-btn {
      border: 1px solid rgba(255,255,255,0.65);
      background: transparent; color: #fff;
      padding: 6px 12px; border-radius: 999px;
      font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .pill-btn.active { background: #fff; color: var(--grab-dark); }

    .container {
      max-width: 1080px; margin: 16px auto 30px; padding: 0 16px;
      display: grid; grid-template-columns: 1.08fr 0.92fr; gap: 18px;
    }
    @media (max-width: 860px) { .container { grid-template-columns: 1fr; } }

    .card {
      background: var(--card);
      border-radius: 18px;
      padding: 18px;
      border: 1px solid var(--border);
      box-shadow: 0 6px 20px rgba(0,0,0,0.04);
      margin-bottom: 16px;
    }
    .card h3 { margin: 0 0 12px; font-size: 15px; }

    .service-grid {
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;
      margin-bottom: 12px;
    }
    @media (max-width: 520px) { .service-grid { grid-template-columns: repeat(2, 1fr); } }
    .svc-tile {
      border: 2px solid transparent;
      background: #f6f8f7;
      border-radius: 16px;
      padding: 12px 8px;
      text-align: center;
      cursor: pointer;
      transition: 0.15s ease;
    }
    .svc-tile.active {
      background: var(--grab-soft);
      border-color: var(--grab);
    }
    .svc-icon {
      width: 44px; height: 44px; margin: 0 auto 6px;
      border-radius: 14px; background: #fff;
      display: grid; place-items: center;
      font-size: 22px;
      box-shadow: 0 3px 10px rgba(0,0,0,0.06);
    }
    .svc-tile strong { display: block; font-size: 13px; color: var(--text); }
    .svc-tile small { font-size: 10px; color: var(--muted); }

    .flow-panel {
      margin-top: 12px;
      padding: 14px;
      border-radius: 14px;
      border: 1.5px solid var(--border);
      background: #fafcfb;
    }
    .flow-title {
      font-size: 13px;
      font-weight: 800;
      color: var(--grab-dark);
      margin-bottom: 8px;
    }

    label { display: block; font-size: 12px; font-weight: 700; margin-top: 10px; margin-bottom: 4px; color: #313b35; }
    input, select, textarea {
      width: 100%; padding: 10px 12px;
      border: 1.5px solid var(--border);
      border-radius: 10px; font-size: 14px; background: #fff;
    }
    input:focus, select:focus, textarea:focus { outline: none; border-color: var(--grab); }
    #map { height: 290px; border-radius: 14px; border: 1px solid var(--border); }

    .pay-info {
      margin-top: 8px;
      background: #f4fbf6;
      border: 1px solid #ccefd8;
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 12px;
    }
    .fare-box {
      background: var(--grab-soft);
      border: 1.5px solid #b5ebc9;
      border-radius: 14px;
      padding: 14px;
      margin-top: 14px;
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
    }
    .fare-box strong { font-size: 20px; color: var(--grab-dark); }

    .driver-only { display: none; }
    body.driver-mode .driver-only { display: block; }
    body.driver-mode .customer-only { display: none; }
    .driver-box {
      margin-top: 10px;
      background: #f0f9ff;
      border: 1px solid #bae0fd;
      border-radius: 12px;
      padding: 12px;
      font-size: 13px;
    }
    .driver-box .row { display: flex; justify-content: space-between; padding: 4px 0; }
    .driver-box .cut { color: #c0392b; font-weight: 600; }
    .driver-box .net { border-top: 1px dashed #8cc5f2; margin-top: 6px; padding-top: 6px; color: var(--grab-dark); font-weight: 700; font-size: 14px; }

    .order-item { border-bottom: 1px solid #eef2ef; padding: 10px 0; font-size: 13px; }
    .order-item:last-child { border-bottom: none; }
    .badge { background: #fff3cd; color: #856404; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }
  </style>
</head>
<body>

  <div id="authGate">
    <div class="auth-card">
      <div class="auth-logo">
        <img src="/static/logo.png" alt="SwiftGo" class="logo-img" />
        <h2>SwiftGo</h2>
      </div>
      <p class="auth-sub">အကောင့်ဖွင့်ပြီး ဖုန်း OTP (သို့) Gmail ဖြင့် ချိတ်ဆက်ဝင်ရောက်ပါ။</p>

      <div class="auth-tabs">
        <button type="button" class="auth-tab active" id="tabPhone" onclick="switchAuthTab('phone')">📱 ဖုန်းနံပါတ် + OTP</button>
        <button type="button" class="auth-tab" id="tabGmail" onclick="switchAuthTab('gmail')">✉️ Gmail ချိတ်ဆက်ရန်</button>
      </div>

      <div id="phoneAuthBox">
        <label>ဖုန်းနံပါတ်</label>
        <input id="authPhone" placeholder="09xxxxxxxxx" />
        <button type="button" class="btn-outline" onclick="requestOtp()">OTP Code ပို့မည်</button>
        <div class="otp-banner" id="otpBanner"></div>

        <div id="otpVerifyArea" style="display:none; margin-top:10px;">
          <label>ရရှိသော OTP Code (၆ လုံး)</label>
          <input id="authOtp" placeholder="123456" maxlength="6" />
          <label>သင့်နာမည်</label>
          <input id="authPhoneName" placeholder="Name" />
          <button type="button" class="btn-primary" onclick="verifyOtp()">Code အတည်ပြုပြီး အကောင့်ဝင်မည်</button>
        </div>
      </div>

      <div id="gmailAuthBox" style="display:none;">
        <label>Gmail လိပ်စာ</label>
        <input id="authEmail" type="email" placeholder="name@gmail.com" />
        <label>သင့်နာမည်</label>
        <input id="authEmailName" placeholder="Name" />
        <label>ဖုန်းနံပါတ် (ချိတ်ဆက်ထားလိုပါက)</label>
        <input id="authEmailPhone" placeholder="09xxxxxxxxx" />
        <button type="button" class="btn-primary" onclick="loginWithGmail()">Gmail ဖြင့် ချိတ်ဆက်ဝင်မည်</button>
      </div>

      <div id="authMsg" style="margin-top:10px; font-size:13px; font-weight:600; text-align:center;"></div>
    </div>
  </div>

  <div id="mainApp">
    <div class="app-header">
      <div class="header-top">
        <div class="brand">
          <img src="/static/logo.png" alt="SwiftGo" class="logo-img" />
          <div>
            <h1>SwiftGo</h1>
            <small id="userLabel">Welcome</small>
          </div>
        </div>
        <div class="header-actions">
          <button type="button" class="pill-btn active" id="btnCustomer" onclick="setMode('customer')">ခရီးသည်</button>
          <button type="button" class="pill-btn" id="btnDriver" onclick="setMode('driver')">ကားသမား</button>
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
            <div class="flow-title">🚗 ကား / ဆိုင်ကယ် ငှားရမ်း / ခရီးစဉ် သီးသန့်</div>
            <label>ခရီးစတင်မည့်နေရာ (Pickup)</label>
            <input id="ride_pickup" value="South Okkalapa, Yangon" />
            <label>သွားမည့်နေရာ (Dropoff)</label>
            <input id="ride_dropoff" value="Sule Pagoda, Yangon" />
            <label>ခရီးစဉ်မှတ်ချက်</label>
            <input id="ride_note" />
          </div>

          <div class="flow-panel" id="deliveryPanel" style="display:none;">
            <div class="flow-title" id="deliveryHeading">📦 ပစ္စည်းပို့ဆောင်ရေး သီးသန့်</div>
            <label>ပစ္စည်းစတင်ထွက်ခွာမည့်နေရာ (Pickup)</label>
            <input id="deliv_pickup" value="Thingangyun, Yangon" />
            <label>ပစ္စည်းပို့ဆောင်မည့်နေရာ (Dropoff)</label>
            <input id="deliv_dropoff" value="Sanchaung, Yangon" />
            <label>ပို့ဆောင်မည့် ပစ္စည်း / မှာယူမှုအသေးစိတ်</label>
            <textarea id="deliv_note" rows="2"></textarea>
          </div>

          <label>ငွေပေးချေမှုနည်းလမ်း (စလစ် / ဘောင်ချာ တင်စရာမလိုပါ)</label>
          <select id="payment" onchange="updatePaymentNote()">
            {% for p in payments %}
            <option value="{{ p.value }}" data-channel="{{ p.channel }}" data-linked="{{ '1' if p.driver_linked else '0' }}">{{ p.label }}</option>
            {% endfor %}
          </select>
          <div class="pay-info" id="payNote"></div>

          <div class="fare-box">
            <div>
              <div>ခန့်မှန်းအကွာအဝေး: <strong id="distText">3.50 km</strong></div>
              <small style="color:var(--muted);">မြေပုံပေါ်ရှိ Marker နှစ်ခုကို ရွှေ့ကြည့်နိုင်ပါသည်</small>
            </div>
            <div style="text-align:right;">
              <div style="font-size:11px; color:var(--muted);">ကျသင့်ငွေ (Auto Total)</div>
              <strong id="fareText">6,500 MMK</strong>
            </div>
          </div>

          <div class="driver-box driver-only">
            <div class="row"><span>ခရီးသည်ထံမှ ကောက်ယူရမည့်ငွေ:</span><strong id="drvTotal">0 MMK</strong></div>
            <div class="row cut"><span>Admin ဖြတ်ငွေ (ကော်မရှင် {{ commission_pct }}%):</span><span id="drvCut">- 0 MMK</span></div>
            <div class="row net"><span>သင် (ကားသမား) ရမည့် အသားတင်ငွေ:</span><span id="drvNet">0 MMK</span></div>
          </div>

          <button type="button" class="btn-primary" id="submitBtn" onclick="submitOrder()">ခရီးစဉ်တောင်းဆိုမည်</button>
          <div id="msg" style="margin-top:10px; font-size:13px; font-weight:600;"></div>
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
              <strong>{{ o.id }}</strong> · <span class="badge">{{ o.status }}</span><br/>
              {{ o.service }} — {{ o.customer_name }}<br/>
              <span class="customer-only">ကျသင့်ငွေ: <strong>{{ o.fare_mmk }} MMK</strong></span>
              <div class="driver-only" style="margin-top:4px; background:#f0f9ff; padding:6px 8px; border-radius:6px; border:1px solid #d0e8fc;">
                ကောက်ယူရန်: <strong>{{ o.fare_mmk }} MMK</strong> |
                <span style="color:#c0392b;">Admin ဖြတ် ({{ commission_pct }}%): -{{ o.commission_mmk }} MMK</span><br/>
                <span style="color:#008c3e; font-weight:700;">သင်ရမည့်ငွေ: {{ o.driver_payout_mmk }} MMK</span>
              </div>
              <small style="color:var(--muted);">{{ o.pickup }} ➡️ {{ o.dropoff }} ({{ o.payment }})</small>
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

    function switchAuthTab(tab) {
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
      banner.textContent = `Demo OTP Code: ${data.demo_otp} (${phone})`;
      document.getElementById("otpVerifyArea").style.display = "block";
      showAuthMsg("OTP Code ပို့ပြီးပါပြီ။", false);
    }

    async function verifyOtp() {
      const phone = document.getElementById("authPhone").value.trim();
      const otp = document.getElementById("authOtp").value.trim();
      const name = document.getElementById("authPhoneName").value.trim();
      const res = await fetch("/api/auth/verify-otp", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone, otp, name })
      });
      const data = await res.json();
      if (!data.ok) return showAuthMsg(data.error, true);
      enterApp(data.user);
    }

    async function loginWithGmail() {
      const email = document.getElementById("authEmail").value.trim();
      const name = document.getElementById("authEmailName").value.trim();
      const phone = document.getElementById("authEmailPhone").value.trim();
      if (!email) return showAuthMsg("Gmail လိပ်စာ ထည့်ပေးပါ။", true);
      const res = await fetch("/api/auth/gmail", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, name, phone })
      });
      const data = await res.json();
      if (!data.ok) return showAuthMsg(data.error, true);
      enterApp(data.user);
    }

    function enterApp(user) {
      localStorage.setItem("swiftgo_user", JSON.stringify(user));
      document.getElementById("authGate").style.display = "none";
      document.getElementById("mainApp").style.display = "block";
      const label = user.email ? `${user.name} (${user.email})` : `${user.name} (${user.phone})`;
      document.getElementById("userLabel").textContent = label;
      if (user.name) document.getElementById("customer_name").value = user.name;
      if (user.phone) document.getElementById("phone").value = user.phone;
      if (!mapInitialized) {
        initMap();
        mapInitialized = true;
      } else {
        setTimeout(() => map.invalidateSize(), 150);
      }
      syncServicePanel();
      recalcFare();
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
      document.getElementById("submitBtn").textContent = isRide ? "ခရီးစဉ်တောင်းဆိုမည်" : "ပစ္စည်းပို့အော်ဒါတင်မည်";
    }

    function updatePaymentNote() {
      const sel = document.getElementById("payment");
      const opt = sel.options[sel.selectedIndex];
      const channel = opt.dataset.channel || "";
      const linked = opt.dataset.linked === "1";
      const noteEl = document.getElementById("payNote");
      const fareStr = currentFare.toLocaleString() + " MMK";
      if (linked) {
        noteEl.innerHTML = `🔗 <strong>${channel} (ကားသမား Payment/ဘဏ် ချိတ်ဆက်ပြီး)</strong> — စလစ်ထည့်စရာမလိုဘဲ Auto ကျသင့်ငွေ <strong>${fareStr}</strong> ဖြင့် ${channel} သို့ ရှင်းနိုင်ပါသည်။`;
      } else {
        noteEl.innerHTML = `📍 <strong>${channel} (နေရာရောက်မှပေး)</strong> — ရောက်တဲ့နေရာမှာ ကျသင့်ငွေ <strong>${fareStr}</strong> ကို Auto ရှင်းရုံပါ။ စလစ်/ဖောင် ထည့်စရာမလိုပါ။`;
      }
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

    async function submitOrder() {
      const msgEl = document.getElementById("msg");
      const isRide = selectedService.category === "ride";
      const pickup = isRide
        ? document.getElementById("ride_pickup").value
        : document.getElementById("deliv_pickup").value;
      const dropoff = isRide
        ? document.getElementById("ride_dropoff").value
        : document.getElementById("deliv_dropoff").value;
      const item_note = isRide
        ? document.getElementById("ride_note").value
        : document.getElementById("deliv_note").value;

      const res = await fetch("/api/order", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          service_id: selectedService.id,
          customer_name: document.getElementById("customer_name").value,
          phone: document.getElementById("phone").value,
          pickup,
          dropoff,
          item_note,
          payment: document.getElementById("payment").value,
          distance_km: currentKm
        })
      });
      const data = await res.json();
      if (!data.ok) {
        msgEl.style.color = "#c0392b";
        msgEl.textContent = data.error;
        return;
      }
      msgEl.style.color = "#008c3e";
      msgEl.textContent = `အတည်ပြုပြီးပါပြီ (${data.order.id}) · ${data.order.payment} — ${data.order.fare_mmk.toLocaleString()} MMK`;
      const box = document.getElementById("ordersBox");
      const div = document.createElement("div");
      div.className = "order-item";
      div.innerHTML = `
        <strong>${data.order.id}</strong> · <span class="badge">${data.order.status}</span><br/>
        ${data.order.service} — ${data.order.customer_name}<br/>
        <span class="customer-only">ကျသင့်ငွေ: <strong>${data.order.fare_mmk.toLocaleString()} MMK</strong></span>
        <div class="driver-only" style="margin-top:4px; background:#f0f9ff; padding:6px 8px; border-radius:6px; border:1px solid #d0e8fc;">
          ကောက်ယူရန်: <strong>${data.order.fare_mmk.toLocaleString()} MMK</strong> |
          <span style="color:#c0392b;">Admin ဖြတ် (${COMM_PCT}%): -${data.order.commission_mmk.toLocaleString()} MMK</span><br/>
          <span style="color:#008c3e; font-weight:700;">သင်ရမည့်ငွေ: ${data.order.driver_payout_mmk.toLocaleString()} MMK</span>
        </div>
        <small style="color:var(--muted);">${data.order.pickup} ➡️ ${data.order.dropoff} (${data.order.payment})</small>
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
    return render_template_string(
        PAGE_TEMPLATE,
        services=SERVICES,
        payments=PAYMENT_OPTIONS,
        orders=list(reversed(orders[-10:])),
        commission_pct=int(COMMISSION_RATE * 100),
    )


@app.route("/api/auth/send-otp", methods=["POST"])
def send_otp():
    data = request.get_json(force=True) or {}
    phone = (data.get("phone") or "").strip()
    if len(phone) < 7:
        return jsonify({"ok": False, "error": "ဖုန်းနံပါတ် မှန်ကန်စွာ ထည့်ပေးပါ။"}), 400
    otp = str(random.randint(100000, 999999))
    OTP_STORE[phone] = otp
    return jsonify({"ok": True, "demo_otp": otp})


@app.route("/api/auth/verify-otp", methods=["POST"])
def verify_otp():
    data = request.get_json(force=True) or {}
    phone = (data.get("phone") or "").strip()
    otp = (data.get("otp") or "").strip()
    name = (data.get("name") or "SwiftGo User").strip()
    if OTP_STORE.get(phone) != otp:
        return jsonify({"ok": False, "error": "OTP Code မမှန်ပါ။ ပြန်စစ်ပေးပါ။"}), 400
    OTP_STORE.pop(phone, None)
    users = load_json(USERS_FILE)
    user = next((u for u in users if u.get("phone") == phone), None)
    if not user:
        user = {"name": name or "SwiftGo User", "phone": phone, "email": ""}
        users.append(user)
        save_json(USERS_FILE, users)
    return jsonify({"ok": True, "user": user})


@app.route("/api/auth/gmail", methods=["POST"])
def gmail_login():
    data = request.get_json(force=True) or {}
    email = (data.get("email") or "").strip().lower()
    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    if "@" not in email:
        return jsonify({"ok": False, "error": "Gmail လိပ်စာ မှန်ကန်စွာ ထည့်ပေးပါ။"}), 400
    users = load_json(USERS_FILE)
    user = next((u for u in users if u.get("email") == email), None)
    if not user:
        user = {"name": name or email.split("@")[0], "email": email, "phone": phone}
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
    payment = (data.get("payment") or "ငွေသား (နေရာရောက်မှပေး)").strip()
    distance_km = float(data.get("distance_km") or 2.5)

    if not customer_name or not phone:
        return jsonify({"ok": False, "error": "နာမည်နှင့် ဖုန်းနံပါတ် ထည့်ပေးပါ။"}), 400

    fare = int(round(service["base_fare"] + (distance_km * service["per_km"])))
    commission_mmk = int(round(fare * COMMISSION_RATE))
    driver_payout_mmk = fare - commission_mmk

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
        "payment": payment,
        "status": "Pending",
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
        f"ငွေရှင်းပုံ: {order['payment']}\n"
        f"ကျသင့်ငွေ: {order['fare_mmk']:,} MMK\n"
        f"ကော်မရှင် ({int(COMMISSION_RATE * 100)}%): {order['commission_mmk']:,} MMK\n"
        f"ဒရိုင်ဘာရငွေ: {order['driver_payout_mmk']:,} MMK"
    )
    send_telegram_alert(tg_msg)
    return jsonify({"ok": True, "order": order})


@app.route("/health")
def health():
    return "OK", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
