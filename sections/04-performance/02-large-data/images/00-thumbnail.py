# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ SCALE（送る量の大小）
# LIMIT が無いと全件を取って送って描く。入口で絞れば全部の層が軽くなる

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "全部ではなく、1 ページぶんだけ送る", scale="xl")

panels = [
    (230, "red", "いま", ("1f5c4", "50000 件"), "全件", ("1f422", "数 MB・数秒")),
    (670, "green", "直すと", ("1f5c4", "50000 件"), "LIMIT / OFFSET", ("1f407", "1 ページぶん")),
]
for cx, color, head, a, how, b in panels:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])
    src = c.node(cx - 125, 180, a[1], emoji_cp=a[0], w=70, h=56, label_scale="md")
    dst = c.node(cx + 125, 180, b[1], emoji_cp=b[0], w=70, h=56, label_scale="md")
    c.link(src, dst, label=how, label_scale="sm", label_pos="above",
           primary=(color == "green"))

c.text(450, 302, "入口（SQL）で行数を絞れば、転送も描画も軽くなる", scale="sm")

c.save("00-thumbnail.svg")
