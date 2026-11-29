# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ CONTAINER（自分のものの範囲）
# ログインしていれば誰のプロフィールも見える。持ち主か管理者かを照らす

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "ログインしていても、他人のものは見せない", scale="xl")

panels = [
    (230, "red", "いま", ("1f464", "ログイン済み"), "ID を変えるだけ", ("1f4c7", "他人のメール\nも見える")),
    (670, "green", "直すと", ("1f464", "ログイン済み"), "持ち主か確認", ("1f4c7", "本人と管理者\nだけ見える")),
]
for cx, color, head, a, how, b in panels:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])
    src = c.node(cx - 125, 180, a[1], emoji_cp=a[0], w=70, h=56, label_scale="md")
    dst = c.node(cx + 125, 180, b[1], emoji_cp=b[0], w=70, h=56, label_scale="md")
    c.link(src, dst, label=how, label_scale="sm", label_pos="above",
           primary=(color == "green"))

c.text(450, 302, "認証は「誰か」、認可は「何をしてよいか」", scale="sm")

c.save("00-thumbnail.svg")
