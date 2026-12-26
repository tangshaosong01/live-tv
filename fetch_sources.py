# -*- coding: utf-8 -*-
"""下载各直播源到当前目录（GitHub Actions 内运行，runner 可直连 raw.githubusercontent.com）。"""
import os
import urllib.request

SRC = {
    "guovin.m3u": [
        "https://raw.githubusercontent.com/Guovin/iptv-api/gd/output/result.m3u",
    ],
    "bjzhou.m3u": [
        "https://raw.githubusercontent.com/bjzhou/iptv-collector/output/iptv.m3u",
    ],
    "zilong.m3u": [
        "https://raw.githubusercontent.com/zilong7728/Collect-IPTV/refs/heads/main/best_sorted.m3u",
    ],
    "bestfan.m3u": [
        "https://raw.githubusercontent.com/best-fan/iptv-sources/master/cn_all.m3u8",
    ],
    "vbskycn.m3u": [
        "https://raw.githubusercontent.com/vbskycn/iptv/refs/heads/master/tv/iptv4.m3u",
    ],
    "yuechan.m3u": [
        "https://raw.githubusercontent.com/YueChan/Live/main/IPTV.m3u",
    ],
    "bjtxt.m3u": [
        "https://raw.githubusercontent.com/bjzhou/iptv-collector/output/iptv.txt",
    ],
}

BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    for name, urls in SRC.items():
        ok = False
        for u in urls:
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (live-m3u-bot)"})
                data = urllib.request.urlopen(req, timeout=90).read()
                if len(data) > 5000:
                    with open(os.path.join(BASE, name), "wb") as f:
                        f.write(data)
                    print("ok  ", name, len(data), "bytes")
                    ok = True
                    break
                else:
                    print("small", name, u, len(data))
            except Exception as e:
                print("fail", name, u, e)
        if not ok:
            print("MISS", name, "- keep old file if any")


if __name__ == "__main__":
    main()
