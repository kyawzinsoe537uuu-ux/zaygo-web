import os
import json
import urllib.request
import urllib.parse
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

ORDERS_FILE = "orders.json"
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "").strip()
COMMISSION_RATE = 0.15

SERVICES = [
    {"id": "food", "name": "ZayGo Food", "desc": "စားသောက်ဆိုင် ပို့ဆောင်ရေး", "base_fare": 2500, "per_km": 600},
    {"id": "mart", "name": "ZayGo Mart", "desc": "ကုန်ခြောက် / ဆေးဆိုင် ပို့ဆောင်ရေး", "base_fare": 2000, "per_km": 500},
    {"id": "ride", "name": "ZayGo Ride", "desc": "ကား / ဆိုင်ကယ် ခရီးစဉ်", "base_fare": 3000, "per_km": 800},
]


def load_orders():
    if not os.path.exists(ORDERS_FILE):
        return []
    with open(ORDERS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_orders(orders):
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)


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
    orders = load_orders()
    template_path = os.path.join(app.root_path, "templates", "index.html")
    if not os.path.exists(template_path):
        return "templates/index.html not found in repository.", 500
    return render_template(
        "index.html",
        services=SERVICES,
        orders=list(reversed(orders[-10:])),
        commission_pct=int(COMMISSION_RATE * 100),
    )


@app.route("/api/order", methods=["POST"])
def create_order():
    data = request.get_json(force=True) or {}
    service_id = data.get("service_id", "ride")
    service = next((s for s in SERVICES if s["id"] == service_id), SERVICES[0])
    customer_name = (data.get("customer_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    pickup = (data.get("pickup") or "Yangon Pickup").strip()
    dropoff = (data.get("dropoff") or "Yangon Dropoff").strip()
    item_note = (data.get("item_note") or "").strip()
    payment = data.get("payment", "KPay (နေရာရောက်မှပေး)")
    distance_km = float(data.get("distance_km") or 2.5)

    if not customer_name or not phone:
        return jsonify({"ok": False, "error": "နာမည်နှင့် ဖုန်းနံပါတ် ထည့်ပေးပါ။"}), 400

    fare = int(round(service["base_fare"] + (distance_km * service["per_km"])))
    commission_mmk = int(round(fare * COMMISSION_RATE))
    driver_payout_mmk = fare - commission_mmk

    order = {
        "id": f"ZG-{int(datetime.now().timestamp())}",
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "service": service["name"],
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
    orders = load_orders()
    orders.append(order)
    save_orders(orders)

    tg_msg = (
        f"🆕 ZayGo အော်ဒါသစ် ({order['id']})\n"
        f"ဝန်ဆောင်မှု: {order['service']} ({order['distance_km']} km)\n"
        f"ခရီးသည်: {order['customer_name']} ({order['phone']})\n"
        f"လမ်းကြောင်း: {order['pickup']} ➡️ {order['dropoff']}\n"
        f"မှာယူမှု: {order['item_note'] or '-'}\n"
        f"ငွေရှင်းပုံ: {order['payment']}\n"
        f"စုစုပေါင်း: {order['fare_mmk']:,} MMK\n"
        f"👉 ကိုယ်ရမယ့် ကော်မရှင် ({int(COMMISSION_RATE * 100)}%): {order['commission_mmk']:,} MMK\n"
        f"🚗 ဒရိုင်ဘာ ရမယ့်ငွေ: {order['driver_payout_mmk']:,} MMK"
    )
    send_telegram_alert(tg_msg)
    return jsonify({"ok": True, "order": order})


@app.route("/health")
def health():
    return "OK", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
