# -*- coding: utf-8 -*-
"""合并多个直播源 m3u/txt 为一个精简 m3u：去重、按频道归一化、限制每频道线路数、分组排序。"""
import os, re, sys, json

BASE = os.path.dirname(os.path.abspath(__file__))

# 源优先级：数字越小越优先
SOURCES = [
    ("guovin.m3u", 1),
    ("bjzhou.m3u", 2),
    ("bestfan.m3u", 3),
    ("zilong.m3u", 4),
    ("vbskycn.m3u", 5),
    ("yuechan.m3u", 6),
    ("bjtxt.m3u", 7),   # TXT 格式
]
MAX_PER_CHANNEL = 3
EPG = "https://epg.zbds.top/index.php"

DROP_WORDS = ["测试", "test", "加群", "QQ群", "微信", "广告", "福利", "公告", "备用站", "推广"]

def norm_key(name: str) -> str:
    s = name.upper()
    s = s.replace("CCTV-", "CCTV").replace("CCTV_", "CCTV").replace("CCTV ", "CCTV")
    s = re.sub(r"CCTV(\d+)\+", r"CCTV\1PLUS", s)
    s = re.sub(r"[\s\-_·•\.]+", "", s)
    s = re.sub(r"(高清|超清|标清|蓝光|超高清|原画|HD|FHD|UHD|SD|4K|8K|1080P|720P|2160P|50FPS|25FPS|60FPS|HEVC|H265|H264)", "", s)
    return s

def parse_m3u(path):
    items = []
    try:
        txt = open(path, encoding="utf-8", errors="ignore").read()
    except Exception:
        return items
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    if "#EXTM3U" in txt or "#EXTINF" in txt:
        cur = None
        for ln in lines:
            if ln.startswith("#EXTINF"):
                name = ln.split(",", 1)[1].strip() if "," in ln else ""
                tvg_name = ""
                m = re.search(r'tvg-name="([^"]*)"', ln)
                if m: tvg_name = m.group(1).strip()
                logo = ""
                m = re.search(r'tvg-logo="([^"]*)"', ln)
                if m: logo = m.group(1).strip()
                group = ""
                m = re.search(r'group-title="([^"]*)"', ln)
                if m: group = m.group(1).strip()
                cur = {"name": name, "tvg_name": tvg_name, "logo": logo, "group": group}
            elif ln.startswith("#"):
                continue
            elif cur is not None:
                cur["url"] = ln
                items.append(cur)
                cur = None
    else:
        # TXT 格式: 名称,url  以及  xxx,#genre#
        for ln in lines:
            if "," not in ln:
                continue
            name, url = ln.rsplit(",", 1)
            name, url = name.strip(), url.strip()
            if url.startswith("#genre#"):
                continue
            if not re.match(r'^(https?|rtmp|rtsp|p3p|mitv)://', url, re.I):
                continue
            items.append({"name": name, "tvg_name": "", "logo": "", "group": "", "url": url})
    return items

def clean_name(it):
    n = it["tvg_name"] or it["name"]
    n = re.sub(r"\s+", " ", n).strip()
    return n

from grouping import group_of

def cctv_order(name: str) -> int:
    u = name.upper()
    m = re.search(r"CCTV(\d+)", u)
    if m:
        return int(m.group(1))
    if "CCTV" in u:
        return 60
    return 99

def main():
    records = []
    stats = {}
    for fn, prio in SOURCES:
        p = os.path.join(BASE, fn)
        if not os.path.exists(p):
            continue
        items = parse_m3u(p)
        stats[fn] = len(items)
        for it in items:
            nm = clean_name(it)
            if not nm or len(nm) > 40:
                continue
            if any(w.lower() in nm.lower() for w in DROP_WORDS):
                continue
            url = it["url"]
            if not re.match(r'^(https?|rtmp|rtsp|p3p|mitv)://', url, re.I):
                continue
            records.append({**it, "clean": nm, "key": norm_key(nm), "prio": prio})

    # 组内去重 + 限制线路
    by_key = {}
    seen_urls = set()
    for r in sorted(records, key=lambda x: (x["prio"], 0 if x["logo"] else 1)):
        if r["url"] in seen_urls:
            continue
        bucket = by_key.setdefault(r["key"], [])
        if len(bucket) >= MAX_PER_CHANNEL:
            continue
        bucket.append(r)
        seen_urls.add(r["url"])

    # 生成输出
    groups = {"央视": [], "卫视": [], "地方台": [], "港澳台": [], "影视": [], "体育": [],
              "少儿": [], "新闻": [], "纪录": [], "音乐": [], "教育": [], "专题": [],
              "国际": [], "其他": []}
    for key, bucket in by_key.items():
        r = bucket[0]
        g = group_of(r["clean"], r["group"])
        if g not in groups:
            g = "其他"
        g = "央视" if g == "央视" else g
        # 排序用名称
        groups[g].append((r, bucket))

    def sort_key(item):
        r, _ = item
        n = r["clean"].upper()
        if "CCTV" in n:
            return (0, cctv_order(n), n)
        return (1, 0, n)

    out = ["#EXTM3U x-tvg-url=\"%s\"" % EPG]
    total = 0
    order = ["央视", "卫视", "地方台", "港澳台", "影视", "体育", "少儿", "新闻", "纪录", "音乐", "教育", "专题", "国际", "其他"]
    lines_per_group = {}
    for g in order:
        rows = sorted(groups[g], key=sort_key)
        if not rows:
            continue
        lines_per_group[g] = sum(len(b) for _, b in rows)
        # 组标题
        pass
    for g in order:
        rows = sorted(groups[g], key=sort_key)
        for r, bucket in rows:
            for r2 in bucket:
                nm = r2["clean"]
                if g != "其他":
                    nm = re.sub(r"^" + re.escape(g) + r"\s*[-|｜:：]\s*", "", nm)
                attrs = ['tvg-name="%s"' % nm.replace('"', "")]
                if r2["logo"]:
                    attrs.append('tvg-logo="%s"' % r2["logo"].replace('"', ""))
                attrs.append('group-title="%s"' % g)
                out.append("#EXTINF:-1 %s,%s" % (" ".join(attrs), nm))
                out.append(r2["url"])
                total += 1

    dst = os.path.join(BASE, "live.m3u")
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")

    print("源解析条数:", json.dumps(stats, ensure_ascii=False))
    print("合并前总条数:", len(records), "去重后频道数:", len(by_key), "输出线路数:", total)
    print("分组:", json.dumps(lines_per_group, ensure_ascii=False))
    print("输出文件:", dst, round(os.path.getsize(dst) / 1024, 1), "KB")

if __name__ == "__main__":
    main()
