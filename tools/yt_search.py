# -*- coding: utf-8 -*-
"""유튜브 검색 결과에서 레시피별 후보 영상을 수집한다 (검색·수집 전용).

사용: python3 tools/yt_search.py [--limit N] [--out out.json]
결과: 각 레시피별 상위 후보(videoId, title, channel, duration, views, published)를 JSON으로 저장.
oembed 확인은 별도(yt_verify.py)에서 한다.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def initial_data(html):
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    if not m:
        m = re.search(r'window\["ytInitialData"\] = (\{.*?\});', html, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except Exception:
        return None


def walk_videos(node, out):
    if isinstance(node, dict):
        if "videoRenderer" in node:
            v = node["videoRenderer"]
            try:
                title = "".join(r.get("text", "") for r in v["title"]["runs"])
            except Exception:
                title = v.get("title", {}).get("simpleText", "")
            vid = v.get("videoId")
            owner = ""
            try:
                owner = v["ownerText"]["runs"][0]["text"]
            except Exception:
                owner = v.get("longBylineText", {}).get("runs", [{}])[0].get("text", "") if v.get("longBylineText") else ""
            length = v.get("lengthText", {}).get("simpleText", "")
            views = v.get("viewCountText", {}).get("simpleText", "") or str(v.get("viewCountText", {}).get("simpleText", ""))
            pub = v.get("publishedTimeText", {}).get("simpleText", "")
            badges = [b.get("metadataBadgeRenderer", {}).get("label", "") for b in v.get("badges", [])]
            out.append({"id": vid, "title": title, "channel": owner, "length": length,
                        "views": views, "published": pub, "badges": badges})
        for key, val in node.items():
            walk_videos(val, out)
    elif isinstance(node, list):
        for item in node:
            walk_videos(item, out)


def search(query):
    url = ("https://www.youtube.com/results?search_query="
           + urllib.parse.quote(query) + "&hl=ko&gl=KR")
    html = fetch(url)
    data = initial_data(html)
    vids = []
    if data:
        walk_videos(data, vids)
    seen, uniq = set(), []
    for v in vids:
        if v["id"] and v["id"] not in seen:
            seen.add(v["id"])
            uniq.append(v)
    return uniq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=42)
    ap.add_argument("--out", default="/workspace/meal-lab/work/yt_candidates.json")
    args = ap.parse_args()

    with open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8") as fp:
        data = json.load(fp)

    out = {}
    t0 = time.time()
    for i, m in enumerate(data["meals"][:args.limit]):
        q = m["name"] + " 레시피"
        if m["youtube"].get("id"):
            out[m["id"]] = {"query": q, "skip": "already", "candidates": []}
            continue
        try:
            cands = search(q)[:14]
        except Exception as e:
            print("ERR", m["id"], e, file=sys.stderr)
            cands = []
        out[m["id"]] = {"query": q, "name": m["name"], "subtitle": m["subtitle"],
                        "candidates": cands}
        print("%2d %-32s %d건" % (i + 1, m["id"], len(cands)), flush=True)
        time.sleep(0.6)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fp:
        json.dump(out, fp, ensure_ascii=False, indent=1)
    print("saved", args.out, "%.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
