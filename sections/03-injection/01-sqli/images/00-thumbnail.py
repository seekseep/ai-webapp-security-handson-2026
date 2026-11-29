# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ SOURCE-PATH-GOAL（入力が DB へ届く）
# 文字列でつなぐと入力が SQL の一部になる。プレースホルダなら値としてだけ渡る

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "入力を、SQL の一部にしない", scale="xl")

panels = [
    (230, "red", "いま", ("1f4dd", "入力"), "文字列でつなぐ", ("1f5c4", "SQL ごと\n書き換わる")),
    (670, "green", "直すと", ("1f4dd", "入力"), "? で値を渡す", ("1f5c4", "値として\nだけ使う")),
]
for cx, color, head, a, how, b in panels:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])
    src = c.node(cx - 125, 180, a[1], emoji_cp=a[0], w=70, h=56, label_scale="md")
    dst = c.node(cx + 125, 180, b[1], emoji_cp=b[0], w=70, h=56, label_scale="md")
    c.link(src, dst, label=how, label_scale="sm", label_pos="above",
           primary=(color == "green"))

c.text(450, 302, "命令（SQL）と値（入力）を分けて渡す", scale="sm")

c.save("00-thumbnail.svg")
