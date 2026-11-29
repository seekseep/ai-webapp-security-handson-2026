# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ SOURCE-PATH-GOAL（タイトルが OS コマンドへ届く）
# exec はシェルが文字列を解釈する。execFile は引数として渡すだけ

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "入力を、シェルに解釈させない", scale="xl")

panels = [
    (230, "red", "いま", ("1f4dd", "タイトル"), "exec", ("1f41a", "別のコマンド\nまで動く")),
    (670, "green", "直すと", ("1f4dd", "タイトル"), "execFile", ("1f4c4", "PDF を\n作るだけ")),
]
for cx, color, head, a, how, b in panels:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])
    src = c.node(cx - 125, 180, a[1], emoji_cp=a[0], w=70, h=56, label_scale="md")
    dst = c.node(cx + 125, 180, b[1], emoji_cp=b[0], w=70, h=56, label_scale="md")
    c.link(src, dst, label=how, label_scale="sm", label_pos="above",
           primary=(color == "green"))

c.text(450, 302, "シェルを介さず、入力はただの引数として渡す", scale="sm")

c.save("00-thumbnail.svg")
