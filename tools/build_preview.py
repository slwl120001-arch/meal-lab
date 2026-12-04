# -*- coding: utf-8 -*-
"""index.html + css + js(widgets·app) + meals.json + 이미지 를 한 파일(preview.html)로 묶는다.

용도
- 서버 없이 파일을 그대로 열거나 메신저로 보낼 때 (fetch 없이 동작)
- 배포 전 실제 렌더링 확인
원본은 index.html 이고, 데이터는 data/meals.json 한 곳만 고치면 된다.
레시피별 정적 페이지(recipes/*.html)는 이 파일에 들어가지 않는다 — 카드 클릭 시 앱 안에서 상세가 열린다.

이미지는 파일 경로 대신 WebP data URI 로 넣는다.
- 대표 사진: 600px 폭 · 품질 72
- 단계 컷  : 300px 폭 · 품질 70
"""
import base64
import io
import json
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = {}

DISH_W, DISH_Q = 600, 72
STEP_W, STEP_Q = 300, 70


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fp:
        return fp.read()


def data_uri(rel_path, width, quality):
    if rel_path in CACHE:
        return CACHE[rel_path]
    path = os.path.join(ROOT, rel_path)
    if not os.path.isfile(path):
        raise SystemExit("missing image: " + rel_path)
    im = Image.open(path).convert("RGB")
    h = round(im.size[1] * width / im.size[0])
    im = im.resize((width, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=quality, method=4)
    uri = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    CACHE[rel_path] = uri
    return uri


def inline_images(data):
    for meal in data["meals"]:
        img = meal.get("image")
        if img and img.get("src", "").startswith("images/"):
            img["src"] = data_uri(img["src"], DISH_W, DISH_Q)
        for step in meal.get("stepImages", []):
            if step.get("src", "").startswith("images/"):
                step["src"] = data_uri(step["src"], STEP_W, STEP_Q)
    return data


def strip_catalog(html):
    """정적 링크 카탈로그는 단일 파일에서 레시피 페이지가 없으므로 걷어낸다."""
    start = html.find("<!-- catalog:start -->")
    end = html.find("<!-- catalog:end -->")
    if start >= 0 and end > start:
        html = html[:start] + "<!-- catalog:start --><!-- catalog:end -->" + html[end + len("<!-- catalog:end -->"):]
    return html


def main():
    html = read("index.html")
    css = read("css", "style.css")
    widgets = read("js", "widgets.js")
    app = read("js", "app.js")
    analytics = read("js", "analytics.js")
    for name, code in (("widgets.js", widgets), ("app.js", app), ("analytics.js", analytics)):
        # 인라인으로 넣을 때 </script 가 들어 있으면 거기서 스크립트가 끝나 버린다.
        if "</script" in code.lower():
            raise SystemExit("inline JS 에 </script 문자열이 있어 preview.html 이 깨집니다: " + name)
    data = json.loads(read("data", "meals.json"))
    html = strip_catalog(html)
    html = html.replace(
        '<link rel="stylesheet" href="css/style.css">',
        "<style>\n" + css + "\n</style>",
    )

    data = inline_images(data)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    bootstrap = (
        "<script>\n"
        "/* 빌드 시 자동 삽입: 오류 수집 + 인라인 데이터(이미지 포함) */\n"
        "window.__errs = [];\n"
        "window.addEventListener('error', function (e) {\n"
        "  window.__errs.push(String(e.message) + ' @' + (e.filename || '') + ':' + (e.lineno || 0));\n"
        "});\n"
        "window.addEventListener('unhandledrejection', function (e) {\n"
        "  window.__errs.push('unhandledrejection: ' + String(e.reason));\n"
        "});\n"
        "(function () {\n"
        "  var orig = console.error;\n"
        "  console.error = function () {\n"
        "    window.__errs.push('console.error: ' + Array.prototype.join.call(arguments, ' '));\n"
        "    return orig.apply(console, arguments);\n"
        "  };\n"
        "})();\n"
        "window.__MEALS__ = " + payload + ";\n"
        "</script>\n"
    )
    html = html.replace('<script src="js/widgets.js" defer></script>',
                        "<script>\n" + widgets + "\n</script>")
    html = html.replace('<script src="js/analytics.js" defer></script>',
                        "<script>\n" + analytics + "\n</script>")
    html = html.replace('<script src="js/app.js" defer></script>', bootstrap + "<script>\n" + app + "\n</script>")

    out = os.path.join(ROOT, "preview.html")
    with open(out, "w", encoding="utf-8") as fp:
        fp.write(html)
    print("wrote", out, "%.2f MB" % (len(html.encode("utf-8")) / 1048576),
          "· images inlined:", len(CACHE))


if __name__ == "__main__":
    sys.exit(main())
