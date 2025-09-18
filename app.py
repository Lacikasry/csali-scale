import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from hx_reader import Scale, CalibrationStore

app = Flask(__name__)
app.secret_key = "nagyon_titkos_kulcs"

USERNAME = "csali"
PASSWORD = "Csalihun2026"

# --- HX711 / mérleg inicializálás ---
calib = CalibrationStore()
scale = None
try:
    scale = Scale(calib=calib)
    print("[HX711] Scale initialized.")
except Exception as e:
    print(f"[HX711] Scale init failed: {e}")

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("username") == USERNAME and request.form.get("password") == PASSWORD:
            session["user"] = USERNAME
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Hibás felhasználónév vagy jelszó!")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", user=session["user"])

@app.route("/api/weights")
def api_weights():
    if scale is None:
        return jsonify({"error": "scale_unavailable"}), 503
    try:
        grams = scale.read_grams(samples=8)
        return jsonify({"merleg1": {"latest": round(grams, 1)}})
    except Exception as e:
        return jsonify({"error": "read_failed", "detail": str(e)}), 500

@app.route("/api/tare", methods=["GET", "POST"])
def api_tare():
    if scale is None:
        return jsonify({"error": "scale_unavailable"}), 503
    try:
        scale.tare()
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": "tare_failed", "detail": str(e)}), 500

@app.route("/api/calibrate", methods=["POST", "GET"])
def api_calibrate():
    if scale is None:
        return jsonify({"error": "scale_unavailable"}), 503
    try:
        known = request.args.get("known") or (request.json or {}).get("known")
        if not known:
            return jsonify({"error": "missing 'known' grams parameter"}), 400
        ratio = scale.calibrate(float(known), samples=10)
        return jsonify({"ok": True, "scale_ratio": ratio})
    except Exception as e:
        return jsonify({"error": "calibration_failed", "detail": str(e)}), 500

@app.route("/api/info")
def api_info():
    info = calib.data.copy()
    if scale is not None:
        info.update({
            "dout_pin": scale.dout,
            "sck_pin": scale.sck
        })
    return jsonify(info)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=False)

