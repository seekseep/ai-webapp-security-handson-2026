#!/usr/bin/env bash
# レクチャーのプロジェクトをコピーして、新しいレクチャーのディレクトリを作る。
#
#   tools/copy-lecture.sh sections/01-environment/01-environment sections/02-auth/04-xxx
#
# コピーするのは git の追跡ファイルと、未追跡だが .gitignore されていないファイルだけ
# （node_modules/ dist/ .env などは入らない）。教材ファイル（LECTURE.md・README.md・images/・docs/・demos/・generated/）は
# 節ごとに書くのでコピーしない。このリポジトリでは 01-environment をコピーしてから、その節の問題を仕込む。
set -euo pipefail
from="${1:?from}"
to="${2:?to}"
cd "$(git rev-parse --show-toplevel)"
mkdir -p "$to"
git ls-files -z --cached --others --exclude-standard -- "$from" \
  | while IFS= read -r -d '' f; do
      rel="${f#"$from"/}"
      case "$rel" in
        LECTURE.md|README.md|images/*|docs/*|demos/*|generated/*) continue ;;
      esac
      [ -e "$f" ] || continue
      mkdir -p "$to/$(dirname "$rel")"
      cp -p "$f" "$to/$rel"
    done
echo "copied $from -> $to"
