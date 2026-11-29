# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ LINK（Cookie とユーザーの結びつき）
# Cookie の値をそのまま信じると化けられる。ランダムな ID をサーバーの記録と照らす

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "Cookie の値を、そのまま信じない", scale="xl")

panels = [
    (230, "red", "いま", ("1f36a", "user_id"), "そのまま信じる", ("1f3ad", "管理者に\n化けられる")),
    (670, "green", "直すと", ("1f36a", "ランダムな ID"), "記録と照らす", ("1f5c4", "サーバーの\nセッション")),
]
for cx, color, head, a, how, b in panels:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])
    src = c.node(cx - 125, 180, a[1], emoji_cp=a[0], w=70, h=56, label_scale="md")
    dst = c.node(cx + 125, 180, b[1], emoji_cp=b[0], w=70, h=56, label_scale="md")
    c.link(src, dst, label=how, label_scale="sm", label_pos="above",
           primary=(color == "green"))

c.text(450, 302, "利用者が書き換えられる値を、身元の証明にしない", scale="sm")

c.save("00-thumbnail.svg")
