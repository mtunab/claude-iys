#!/usr/bin/env bash
# GPT'ye ChatGPT Plus aboneliği üzerinden (Codex CLI ile) soru sorar; sadece cevabı yazdırır.
#
# Kullanım:
#   tools/ask_codex.sh "Soru metni"                 # yeni sohbet (önceki hiçbir şeyi hatırlamaz)
#   tools/ask_codex.sh --continue "Devam sorusu"    # son sohbete devam eder (bağlamı hatırlar)
#   cat dosya.py | tools/ask_codex.sh "Bu kodu incele"
#
# Codex, çalıştığı klasördeki AGENTS.md dosyasını otomatik okur; proje açıklamasını oraya koy.
#
# Gereksinim: Codex CLI kurulu ve ChatGPT hesabıyla giriş yapılmış olmalı:
#   npm install -g @openai/codex
#   codex login --device-auth
# Codex salt-okunur modda çalışır: dosyaları okuyabilir ama değiştiremez.
set -euo pipefail

cmd=(codex exec)
if [ "${1:-}" = "--continue" ] || [ "${1:-}" = "-c" ]; then
  cmd=(codex exec resume --last)
  shift
fi

if [ $# -eq 0 ]; then
  echo "Kullanım: $0 [--continue] \"soru\"" >&2
  exit 1
fi

prompt="$*"
if [ ! -t 0 ]; then
  prompt="$prompt"$'\n\n'"$(cat)"
fi

out=$(mktemp)
trap 'rm -f "$out"' EXIT

# Not: resume, ilk oturumun sandbox ayarını (read-only) devralır.
sandbox=(--sandbox read-only)
[ "${cmd[2]:-}" = "resume" ] && sandbox=()
"${cmd[@]}" --skip-git-repo-check "${sandbox[@]}" --output-last-message "$out" "$prompt" \
  </dev/null >/dev/null 2>"$out.log" || { cat "$out.log" >&2; rm -f "$out.log"; exit 1; }
rm -f "$out.log"
cat "$out"
