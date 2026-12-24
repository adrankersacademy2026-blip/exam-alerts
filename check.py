import json, os, sys, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

KEYWORDS = ["recruit", "notification", "notice", "advertisement", "advt", "exam", "result",
            "admit", "call letter", "vacanc", "apply", "interview", "answer key", "schedule",
            "corrigendum", "भर्ती", "परीक्षा", "ભરતી", "પરીક્ષા", "જાહેરાત", "પરિણામ"]
STATE = Path("seen.json")

# हर लिंक और टेबल/लिस्ट की हर पंक्ति पढ़ता है
JS = """() => [...document.querySelectorAll('a, tr, li')].map(e => ({
  text: (e.innerText || '').replace(/\\s+/g, ' ').trim(),
  url: e.href || (e.querySelector('a') || {}).href || location.href
}))"""

def fetch(page, url):
    page.goto(url, timeout=60000, wait_until="domcontentloaded")
    page.wait_for_timeout(8000)
    items = {}
    for i in page.evaluate(JS):
        t = i["text"]
        if 12 <= len(t) <= 300 and any(k in t.lower() for k in KEYWORDS):
            items[f'{t} | {i["url"]}'] = i
    return items

def post(url, data, headers=None):
    req = urllib.request.Request(url, json.dumps(data).encode(),
                                 {"Content-Type": "application/json", **(headers or {})})
    urllib.request.urlopen(req, timeout=30).read()

def notify(name, items):
    owner = os.environ["GITHUB_REPOSITORY_OWNER"]
    for n in range(0, len(items), 8):
        lines = "\n\n".join(f'• {i["text"]}\n{i["url"]}' for i in items[n:n + 8])
        post(f'https://api.github.com/repos/{os.environ["GITHUB_REPOSITORY"]}/issues',
             {"title": f"{name}: नया अपडेट", "body": f"@{owner}\n\n{lines}"},
             {"Authorization": f'Bearer {os.environ["GITHUB_TOKEN"]}'})
        token, chat = os.getenv("TELEGRAM_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
        if token and chat:
            post(f"https://api.telegram.org/bot{token}/sendMessage",
                 {"chat_id": chat, "text": f"{name}\n\n{lines}"[:4000]})

def main():
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    sites = json.loads(Path("sites.json").read_text())
    failed = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for site in sites:
            name = site["name"]
            page = browser.new_page()
            try:
                items = fetch(page, site["url"])
                if not items:
                    raise RuntimeError("कोई आइटम नहीं मिला")
                if name in state:  # पहली बार सिर्फ़ रिकॉर्ड बनता है
                    new = [v for k, v in items.items() if k not in state[name]]
                    if new:
                        notify(name, new)
                state[name] = list(dict.fromkeys(state.get(name, []) + list(items)))[-3000:]
                STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1))
                print(f"OK {name}: {len(items)}")
            except Exception as e:
                failed.append(name)
                print(f"::warning::{name} failed: {e}")
            finally:
                page.close()
        browser.close()
    if failed:
        sys.exit("जाँच विफल: " + ", ".join(failed))

if __name__ == "__main__":
    main()
