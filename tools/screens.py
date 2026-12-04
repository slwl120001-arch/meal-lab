# -*- coding: utf-8 -*-
"""화면 캡처만 빠르게 (개발용).

python3 tools/screens.py [--only index|detail|recipe|hub] [--scheme light|dark]
"""
import argparse
import functools
import http.server
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.dirname(ROOT)
OUT = os.path.join(WS, "browser")


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    ap.add_argument("--scheme", default="light")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    httpd, port = serve()
    base = "http://127.0.0.1:%d/" % port
    shots = [
        ("index", base, ".cards .card", 390, 844, 2, "v3_index_mobile.png"),
        ("index", base, ".cards .card", 1280, 860, 1, "v3_index_pc.png"),
        ("detail", base + "?dish=tofu-braised", ".detail .dish__name", 390, 844, 2, "v3_detail_mobile.png"),
        ("detail", base + "?dish=tofu-braised", ".detail .dish__name", 1280, 860, 1, "v3_detail_pc.png"),
        ("recipe", base + "recipes/chicken-seaweed-soup.html", ".recipe__name", 390, 844, 2, "v3_recipe_mobile.png"),
        ("recipe", base + "recipes/chicken-seaweed-soup.html", ".recipe__name", 1280, 860, 1, "v3_recipe_pc.png"),
        ("hub", base + "situations/high-protein.html", ".hub__head h1", 390, 844, 2, "v3_hub_mobile.png"),
        ("hub", base + "equipment/airfryer.html", ".hub__head h1", 1280, 860, 1, "v3_hub_pc.png"),
    ]
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox", "--font-render-hinting=none"])
            for kind, url, sel, w, h, scale, name in shots:
                if args.only and kind != args.only:
                    continue
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale,
                                          color_scheme=args.scheme, locale="ko-KR")
                page = ctx.new_page()
                page.on("console", lambda m: errors.append("console:" + m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
                page.on("response", lambda r: errors.append("%d %s" % (r.status, r.url)) if r.status >= 400 else None)
                page.goto(url, wait_until="load")
                page.wait_for_selector(sel, timeout=8000)
                page.wait_for_timeout(500)
                path = os.path.join(OUT, name)
                page.screenshot(path=path)
                print("shot", name, page.evaluate("document.documentElement.scrollWidth") , "px wide")
                ctx.close()
            browser.close()
    finally:
        httpd.shutdown()
    print("errors:", errors[:6])


if __name__ == "__main__":
    main()
