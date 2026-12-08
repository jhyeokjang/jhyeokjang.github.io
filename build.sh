#!/usr/bin/env bash
# Cloudflare 빌드 서버에서 Hugo를 받아서 사이트를 빌드하는 스크립트
set -euo pipefail

HUGO_VERSION=0.171.2   # 로컬에서 쓰는 버전(hugo version)과 맞추기

mkdir -p "${HOME}/.local/hugo"
curl -sLJO "https://github.com/gohugoio/hugo/releases/download/v${HUGO_VERSION}/hugo_${HUGO_VERSION}_linux-amd64.tar.gz"
tar -C "${HOME}/.local/hugo" -xf "hugo_${HUGO_VERSION}_linux-amd64.tar.gz"
rm "hugo_${HUGO_VERSION}_linux-amd64.tar.gz"
export PATH="${HOME}/.local/hugo:${PATH}"

hugo version
hugo --gc --minify
