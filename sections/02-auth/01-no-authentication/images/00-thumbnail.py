# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ BLOCKAGE（入口で止める）
# 確認が無いと未ログインでも管理画面に届く。ハンドラの先頭で確認して戻す

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "管理画面に、門番を立てる", scale="xl")

panels = [
    (230, "red", "いま", ("1f464", "未ログイン"), "素通し", ("1f6e0", "管理画面")),
    (670, "green", "直すと", ("1f464", "未ログイン"), "役割を確認", ("1f6ab", "トップへ戻す")),
]
for cx, color, head, a, how, b in panels:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])
    src = c.node(cx - 125, 180, a[1], emoji_cp=a[0], w=70, h=56, label_scale="md")
    dst = c.node(cx + 125, 180, b[1], emoji_cp=b[0], w=70, h=56, label_scale="md")
    c.link(src, dst, label=how, label_scale="sm", label_pos="above",
           primary=(color == "green"))

c.text(450, 302, "リンクを隠しても、URL を打てば届く", scale="sm")

c.save("00-thumbnail.svg")
