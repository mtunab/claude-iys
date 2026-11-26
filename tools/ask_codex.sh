#!/usr/bin/env bash
# GPT'ye ChatGPT Plus aboneliği üzerinden (Codex CLI ile) soru sorar; sadece cevabı yazdırır.
#
# Kullanım:
#   tools/ask_codex.sh "Soru metni"
#   cat dosya.py | tools/ask_codex.sh "Bu kodu incele"
#
# Gereksinim: Codex CLI kurulu ve ChatGPT hesabıyla giriş yapılmış olmalı:
#   npm install -g @openai/codex
#   codex login --device-auth
# Codex salt-okunur modda çalışır: dosyaları okuyabilir ama değiştiremez.
set -euo pipefail

if [ $# -eq 0 ]; then
  echo "Kullanım: $0 \"soru\"" >&2
  exit 1
fi

prompt="$*"
if [ ! -t 0 ]; then
  prompt="$prompt"$'\n\n'"$(cat)"
fi

out=$(mktemp)
trap 'rm -f "$out"' EXIT

codex exec --skip-git-repo-check --sandbox read-only --output-last-message "$out" "$prompt" \
  </dev/null >/dev/null 2>"$out.log" || { cat "$out.log" >&2; rm -f "$out.log"; exit 1; }
rm -f "$out.log"
cat "$out"
