---
title: 不十分な認証
docs: true
---

# 不十分な認証

![不十分な認証](./images/00-thumbnail.svg)

ログイン状態の保持に Cookie の `user_id` を直書きしている、**サーバーが Cookie の値そのものを認証情報として信用してしまっている** 状態を題材にします。

一般ユーザー (`tanaka@example.com`) でログインしたあと、[DevTools](https://developer.chrome.com/docs/devtools/open?hl=ja) で `user_id` Cookie の値を `1` に書き換えてリロードするだけで、管理者 (`admin@example.com`) に化けて `/admin` まで開けてしまいます。パスワードも何も知らないまま、です。

該当箇所は [app/middleware/session.js](./app/middleware/session.js) と [app/routes/auth.js](./app/routes/auth.js) で、サーバー側ストアを持たず、Cookie の値をそのまま `currentUser` を引くキーとして使っている構造になっています。「クライアントが書き換えられる値をサーバーが信用してよいか」という認証設計の根本に直結する、最もシンプルな失敗例を扱います。

リポジトリを取得していない人は、この節のアプリだけをここからダウンロードできます。

:::download
[この節を始めるときのファイル](./project.zip)
:::

## TODO

1. 自分のアカウント (`tanaka@example.com` / `password`) でログインしたあと、ブラウザの DevTools から Cookie `user_id` を `1` に書き換えてリロードし、`admin@example.com` に化けて管理画面に入れることを確認する
2. 該当コードを読み、**なぜ突破できるのか** を説明できるようにする
3. サーバー側ストア + ランダム session_id（httpOnly Cookie）方式に直し、同じ攻撃が通らないことを確認する

## 学ぶこと

ログイン状態の保持を「クライアントが見える値」で行うと、攻撃者は DevTools で値を書き換えるだけで他人になりすませます。本章は **「サーバーが信用してよい値とは何か」** を考える出発点です。

この章で身につけたい観点は次の3つです。

- **クライアントから見える Cookie はクライアントが書き換え可能** であること
- **「サーバー側で持っている情報を引くキー」** と **「サーバーが直接信用する値」** の決定的な違い
- 一般的な対策である **サーバーサイドセッション・署名 Cookie・JWT** の3方式の住み分け

## 説明

### TODO 1: Cookie 書き換えで管理者に化ける

1. `tanaka@example.com` / `password` でログインする
2. DevTools を開く（Chrome なら **Application** タブ／Firefox なら **Storage** タブ）→ Cookies → `http://localhost:3000`
3. `user_id` Cookie の値を `1` に書き換えてリロードする
4. ヘッダーに表示される名前が「管理者」に変わり、`/admin` が開けてしまう

![クッキーの書き換え](docs/write-cookie.gif)

### TODO 2: なぜ通ってしまうのか

該当箇所は [app/middleware/session.js](./app/middleware/session.js) です。サーバー側ストアが存在せず、`session.userId` の getter は単に Cookie を読んでいるだけです。

```js
get userId() {
  const v = getCookie(c, 'user_id');
  return v ?? null;
}
```

[app/middleware/auth.js](./app/middleware/auth.js) の `currentUser` は `session.userId` を使って users テーブルを引いています。

```js
const session = c.get('session');
if (session?.userId) {
  const user = db.prepare('SELECT id, name, email, role FROM users WHERE id = ?').get(session.userId);
  c.set('user', user || null);
}
```

DB を引いてはいますが、**引くキー自体がクライアントから自由に書き換えられる値** です。要は **「自称」を信用している** だけで、認証として成立していません。

ログイン処理 [app/routes/auth.js](./app/routes/auth.js) も `session.userId = user.id;` という形で、setter 経由で `user_id` Cookie を発行しています。中身が「ユーザー ID 直書きの Cookie」である以上、攻撃者は DevTools でそれを別の ID に書き換えるだけで終わりです。

### TODO 3: サーバーサイドセッションに直す

修正の方向は **「Cookie にはランダムな ID だけを置き、ユーザーの実態はサーバー側ストアに持つ」** です。Cookie が書き換えられても、サーバー側ストアに存在しない ID なら未ログイン扱いになります。

次の4ステップで進めます。

1. `scripts/init.js` に **`sessions` テーブル** を追加する
2. `app/middleware/session.js` を **サーバー側ストア方式に書き換える**
3. `npm run database:init` で **テーブルを作成する**
4. ブラウザで **動作確認** する

#### Step 1: `sessions` テーブルを追加する

`scripts/init.js` の末尾に、次のテーブル定義を追加してください。Cookie に乗せる `session_id` をキーに、ユーザー情報などを JSON 文字列で保持し、`expires_at` で失効時刻を管理する設計です。

```sql
CREATE TABLE IF NOT EXISTS sessions (
  id TEXT PRIMARY KEY,
  data TEXT NOT NULL DEFAULT '{}',  -- JSON: { userId, ... }
  expires_at INTEGER NOT NULL        -- UNIX秒
)
```

#### Step 2: ミドルウェアを書き換える

`app/middleware/session.js` を、次のコードに置き換えます（01-environment と同じ実装です）。「Cookie の値そのものを読むだけ」だった現状の実装を、「サーバー側ストアを引くキーだけを Cookie に置く」実装に直しています。

```js
import { getCookie, setCookie, deleteCookie } from 'hono/cookie';
import crypto from 'crypto';
import db from '../db.js';

const ONE_DAY_SEC = 60 * 60 * 24;
const nowSec = () => Math.floor(Date.now() / 1000);

export function sessionMiddleware() {
  return async (c, next) => {
    const sessionId = getCookie(c, 'session_id');
    let session;

    if (sessionId) {
      const row = db
        .prepare('SELECT data FROM sessions WHERE id = ? AND expires_at > ?')
        .get(sessionId, nowSec());
      if (row) session = { id: sessionId, ...JSON.parse(row.data) };
    }

    if (!session) {
      session = { id: crypto.randomUUID() };
      db
        .prepare('INSERT INTO sessions (id, data, expires_at) VALUES (?, ?, ?)')
        .run(session.id, '{}', nowSec() + ONE_DAY_SEC);
      setCookie(c, 'session_id', session.id, {
        httpOnly: true,
        path: '/',
        maxAge: ONE_DAY_SEC,
      });
    }

    c.set('session', session);
    await next();

    // ルート内で変更された session を DB に書き戻す
    const { id, ...data } = c.get('session');
    db
      .prepare('UPDATE sessions SET data = ? WHERE id = ?')
      .run(JSON.stringify(data), id);
  };
}

export function destroySession(c) {
  const session = c.get('session');
  if (session) {
    db
      .prepare('DELETE FROM sessions WHERE id = ?')
      .run(session.id);
    deleteCookie(c, 'session_id', { path: '/' });
  }
}
```

ポイントは次の3点です。

- Cookie に入れるのは `session_id` という **ランダム UUID** だけ。ユーザー ID は載せない
- サーバー側 `sessions` テーブルで `sessionId → { userId, ... }` を保持し、`session.userId` への代入はミドルウェア末尾の `UPDATE` で DB に書き戻す
- Cookie には `httpOnly: true` を付け、JS からのアクセスを塞ぐ

#### Step 3: テーブルを作成する

`scripts/init.js` を編集したので、テーブルを作り直します。

```bash
npm run database:init
```

Docker で動かしている場合は次のとおりです。

```bash
docker compose exec app npm run database:init
```

`CREATE TABLE IF NOT EXISTS` なので既存の `users` / `articles` / `comments` テーブルとそのデータは保持されます。

#### Step 4: 動作確認

ブラウザで次の3点を確認してください。

1. ログインすると Cookie が `session_id` という UUID 1個だけになっていること
2. その値を `1` に書き換えてリロードしても、サーバーの `sessions` テーブルにそんな ID は無いので未ログイン扱いになること
3. ログアウトすると `session_id` Cookie が消え、サーバー側 `sessions` テーブルのレコードも削除されること

---

## 補足: 攻撃の種類を切り分ける

セッションまわりの攻撃は **「自分のセッションを偽る」** 系と **「他人のセッションを乗っ取る」** 系の2つに大きく分かれます。それぞれ防ぎ方が違うので、混ぜずに考えてください。

### 自分のセッションを偽る攻撃（本レクチャーの対応範囲）

攻撃者が自分のブラウザの DevTools を開き、Cookie の値を別のユーザーのものに書き換えてリクエストを送る攻撃です。本レクチャーで実演したのがまさにこれで、`user_id=1` に書き換えるだけで管理者に化けられました。

これは **「サーバーが Cookie の値そのものを信用している」** ことが原因なので、対策は **「Cookie にはランダムな ID だけを置き、ユーザーの実態はサーバー側で持つ」** ことです。Cookie を書き換えても、サーバー側ストアに該当 ID が無ければ未ログイン扱いになります。本レクチャーの TODO 3 で対応したのはこの問題です。

### 他人のセッション ID を盗み出す攻撃（`httpOnly` で防ぐもの）

サーバーサイドセッションに直しても、Cookie の中身（ランダムな session_id）を **他人のブラウザから盗まれて** しまえば、攻撃者はその ID をそのまま自分のブラウザに貼り付けて被害者になりすませます。盗む手段の代表が XSS で、`document.cookie` から JS で Cookie を読み取られます。

これを防ぐのが `httpOnly` フラグです。`httpOnly` を付けると JS から `document.cookie` で読み書きできなくなるので、XSS で Cookie を抜かれにくくなります。

注意点として、`httpOnly` は **「JS から Cookie を盗まれない」** ためのフラグであって、**「DevTools の Cookie エディタで書き換えられない」** ためのものではありません。本レクチャーの最初の攻撃（自分のセッションを偽る）は `httpOnly` が付いていても通ります。役割を取り違えないでください。


## 補足: クッキーについて

![リクエストとレスポンス](./docs/request-and-response.png)

![クッキーの設定](./docs/set-cookie-with-response.png)

![クッキーの送信](./docs/update-cookie-without-response.png)

## 補足: セッションの管理方法

ログイン状態を持たせる方式は実務では主に3つです。どれを選んでも **「クライアントが書き換えられる値をサーバーが信用しない」** という大原則は変わりません。

- **サーバーサイドセッション**
- **署名 Cookie**
- **JWT**

### サーバーサイドセッション

![server side session](./docs/server-side-session.png)

**仕組み**
Cookie にはランダムな `session_id`（UUID 等）だけを置き、ユーザー情報は `sessionId → { userId, ... }` の形でサーバー側ストアに持つ。リクエストごとに Cookie の `session_id` をキーにストアを引き、該当行があればその中身でユーザーを特定する。ストアには Redis / Memcached / RDB の `sessions` テーブルなどを使う。

**解決する課題**
本レクチャーで扱った「Cookie の値そのものを信用してしまう」問題を直接解決する。Cookie が書き換えられてもストアに該当 ID が無ければ未ログイン扱いになり、ログアウト時はストアから1行消すだけで **即座に失効** できる。

**制約**
全リクエストでストア参照が発生するため、ストアの可用性とレイテンシがそのままアプリの応答性能に効く。複数台にスケールアウトする場合は **ストアを共有** する必要があり、Redis などの外部ストアを別途運用するコストがかかる。

### 署名 Cookie

![署名クッキー](./docs/signed-cookie.png)

**仕組み**
Cookie に **状態そのもの**（`user_id` など）を載せ、サーバー秘密鍵で計算した **HMAC 署名** を一緒に付ける。受信時は同じ秘密鍵で HMAC を再計算し、付いてきた署名と一致するかだけを見る。秘密鍵を知らない攻撃者は正しい署名を作れないので、`user_id=1` のように中身を書き換えても検証で弾かれる。

**解決する課題**
**セッションストアが完全に不要** になる。サーバーが保持するのは秘密鍵だけで、`sessionId → 中身` を引くための Redis や SQLite の `sessions` テーブルを置かなくてよい。各サーバーが独立に検証できるので水平スケールアウトしてもストア共有を考えずに済み、**ステートレス構成** と相性が良い。

**制約**
署名は秘密鍵が漏れない限り正しいまま=ログアウトしても無効化できないので **失効が難しい**。失効を実装するなら結局「失効済み ID のブロックリスト」を Redis に持つ羽目になる。また Cookie サイズ上限 〜4KB に縛られ、中身は読める（署名≠暗号化）ため秘匿情報は載せられない。

### JWT

![JWT](./docs/jwt.png)

**仕組み**
**JSON Web Token**（RFC 7519）。署名 Cookie の発想を JSON ベースで規格化したもので、`Header.Payload.Signature` の3パートを `.` で連結した文字列を使う。Cookie だけでなく `Authorization: Bearer ...` ヘッダーに載せて送ることも多く、署名アルゴリズム（HS256・RS256 など）は Header に明記される。

**解決する課題**
署名 Cookie の発想を **Cookie 以外のチャネル** に広げる。フロント分離 SPA・モバイルアプリ・マイクロサービス間認証など Cookie が使えない場面でも、署名検証によるステートレス認証ができる。OAuth 2.0 のアクセストークンや OpenID Connect の ID トークンの実体も JWT で、認証基盤との連携が標準化されている。

**制約**
署名 Cookie と同じく **失効が難しい**。実務では有効期限を短く（例: 5〜15 分）し、**リフレッシュトークン** とセットで使うのが前提で、リフレッシュ側はサーバー側ストアで管理するため完全ステートレスにはならない。`alg=none` 受理などの実装ミス脆弱性も多く、自前実装は避けて検証済みライブラリを使うのが鉄則。


## 補足: 本番ではセッションストアにインメモリ DB を使う

本教材では学習環境を増やしたくないので **SQLite の `sessions` テーブル** をストアとして使いましたが、本番では **Redis や Memcached** のような **インメモリ KVS** を使うのが定石です。理由は次のとおりです。

- セッションはほぼ全リクエストで read/write が発生するので、ディスクベースの RDB だとボトルネックになりやすい
- インメモリなら μs オーダーで読み書きでき、レイテンシ要件を満たしやすい
- **TTL（有効期限切れで自動削除）** の仕組みが組み込みで用意されているので、`expires_at` を見ながら自前で掃除する必要が無い
- 複数台にスケールアウトしてもストアを共有しやすい

たとえば Express の `express-session` も標準ストアは MemoryStore（プロセスローカル・本番不可）で、本番では **`connect-redis`** などのアダプタを組み合わせて Redis にセッションを置くのが定番です。Rails も `cache_store` をセッションストアに使う場合は Redis / Memcached バックエンドが選ばれます。

## 次の章へ

不十分な認証を直したら、次の章 [02-auth/03-broken-authorization](../03-broken-authorization/) に進みましょう。「認証は通ったけど他人のリソースにアクセスできてしまう」ケースを扱います。
