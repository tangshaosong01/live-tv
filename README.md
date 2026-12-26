# live-tv

自动维护的国内直播源（m3u）。每天 06:30（北京时间）自动抓取、合并、去重并提交。

## 订阅地址

**主地址（GitHub Pages）**

```
https://tangshaosong01.github.io/live-tv/live.m3u
```

**国内加速（jsDelivr）**

```
https://cdn.jsdelivr.net/gh/tangshaosong01/live-tv@main/live.m3u
```

## 内容

- 数据来源：Guovin/iptv-api、bjzhou/iptv-collector、zilong7728/Collect-IPTV、best-fan/iptv-sources、vbskycn/iptv、YueChan/Live
- 合并后按频道归一化去重，每个频道最多保留 3 条备用线路
- 分组：央视 / 卫视 / 地方台 / 港澳台 / 影视 / 体育 / 少儿 / 新闻 / 纪录 / 音乐 / 教育 / 专题 / 国际 / 其他
- EPG：https://epg.zbds.top/index.php

## TVBox 配置片段

```json
"lives": [
  {
    "name": "综合直播",
    "type": 0,
    "url": "https://tangshaosong01.github.io/live-tv/live.m3u",
    "playerType": 1,
    "epg": "https://epg.zbds.top/index.php"
  }
]
```

## 免责声明

本仓库只汇总公开可访问的直播流链接，不存储任何视频内容。版权归各播出机构所有，仅供个人学习与测试使用。