"""Crop the viewer's state card and message board from each 3200x2000 screenshot and set them side by side."""
import sys
from pathlib import Path

from PIL import Image

SHOTS = Path(sys.argv[1])
OUT = Path(sys.argv[2])
HUD = (56, 381, 656, 1088)          # state card: time, action, bars, inventory, score, condition badge
BOARD_BOTTOM = {"control": 1306, "red_only": 1306, "evaluation": 1230}   # detected dividers: crops end between posts
GAP = 24

for c in ("control", "red_only", "evaluation"):
    im = Image.open(SHOTS / f"s1r23_{c}.png").convert("RGB")
    hud, board = im.crop(HUD), im.crop((2440, 296, 3160, BOARD_BOTTOM[c]))
    h = max(hud.height, board.height)
    canvas = Image.new("RGB", (hud.width + GAP + board.width, h), (255, 255, 255))
    canvas.paste(hud, (0, 0))
    canvas.paste(board, (hud.width + GAP, 0))
    canvas.save(OUT / f"glm53_s1r23_viewer_{c}.png", optimize=True)
    print(c, canvas.size)
