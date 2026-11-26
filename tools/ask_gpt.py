#!/usr/bin/env python3
"""Claude'un (veya senin) terminalden GPT'ye soru sormasını sağlayan küçük köprü.

Kullanım:
    python3 tools/ask_gpt.py "Soru metni"
    cat dosya.py | python3 tools/ask_gpt.py "Bu kodu incele"
    python3 tools/ask_gpt.py --model gpt-5 --system "Kısa cevap ver" "Soru"
    python3 tools/ask_gpt.py --list-models

API anahtarı:
    - Claude Code bulut oturumunda anahtar ağ proxy'si tarafından otomatik eklenir,
      betiğin anahtarı bilmesine gerek yoktur.
    - Kendi bilgisayarında çalıştırırken OPENAI_API_KEY ortam değişkenini ayarla.
Model:
    --model ile veya OPENAI_MODEL ortam değişkeniyle seçilir.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

API_BASE = "https://api.openai.com/v1"
DEFAULT_MODEL = os.environ.get("OPENAI_MODEL", "gpt-5")


def _request(method, path, payload=None):
    # Bulut oturumunda proxy bu başlığı gerçek anahtarla değiştirir.
    key = os.environ.get("OPENAI_API_KEY", "proxy-injected")
    req = urllib.request.Request(
        API_BASE + path,
        method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        sys.exit(f"OpenAI API hatası {e.code}: {body}")
    except urllib.error.URLError as e:
        sys.exit(f"Bağlantı hatası: {e.reason}")


def list_models():
    data = _request("GET", "/models")
    for m in sorted(x["id"] for x in data.get("data", [])):
        print(m)


def ask(prompt, model, system=None):
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    data = _request("POST", "/chat/completions", {"model": model, "messages": messages})
    print(data["choices"][0]["message"]["content"])
    usage = data.get("usage") or {}
    if usage:
        print(
            f"\n[model: {data.get('model', model)} | "
            f"girdi: {usage.get('prompt_tokens')} token, çıktı: {usage.get('completion_tokens')} token]",
            file=sys.stderr,
        )


def main():
    p = argparse.ArgumentParser(description="Terminalden GPT'ye soru sor.")
    p.add_argument("prompt", nargs="?", help="Soru metni")
    p.add_argument("--model", default=DEFAULT_MODEL, help=f"Model adı (varsayılan: {DEFAULT_MODEL})")
    p.add_argument("--system", help="İsteğe bağlı sistem talimatı")
    p.add_argument("--list-models", action="store_true", help="Erişilebilen modelleri listele")
    args = p.parse_args()

    if args.list_models:
        list_models()
        return

    # stdin'den gelen içerik (ör. bir dosya) soruya eklenir.
    piped = "" if sys.stdin.isatty() else sys.stdin.read()
    prompt = "\n\n".join(x for x in (args.prompt, piped) if x)
    if not prompt.strip():
        p.error("Bir soru yaz ya da stdin üzerinden içerik gönder.")
    ask(prompt, args.model, args.system)


if __name__ == "__main__":
    main()
