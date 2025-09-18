import os
import json
import time

try:
    from hx711 import HX711  # pip install hx711
except Exception as e:
    HX711 = None
    _IMPORT_ERR = e

class CalibrationStore:
    def __init__(self, path=None):
        self.path = path or os.path.join(os.path.dirname(__file__), "calibration.json")
        self.data = {"scale_ratio": 1.0}
        self._load()

    def _load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                self.data.update(json.load(f))
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"[HX711] Warning: cannot load calibration: {e}")

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"[HX711] Warning: cannot save calibration: {e}")

class Scale:
    def __init__(self, dout=None, sck=None, scale_ratio=None, calib: CalibrationStore | None = None):
        if HX711 is None:
            raise RuntimeError(f"HX711 lib not available: {_IMPORT_ERR}")
        self.dout = int(os.getenv("HX_DOUT", dout if dout is not None else 5))
        self.sck = int(os.getenv("HX_SCK", sck if sck is not None else 6))
        self.hx = HX711(dout_pin=self.dout, pd_sck_pin=self.sck)
        self.calib = calib or CalibrationStore()
        self.hx.reset()
        time.sleep(0.1)
        try:
            self.hx.tare()
        except Exception as e:
            print(f"[HX711] tare() failed on init: {e}")
        ratio = float(os.getenv("HX_SCALE", self.calib.data.get("scale_ratio", 1.0)))
        try:
            self.hx.set_scale_ratio(ratio)
        except Exception as e:
            try:
                self.hx.set_reference_unit(ratio)
            except Exception as e2:
                raise RuntimeError(f"Cannot set scale ratio: {e} / {e2}")

    def read_grams(self, samples=8):
        try:
            v = self.hx.get_weight_mean(samples)
        except AttributeError:
            raw = self.hx.get_data_mean(samples)
            ratio = float(self.calib.data.get("scale_ratio", 1.0)) or 1.0
            v = raw / ratio
        return float(v)

    def tare(self):
        self.hx.tare()
        return True

    def calibrate(self, known_grams: float, samples=10):
        raw = None
        try:
            raw = self.hx.get_data_mean(samples)
        except Exception:
            try:
                self.hx.set_scale_ratio(1.0)
            except Exception:
                self.hx.set_reference_unit(1.0)
            raw = self.hx.get_weight_mean(samples)
        if raw is None:
            raise RuntimeError("Cannot read raw data from HX711 for calibration.")
        ratio = float(raw) / float(known_grams)
        self.calib.data["scale_ratio"] = ratio
        self.calib.save()
        try:
            self.hx.set_scale_ratio(ratio)
        except Exception:
            self.hx.set_reference_unit(ratio)
        return ratio
