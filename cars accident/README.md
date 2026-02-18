# Accident Simulator Demo

This is a standalone demo page for the Vehicle Crash Detection prototype. It simulates an impact event, shows a 10-second "Are you okay?" countdown, fetches IP-based location, and displays mock alerts (SMS and call) with a Google Maps link.

How to run

1. Open the file `web.html` in your browser (double-click or right-click -> Open with).
2. Or run a simple local server from the project folder and open the page:

```powershell
cd "c:\Users\KRISHAN CHOUDHARY\Desktop\cars accident"
python -m http.server 8000
# then open http://localhost:8000/web.html
```

Usage

- Click **Simulate Crash** or press `C` to trigger the 10s countdown.
- Click **I'm Okay — Cancel Alert** or press `Y` to cancel.
- Let the countdown expire or click **Send Alerts Now** to see mock SMS and call logs.

Notes

- Location is obtained via `https://ipapi.co/json/` and may be approximate.
- This page is a frontend-only demonstration; it does not send real SMS or calls.
- To integrate with the Python backend (`main2.py`), I can add a small Flask endpoint — tell me if you want that.
