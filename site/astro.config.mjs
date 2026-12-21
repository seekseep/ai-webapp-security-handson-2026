import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import handsonKit from 'handson-kit';

const repoUrl = 'https://github.com/seekseep/ai-webapp-security-handson-2026';

export default defineConfig({
  site: 'https://seekseep.github.io',
  base: '/ai-webapp-security-handson-2026',
  trailingSlash: 'always',
  integrations: [
    starlight({
      plugins: [
        handsonKit({
          repo: repoUrl,
          lectureAssets: ['docs/'],
          // アニメ GIF は大きすぎて画像の最適化で落ちるので、そのまま配る
          publicAssets: ['write-cookie.gif'],
          // handsondo.dev にも同じ教材があるので、検索エンジンにはそちらを本物と伝える
          canonicalSite: 'https://handsondo.dev',
        }),
      ],
      title: 'Webアプリケーションのセキュリティ入門',
      description:
        'Web アプリケーションのセキュリティとパフォーマンスを手を動かして学ぶハンズオン教材',
      locales: {
        root: { label: '日本語', lang: 'ja' },
      },
      sidebar: [
        { label: 'はじめに', link: '/' },
        {
          // セットアップ用ページ（sections/*.md）。使わないスタックのページ（例:
          // Cloudflare 系なら DOCKER.md / HOST.md）を消したら、ここのリンクも削る。
          label: 'セットアップ',
          items: [
            { label: 'Docker コンテナ', link: '/docker/' },
            { label: 'ホストマシン', link: '/host/' },
            { label: '開発ツール', link: '/tools/' },
          ],
        },
        // レクチャーのセクションを追加したらここに足す。
        // Starlight v0.39+ では autogenerate を items 配列に入れる（label と autogenerate を同階層に書けない）。
        { label: '01. 環境構築', items: [{ autogenerate: { directory: '01-environment' } }] },
        { label: '02. 認証・認可', items: [{ autogenerate: { directory: '02-auth' } }] },
        { label: '03. インジェクション', items: [{ autogenerate: { directory: '03-injection' } }] },
        { label: '04. パフォーマンス', items: [{ autogenerate: { directory: '04-performance' } }] },
        // 日本法上の注意（sections/LEGAL.md）。セクションを足したら、この上に足す。
        { label: '注意事項', link: '/legal/' },
      ],
    }),
  ],
});
