---
title: 大量データ
docs: true
---

# 大量データ

![大量データ](./images/00-thumbnail.svg)

記事一覧 `/articles` が **「全件取得・全件描画」** の作りになっており、件数が増えるほど線形に重くなる状態を題材にします。

50000 件のシードを投入した状態で `/articles` を開くと、初回ロードに数秒以上かかり、DevTools の Network タブで Response Size が数 MB に達することが観測できます。スクロールしても終わらないほど縦に長い記事一覧が、毎リクエストごとサーバーから送り出されています。

該当箇所は [app/routes/articles.js](./app/routes/articles.js) の `app.get('/')` ハンドラで、`SELECT articles.*` を `LIMIT` 無しで叩いています。`articles.body` には数百〜数千文字の Markdown 本文も含まれているため、DB の読み出し・ネット転送・HTML 生成・ブラウザ描画の **すべての層が件数に比例して重くなる** という、シード件数を増やした瞬間に詰まる典型構造です。

リポジトリを取得していない人は、この節のアプリだけをここからダウンロードできます。

:::download
[この節を始めるときのファイル](./project.zip)
:::

## TODO

1. シード投入後 `/articles` を開き、初回ロードに **数秒以上** かかること、画面いっぱいに記事が並ぶことを確認する。DevTools の Network タブで Response の **Size** と **Time** を見る
2. コードを読み、**何が遅さの原因か** を説明できるようにする
3. `LIMIT ? OFFSET ?` を入れてページネーションを導入し、Network タブで Size と Time が桁違いに減ることを確認する

## 学ぶこと

「件数が増えれば線形に遅くなる」が日常で起きるのは、大体この形です。最初は速かった画面が、データが溜まるにつれて気づかぬうちに重くなる、というパターンです。

この章で身につけたい観点は次の3つです。

- **遅さは複合**：DB の読み出し、ネット転送、HTML 生成、ブラウザ描画、どの層も件数に比例して重くなる
- **行数を絞れば全層が同時に軽くなる**：入口で `LIMIT` をかければ、転送量・HTML 生成・ブラウザ描画まで一気に軽くなる
- **件数の上限を意識する**：性能要件は「現在の件数」ではなく「将来の最大件数」で考える

## 説明

### TODO 1: 体感する

まずは普通にアプリを起動して、遅さを体感します。起動方法は Docker / ローカル Node.js のどちらでも構いません。

**ローカル Node.js の場合**

```bash
npm install
npm run database:init
npm run database:seed   # 50000 件投入されるので数秒〜十数秒程度かかる
npm run dev
```

**Docker の場合**

```bash
docker compose watch
```

サーバーが起動したら、**別ターミナル** で以下を順に実行します。

```bash
docker compose exec app npm run database:init
docker compose exec app npm run database:seed   # 50000 件投入されるので数秒〜十数秒程度かかる
```

ブラウザで `/articles` を開くと、

- 初回ロードに **数秒以上** かかる
- スクロールしても終わらないほど縦に長い記事一覧
- サーバーターミナル側でも、レスポンスが返る時刻が遅いのが分かる

DevTools を開き **Network タブ** で `articles` のリクエストを選んでください。

- **Size**：数 MB 単位（HTML が巨大）
- **Time**：数秒（DB 読み出し + HTML 生成 + 転送）

これが「全件取得・全件描画」をやってしまったときの典型的な挙動です。

### TODO 2: 何が遅いか

該当箇所は [app/routes/articles.js](./app/routes/articles.js) の `app.get('/')` ハンドラです。

```js
const articles = db.prepare(`
  SELECT articles.*, users.name as author_name
  FROM articles
  JOIN users ON articles.author_id = users.id
  ORDER BY articles.created_at DESC
`).all();
```

ここで起きていることを層ごとに整理します。

- **DB**：`articles.*` には `body`（数百〜数千文字の Markdown 本文）も含まれる。1 行あたりの転送量がでかい上に、LIMIT が無いので **50000 行全部** SELECT する
- **メモリ / HTML 生成**：50000 行を `articles.map(...)` で全部 HTML 化。テンプレートエンジンの仕事も件数に比例して増える
- **ネット転送**：巨大な HTML をクライアントに送る。回線が遅ければ遅いほど効いてくる
- **ブラウザ描画**：50000 個の `<div class="article-card">` をパース・レイアウトする

**どの層も同じ理由で遅くなっています**：50000 行を取って・送って・描いている。逆に言えば、入口（DB クエリ）で **行数を絞れば** 後段の全ての層が同時に軽くなります。今回はここを `LIMIT` で攻めます。

### TODO 3: LIMIT/OFFSET でページネーション

[app/routes/articles.js](./app/routes/articles.js) の `app.get('/')` ハンドラを次のように書き換えます。

```js
app.get('/', (c) => {
  const user = c.get('user');

  // クエリ文字列から limit / offset を取り、不正値はデフォルトに丸める
  const limit = parseInt(c.req.query('limit') ?? '10', 10);
  const offset = parseInt(c.req.query('offset') ?? '0', 10);

  // 総件数（ページネーション UI に使う）
  const total = db.prepare('SELECT COUNT(*) as count FROM articles').get().count;

  // 1 ページ分だけ取る
  const articles = db.prepare(`
    SELECT articles.*, users.name as author_name
    FROM articles
    JOIN users ON articles.author_id = users.id
    ORDER BY articles.created_at DESC
    LIMIT ? OFFSET ?
  `).all(limit, offset);

  const hasPrev = offset > 0;
  const hasNext = offset + limit < total;
  const prevOffset = Math.max(0, offset - limit);
  const nextOffset = offset + limit;

  return c.html(layout('記事一覧', user, html`
    <div class="page-header">
      <h2>記事一覧</h2>
      ${user ? html`<a href="/articles/new" class="btn">新しい記事を書く</a>` : ''}
    </div>
    ${articles.length === 0
      ? html`<p>記事がまだありません。</p>`
      : articles.map((a) => html`
        <div class="article-card">
          <h3><a href="/articles/${a.id}">${a.title}</a></h3>
          <span class="meta">${a.author_name} / ${a.created_at}</span>
        </div>
      `)}
    <nav class="pagination" aria-label="ページネーション">
      ${hasPrev
        ? html`<a href="/articles?limit=${limit}&offset=${prevOffset}" class="pagination-link">前へ</a>`
        : html`<span class="pagination-link is-disabled">前へ</span>`}
      ${hasNext
        ? html`<a href="/articles?limit=${limit}&offset=${nextOffset}" class="pagination-link">次へ</a>`
        : html`<span class="pagination-link is-disabled">次へ</span>`}
    </nav>
    <p class="pagination-summary">${total === 0 ? 0 : offset + 1}-${Math.min(offset + limit, total)} / ${total}</p>
  `));
});
```

押さえどころは **SQL に `LIMIT ? OFFSET ?` を足したこと** です。これだけで DB 側が必要分しか返さなくなり、残りはすべてページネーション UI のための計算です。

ページ番号付きのフルセット UI（前後10ページぶんの番号リンク）は [01-environment/01-environment/app/routes/articles.js](../../01-environment/01-environment/app/routes/articles.js) に実装があるので、そちらを参考に拡張できます。

> **本番に向けた注意**：上のコードは本筋を見やすくするため、`limit` / `offset` の入力値検証を省いています。このまま `?limit=999999` のようなリクエストが来ると 999999 行の SELECT が走って対策の意味がなくなりますし、`?limit=abc` だと `parseInt` が `NaN` を返して SQL がエラーになります。実運用では `limit` を 1〜100 程度に丸める／`Number.isFinite` で `NaN` を弾く、といった clamp を入れてください。

修正後、`/articles` の初回ロードが **瞬時** に返るはずです。Network タブで Size と Time が桁違いに減ることを確認してください。

> **注意**：OFFSET ベースは深いページで `OFFSET 49990` のようになると、DB が前 49990 行を読み飛ばすので意外と遅くなります。後述の「OFFSET ページネーションの罠」を参照。

---

## 補足: もう一段の最適化「使わないカラムは取らない」

ページネーションで行数を 50000 → 10 に絞ると体感は十分速くなりますが、よく見ると **1 行あたりにも無駄が残っています**。

このレクチャーの一覧画面が表示しているのは `title` / `author_name` / `created_at` だけで、`body`（数百〜数千文字の Markdown 本文）は画面のどこにも出していません。それなのに `SELECT articles.*` だと **毎回 `body` も DB から読み・サーバへ転送し・JS のメモリに載せて・捨てている** ことになります。

そこで一覧用クエリを必要なカラムだけに絞ります。

```js
const articles = db.prepare(`
  SELECT articles.id, articles.title, articles.created_at, users.name as author_name
  FROM articles
  JOIN users ON articles.author_id = users.id
  ORDER BY articles.created_at DESC
  LIMIT ? OFFSET ?
`).all(limit, offset);
```

効くポイントは2つです。

- **転送量の削減** … 1 行あたりが小さくなる。本文が長い記事ほど効く（`body` が 5KB の記事を 10 件返せば、それだけで 50KB の節約）
- **DB 側の I/O 削減** … 多くの DB は大きいテキスト列をオーバーフローページに分けて持つので、不要な大カラムを SELECT しなければそのページを読まずに済む

**LIMIT による「行数」の最小化と、SELECT による「列数」の最小化は別軸の最適化** で、両方を組み合わせるのが理想です。今回のレクチャーでは、まず効果がわかりやすい行数のほうを本筋にしました。

## 補足: OFFSET ページネーションの罠

`OFFSET 10000 LIMIT 20` は、DB から見ると「先頭 10000 行をスキャン・スキップしてから 20 行返す」動きになります。深いページほど読み飛ばす行数が増えるため、**OFFSET が大きくなると線形に遅くなります**。

実用解は **Keyset Pagination**（カーソルベースとも呼ばれる）です。

- 前ページの最終行の `created_at` と `id` を覚えておく
- 次ページは `WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT N`
- インデックスが効くので深いページでも速度が変わらない

ただし最後の「インデックスが効く」は **`(created_at, id)` の複合インデックスを実際に張ってある** ことが前提です。

```sql
CREATE INDEX articles_created_at_id ON articles(created_at DESC, id DESC);
```

このインデックスを張らないと、`ORDER BY created_at DESC` のためにテーブル全体を読んで並び替える羽目になり、Keyset にしてもその恩恵は受けられません。実は OFFSET 版の `ORDER BY created_at DESC` も同じインデックスがあった方が速くなるので、「並び替えのキーにはインデックスを張る」は一覧画面ではほぼ必須の作法と思っておくと安全です。

SNS のタイムラインや無限スクロールの裏では、ほぼこの Keyset 方式 + 並び替えキーのインデックスが使われています。

## 補足: フロントエンドの描画コスト

SSR（サーバーサイドレンダリング）でも、DOM ノード数が多ければブラウザ描画は重くなります。クエリを最適化しても 50000 件描けば結局カクつきます。

クライアント側で見える分だけ描く方法として **仮想スクロール（Virtual List / Windowing）** があります。クライアント JS が必須なのでこのレクチャーでは扱いませんが、解決策の候補として知っておくと良いです。

## 次の章へ

「取らない・送らない・描かない」で軽くするのが今回でした。次は `04-performance/03-cache` で、**キャッシュで応答時間そのものを短縮する** アプローチに進みます。同じ重さの処理でも、結果を覚えておけば 2 回目以降が劇的に速くなる、という別軸の最適化です。
