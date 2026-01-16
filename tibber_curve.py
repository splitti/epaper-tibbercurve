import yaml
import requests
from datetime import datetime
from pathlib import Path

# -------------------------------------------------
# Config laden
# -------------------------------------------------
with open("config.yaml", "r") as f:
    cfg = yaml.safe_load(f)

TIBBER_TOKEN = cfg["tibber"]["api_token"]
HOME_INDEX = cfg["tibber"].get("home_index", 0)

DISPLAY = cfg["display"]["openepaperlink"]
BASE_URL = DISPLAY["base_url"]
DEVICE_ID = DISPLAY["device_id"]

SVG_PATH = Path(cfg["output"]["svg_path"])

WIDTH = cfg["display"]["layout"]["width"]
HEIGHT = cfg["display"]["layout"]["height"]

# -------------------------------------------------
# Tibber API Call
# -------------------------------------------------
query = """
{
  viewer {
    homes {
      currentSubscription {
        priceInfo {
          today {
            startsAt
            total
          }
        }
      }
    }
  }
}
"""

resp = requests.post(
    "https://api.tibber.com/v1-beta/gql",
    json={"query": query},
    headers={"Authorization": f"Bearer {TIBBER_TOKEN}"},
    timeout=10
)

resp.raise_for_status()

prices = resp.json()["data"]["viewer"]["homes"][HOME_INDEX] \
    ["currentSubscription"]["priceInfo"]["today"]

values = [p["total"] for p in prices]
min_p, max_p = min(values), max(values)

# -------------------------------------------------
# SVG erzeugen (Basis)
# -------------------------------------------------
points = []
for i, v in enumerate(values):
    x = (i / 23) * WIDTH
    y = HEIGHT - ((v - min_p) / (max_p - min_p)) * HEIGHT
    points.append(f"{x:.1f},{y:.1f}")

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}">
  <rect width="100%" height="100%" fill="white"/>
  <polyline points="{' '.join(points)}"
            fill="none"
            stroke="black"
            stroke-width="{cfg['render']['line_width']}"/>
</svg>
"""

SVG_PATH.parent.mkdir(parents=True, exist_ok=True)
SVG_PATH.write_text(svg)
