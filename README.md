# Exam Alerts (GPSC, UPSC, SSC, Bank)

1. GitHub पर नया **Public** repository `exam-alerts` बनाएँ।
2. `check.py`, `sites.json`, `README.md` अपलोड करें।
3. Add file > Create new file में नाम `.github/workflows/check.yml` लिखकर check.yml का कोड पेस्ट करें।
4. Actions > Exam alerts > Run workflow चलाएँ। पहली बार सिर्फ़ रिकॉर्ड बनता है, अलर्ट नहीं आता।
5. Repository में Watch > All Activity चुनें, ताकि नए issue का ईमेल आए।

## Telegram (वैकल्पिक)
@BotFather से bot बनाएँ, उसे एक संदेश भेजें, फिर
`https://api.telegram.org/bot<TOKEN>/getUpdates` से chat id लें।
Settings > Secrets and variables > Actions में `TELEGRAM_TOKEN` और `TELEGRAM_CHAT_ID` जोड़ें।
