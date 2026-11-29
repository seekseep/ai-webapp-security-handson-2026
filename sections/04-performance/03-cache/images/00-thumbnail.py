# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ CYCLE（毎回の集計を、ためた結果で置きかえる）
# 毎回 100 万行を集計し直している。30 秒ためておけば 2 回目からすぐ返る

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "同じ計算を、毎回やり直さない", scale="xl")

panels = [
    (230, "red", "いま", ("1f310", "リクエスト"), "毎回集計", ("1f422", "毎回\n約 900ms")),
    (670, "green", "直すと", ("1f310", "リクエスト"), "キャッシュ", ("1f407", "2 回目から\n10ms 未満")),
]
for cx, color, head, a, how, b in panels:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])
    src = c.node(cx - 125, 180, a[1], emoji_cp=a[0], w=70, h=56, label_scale="md")
    dst = c.node(cx + 125, 180, b[1], emoji_cp=b[0], w=70, h=56, label_scale="md")
    c.link(src, dst, label=how, label_scale="sm", label_pos="above",
           primary=(color == "green"))

c.text(450, 302, "ほとんど変わらない結果は、しばらくためておく", scale="sm")

c.save("00-thumbnail.svg")
