# 00-thumbnail.svg
# スキーマ: SOURCE-PATH-GOAL（起動して、ブラウザで触る）+ PART-WHOLE（アプリの主な機能）
# このあとの章で問題を仕込む「ナレッジ共有ツール」を、まず動かして全体を知る

import pathlib
import sys
sys.path.insert(0, str(next(p / ".claude/skills/genfig" for p in pathlib.Path(__file__).resolve().parents if (p / ".claude/skills/genfig").is_dir())))
from genfig import Canvas, PALETTE

c = Canvas(900, 320)
c.text(450, 50, "まず動かして、アプリの全体を知る", scale="xl")

pc = c.node(90, 180, "Node.js\nか Docker", emoji_cp="1f4bb", w=70, h=56, label_scale="md")
web = c.node(265, 180, "ブラウザ", emoji_cp="1f310", w=70, h=56, label_scale="md")
c.link(pc, web, label="起動", label_scale="sm", label_pos="above")

app = c.sticky(370, 80, 500, 190, color="blue")
c.text(620, 112, "ナレッジ共有ツール", scale="lg", fill=PALETTE["blue"]["text"])
for x, cp, name in [(435, "1f4dd", "記事"), (535, "1f4ac", "コメント"),
                    (645, "1f6e0", "管理画面"), (785, "1f4ca", "ダッシュボード")]:
    c.node(x, 175, name, emoji_cp=cp, w=56, h=46, label_scale="md")
c.link(web, app, label="触る", label_scale="sm", label_pos="above")

c.text(450, 302, "このあとの章で、この中に仕込まれた問題を 1 つずつ直していく", scale="sm")

c.save("00-thumbnail.svg")
