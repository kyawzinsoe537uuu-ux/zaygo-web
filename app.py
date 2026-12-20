<!DOCTYPE html>
<html lang="my">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ZayGo (ဈေးဂိုး) | Ride & Delivery</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <style>
    :root { --grab: #00B14F; --grab-dark: #008A3E; --bg: #f5f7f6; --card: #ffffff; --text: #18221c; }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); }
    header { background: var(--grab); color: #fff; padding: 14px 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
    header h1 { margin: 0; font-size: 20px; }
    .mode-switch { display: flex; gap: 8px; }
    .mode-btn { border: 1px solid rgba(255,255,255,0.6); background: transparent; color: #fff; padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 700; cursor: pointer; }
    .mode-btn.active { background: #fff; color: var(--grab-dark); }
    .container { max-width: 1080px; margin: 20px auto; padding: 0 16px; display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 20px; }
    @media (max-width: 820px) { .container { grid-template-columns: 1fr; } }
    .card { background: var(--card); border-radius: 14px; padding: 18px; box-shadow: 0 4px 16px rgba(0,0,0,0.06); margin-bottom: 16px; }
    .services { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 14px; }
    .svc-btn { border: 2px solid #e2e8e4; background: #fff; border-radius: 10px; padding: 10px; text-align: left; cursor: pointer; }
    .svc-btn.active { border-color: var(--grab); background: #eafaf0; }
    .svc-btn strong { display: block; font-size: 14px; color: var(--grab-dark); }
    .svc-btn span { font-size: 11px; color: #555; }
    label { display: block; font-size: 13px; font-weight: 600; margin-top: 10px; margin-bottom: 4px; }
    input, select, textarea { width: 100%; padding: 10px; border: 1px solid #d4dcd7; border-radius: 8px; font-size: 14px; }
    #map { height: 290px; border-radius: 12px; border: 1px solid #d4dcd7; }
    .fare-box { background: #eafaf0; border: 1px solid #b6eccb; border-radius: 10px; padding: 12px; margin-top: 12px; display: flex; justify-content: space-between; align-items: center; }
    .fare-box strong { font-size: 18px; color: var(--grab-dark); }
    .driver-only { display: none; }
    body.driver-mode .driver-only { display: block; }
    body.driver-mode .customer-only { display: none; }
    .driver-breakdown { margin-top: 10px; font-size: 13px; background: #f0f9ff; border: 1px solid #b6e0fe; border-radius: 10px; padding: 12px; }
    .driver-breakdown .row { display: flex; justify-content: space-between; padding: 4px 0; }
    .driver-breakdown .cut { color: #c0392b; font-weight: 600; }
    .driver-breakdown .net { border-top: 1px dashed #8cc5f2; margin-top: 6px; padding-top: 6px; color: #008A3E; font-weight: 700; font-size: 14px; }
    button.submit-btn { width: 100%; margin-top: 14px; padding: 12px; border: none; border-radius: 10px; background: var(--grab); color: #fff; font-size: 15px; font-weight: 700; cursor: pointer; }
    button.submit-btn:hover { background: var(--grab-dark); }
    .order-item { border-bottom: 1px solid #eef2ef; padding: 10px 0; font-size: 13px; }
    .badge { background: #fff3cd; color: #856404; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }
  </style>
</head>
<body>
  <header>
    <h1>🟢 ZayGo (ဈေးဂိုး)</h1>
    <div class="mode-switch">
      <button type="button" class="mode-btn active" id="btnCustomer" onclick="setMode('customer')">ခရီးသည် (Customer)</button>
      <button type="button" class="mode-btn" id="btnDriver" onclick="setMode('driver')">ကားသမား (Driver)</button>
    </div>
  </header>

  <div class="container">
    <div>
      <div class="card">
        <h3>၁။ ဝန်ဆောင်မှု ရွေးချယ်ပါ</h3>
        <div class="services" id="serviceList">
          {% for s in services %}
          <button type="button" class="svc-btn {% if loop.first %}active{% endif %}"
                  data-id="{{ s.id }}" data-base="{{ s.base_fare }}" data-km="{{ s.per_km }}">
            <strong>{{ s.name }}</strong>
            <span>{{ s.desc }}</span>
          </button>
          {% endfor %}
        </div>

        <label>အမည်</label>
        <input id="customer_name" placeholder="ဥပမာ - ကျော်ဇင်စိုး" />

        <label>ဖုန်းနံပါတ်</label>
        <input id="phone" placeholder="09xxxxxxxxx" />

        <label>စတင်ထွက်ခွာမည့်နေရာ (Pickup)</label>
        <input id="pickup" value="South Okkalapa, Yangon" />

        <label>ပို့ဆောင် / သွားမည့်နေရာ (Dropoff)</label>
        <input id="dropoff" value="Sule Pagoda, Yangon" />

        <label>မှာယူမည့် ပစ္စည်း / မှတ်ချက်</label>
        <textarea id="item_note" rows="2" placeholder="ဥပမာ - ထမင်းဘူး ၂ ဘူး / ပါဆယ်"></textarea>

        <label>ငွေပေးချေမှုနည်းလမ်း</label>
        <select id="payment">
          <option value="KPay (နေရာရောက်မှပေး)">KPay (နေရာရောက်မှပေး)</option>
          <option value="WavePay (နေရာရောက်မှပေး)">WavePay (နေရာရောက်မှပေး)</option>
          <option value="Cash (နေရာရောက်မှပေး)">Cash (နေရာရောက်မှပေး)</option>
          <option value="KPay (ကြိုလွှဲ - 09880163068)">KPay (ကြိုလွှဲ - 09880163068)</option>
        </select>

        <!-- ခရီးသည် ဘက်က မြင်ရမယ့် စုစုပေါင်းကျသင့်ငွေ -->
        <div class="fare-box">
          <div>
            <div>ခန့်မှန်းအကွာအဝေး: <strong id="distText">3.50 km</strong></div>
            <small style="color:#4b5c52;">မြေပုံပေါ်ရှိ Marker နှစ်ခုကို ရွှေ့ကြည့်နိုင်ပါသည်</small>
          </div>
          <div style="text-align:right;">
            <div style="font-size:11px; color:#4b5c52;">ကျသင့်ငွေ (Total)</div>
            <strong id="fareText">4,600 MMK</strong>
          </div>
        </div>

        <!-- ကားသမား ဘက်ကပဲ မြင်ရမယ့် စုစုပေါင်း / Admin ဖြတ်ငွေ / ကားသမား အသားတင်ရငွေ -->
        <div class="driver-breakdown driver-only">
          <div class="row">
            <span>ခရီးသည်ထံမှ ကောက်ယူရမည့်ငွေ:</span>
            <strong id="drvTotal">0 MMK</strong>
          </div>
          <div class="row cut">
            <span>Admin ဖြတ်ငွေ (ကော်မရှင် {{ commission_pct }}%):</span>
            <span id="drvCut">- 0 MMK</span>
          </div>
          <div class="row net">
            <span>သင် (ကားသမား) ရမည့် အသားတင်ငွေ:</span>
            <span id="drvNet">0 MMK</span>
          </div>
        </div>

        <button class="submit-btn" id="orderBtn" onclick="submitOrder()">အော်ဒါတင်မည်</button>
        <div id="msg" style="margin-top:10px; font-size:13px; font-weight:600;"></div>
      </div>
    </div>

    <div>
      <div class="card">
        <h3>၂။ မြေပုံ (Leaflet + OpenStreetMap)</h3>
        <div id="map"></div>
      </div>

      <div class="card">
        <h3>၃။ လတ်တလော အော်ဒါများ</h3>
        <div id="ordersBox">
          {% for o in orders %}
          <div class="order-item">
            <strong>{{ o.id }}</strong> · <span class="badge">{{ o.status }}</span><br/>
            {{ o.service }} — {{ o.customer_name }}<br/>
            <!-- ခရီးသည် မြင်ရမည့်အပိုင်း -->
            <span class="customer-only">ကျသင့်ငွေ: <strong>{{ o.fare_mmk }} MMK</strong></span>
            <!-- ကားသမား မြင်ရမည့်အပိုင်း (၂ မျိုးလုံး + အသားတင်) -->
            <div class="driver-only" style="margin-top:4px; background:#f0f9ff; padding:6px 8px; border-radius:6px; border:1px solid #d0e8fc;">
              ကောက်ယူရန်: <strong>{{ o.fare_mmk }} MMK</strong> |
              <span style="color:#c0392b;">Admin ဖြတ် ({{ commission_pct }}%): -{{ o.commission_mmk }} MMK</span><br/>
              <span style="color:#008A3E; font-weight:700;">သင်ရမည့်ငွေ: {{ o.driver_payout_mmk }} MMK</span>
            </div>
            <small>{{ o.pickup }} ➡️ {{ o.dropoff }} ({{ o.payment }})</small>
          </div>
          {% else %}
          <div style="color:#666; font-size:13px;">အော်ဒါ မရှိသေးပါ။</div>
          {% endfor %}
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
      base: Number("{{ services[0].base_fare }}"),
      perKm: Number("{{ services[0].per_km }}")
    };
    let currentKm = 3.5;
    let currentFare = 0;

    function setMode(mode) {
      if (mode === 'driver') {
        document.body.classList.add('driver-mode');
        document.getElementById('btnDriver').classList.add('active');
        document.getElementById('btnCustomer').classList.remove('active');
      } else {
        document.body.classList.remove('driver-mode');
        document.getElementById('btnCustomer').classList.add('active');
        document.getElementById('btnDriver').classList.remove('active');
      }
    }

    document.querySelectorAll(".svc-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".svc-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        selectedService = {
          id: btn.dataset.id,
          base: Number(btn.dataset.base),
          perKm: Number(btn.dataset.km)
        };
        recalcFare();
      });
    });

    function haversineKm(a, b) {
      const R = 6371;
      const dLat = (b.lat - a.lat) * Math.PI / 180;
      const dLng = (b.lng - a.lng) * Math.PI / 180;
      const s1 = Math.sin(dLat / 2) ** 2 +
        Math.cos(a.lat * Math.PI / 180) * Math.cos(b.lat * Math.PI / 180) * Math.sin(dLng / 2) ** 2;
      return R * 2 * Math.atan2(Math.sqrt(s1), Math.sqrt(1 - s1));
    }

    const map = L.map("map").setView([16.825, 96.165], 12);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap"
    }).addTo(map);

    const pickupMarker = L.marker([16.844, 96.182], { draggable: true }).addTo(map).bindPopup("Pickup").openPopup();
    const dropoffMarker = L.marker([16.775, 96.159], { draggable: true }).addTo(map).bindPopup("Dropoff");
    const routeLine = L.polyline([pickupMarker.getLatLng(), dropoffMarker.getLatLng()], { color: "#00B14F", weight: 4 }).addTo(map);

    function recalcFare() {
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
    }

    pickupMarker.on("drag", recalcFare);
    dropoffMarker.on("drag", recalcFare);
    recalcFare();

    async function submitOrder() {
      const msgEl = document.getElementById("msg");
      const payload = {
        service_id: selectedService.id,
        customer_name: document.getElementById("customer_name").value,
        phone: document.getElementById("phone").value,
        pickup: document.getElementById("pickup").value,
        dropoff: document.getElementById("dropoff").value,
        item_note: document.getElementById("item_note").value,
        payment: document.getElementById("payment").value,
        distance_km: currentKm
      };

      const res = await fetch("/api/order", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (!data.ok) {
        msgEl.style.color = "#c0392b";
        msgEl.textContent = data.error;
        return;
      }

      msgEl.style.color = "#008A3E";
      msgEl.textContent = `အော်ဒါတင်ပြီးပါပြီ (${data.order.id}) - ကျသင့်ငွေ: ${data.order.fare_mmk.toLocaleString()} MMK`;

      const box = document.getElementById("ordersBox");
      const div = document.createElement("div");
      div.className = "order-item";
      div.innerHTML = `<strong>${data.order.id}</strong> · <span class="badge">${data.order.status}</span><br/>
        ${data.order.service} — ${data.order.customer_name}<br/>
        <span class="customer-only">ကျသင့်ငွေ: <strong>${data.order.fare_mmk.toLocaleString()} MMK</strong></span>
        <div class="driver-only" style="margin-top:4px; background:#f0f9ff; padding:6px 8px; border-radius:6px; border:1px solid #d0e8fc;">
          ကောက်ယူရန်: <strong>${data.order.fare_mmk.toLocaleString()} MMK</strong> |
          <span style="color:#c0392b;">Admin ဖြတ် (${COMM_PCT}%): -${data.order.commission_mmk.toLocaleString()} MMK</span><br/>
          <span style="color:#008A3E; font-weight:700;">သင်ရမည့်ငွေ: ${data.order.driver_payout_mmk.toLocaleString()} MMK</span>
        </div>
        <small>${data.order.pickup} ➡️ ${data.order.dropoff} (${data.order.payment})</small>`;
      box.prepend(div);
    }
  </script>
</body>
</html>
