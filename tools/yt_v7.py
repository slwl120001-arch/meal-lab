# -*- coding: utf-8 -*-
"""v7: 신규 레시피 유튜브 실영상 매칭 (검색 → oembed 200 확인 → data/youtube_links.json 갱신)."""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yt_search import search  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"


def oembed(vid):
    url = "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=%s&format=json" % vid
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def pick(cands, name):
    """제목이 요리명 핵심어와 겹치고, 한국어 요리 영상인 후보를 고른다."""
    words = [w for w in re.split(r"\s+", name) if len(w) >= 2]
    for c in cands:
        title = c["title"]
        if not re.search(r"[가-힣]", title):
            continue
        hit = sum(1 for w in words if w in title)
        if hit >= max(1, len(words) - 1):
            return c
    return None


def main():
    data = json.load(open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8"))
    yt = json.load(open(os.path.join(ROOT, "data", "youtube_links.json"), encoding="utf-8"))
    todo = [m for m in data["meals"] if m["id"] not in yt]
    print("대상", len(todo), "종")
    for i, m in enumerate(todo):
        got = None
        for q in (m["name"] + " 레시피", m["name"] + " 만드는 법"):
            try:
                cands = search(q)
            except Exception as e:  # noqa: BLE001
                print("! search", m["id"], e)
                cands = []
            for c in cands[:10]:
                if not c.get("id"):
                    continue
                try:
                    info = oembed(c["id"])
                except Exception:  # noqa: BLE001
                    continue
                if info.get("title"):
                    got = {"id": c["id"], "title": info["title"], "channel": info.get("author_name", ""),
                           "query": q, "ok": True}
                    break
            if got:
                break
            time.sleep(1.0)
        if got:
            yt[m["id"]] = got
            print("%2d ok  %-30s %s | %s" % (i + 1, m["id"], got["id"], got["title"][:50]), flush=True)
        else:
            print("%2d --  %-30s" % (i + 1, m["id"]), flush=True)
        json.dump(yt, open(os.path.join(ROOT, "data", "youtube_links.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        time.sleep(0.8)
    print("총", len(yt), "종")


if __name__ == "__main__":
    main()
