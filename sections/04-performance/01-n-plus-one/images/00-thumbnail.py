# 00-thumbnail.svg
# スキーマ: SPLITTING（いま／直すとを左右に分ける）+ SCALE（クエリの本数の多い・少ない）
# ループの中で 1 人ずつ数えると 1 + N 本。JOIN と GROUP BY なら 1 本

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "ループの中で SQL を投げない", scale="xl")

for cx, color, head in [(230, "red", "いま"), (670, "green", "直すと")]:
    c.sticky(cx - 200, 80, 400, 190, color=color)
    c.text(cx, 112, head, scale="lg", fill=PALETTE[color]["text"])

# いま: ユーザーの人数ぶん、DB へ問い合わせる
src = c.node(105, 180, "ユーザー一覧", emoji_cp="1f6e0", w=70, h=56, label_scale="md")
dst = c.node(355, 180, "1 + N 本", emoji_cp="1f5c4", w=70, h=56, label_scale="md")
for off in (-18, -6, 6, 18):
    c.link(src, dst, offset=off, primary=False)

# 直すと: まとめて 1 本
src = c.node(545, 180, "ユーザー一覧", emoji_cp="1f6e0", w=70, h=56, label_scale="md")
dst = c.node(795, 180, "1 本", emoji_cp="1f5c4", w=70, h=56, label_scale="md")
c.link(src, dst, label="JOIN でまとめる", label_scale="sm", label_pos="above")

c.text(450, 302, "人数が増えても、クエリの本数は増やさない", scale="sm")

c.save("00-thumbnail.svg")
