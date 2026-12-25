import json, math, time
from urllib.request import urlopen

URL = "http://192.168.29.96:8080"  # yahan apne phone wala address likho

while True:
    data = json.load(urlopen(URL + "/get?accY&accZ", timeout=3))["buffer"]
    y = data["accY"]["buffer"][-1]
    z = data["accZ"]["buffer"][-1]
    if y is not None and z is not None:
        print(f"Lid angle: {90 + math.degrees(math.atan2(z, y)):.0f}")
    time.sleep(0.2)
