# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ SOURCE-PATH-GOAL（コメントが閲覧者のブラウザへ届く）
# raw() で出すとスクリプトとして動く。自動エスケープなら文字として出る

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "コメントは、文字として表示する", scale="xl")

panels = [
    (230, "red", "いま", ("1f4ac", "コメント"), "raw() で出す", ("1f310", "スクリプト\nとして動く")),
    (670, "green", "直すと", ("1f4ac", "コメント"), "エスケープ", ("1f310", "文字として\n表示")),
]
for cx, color, head, a, how, b in panels:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])
    src = c.node(cx - 125, 180, a[1], emoji_cp=a[0], w=70, h=56, label_scale="md")
    dst = c.node(cx + 125, 180, b[1], emoji_cp=b[0], w=70, h=56, label_scale="md")
    c.link(src, dst, label=how, label_scale="sm", label_pos="above",
           primary=(color == "green"))

c.text(450, 302, "保存された入力は、開いた全員のブラウザに届く", scale="sm")

c.save("00-thumbnail.svg")
