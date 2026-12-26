# live-tv

自动维护的国内直播源（m3u），每天自动抓取、验活、合并、去重。

## 订阅地址（TVBox / LibreTV / TiviMate / VLC 通用）

```
https://<你的用户名>.github.io/live-tv/live.m3u
```

## 说明

- 数据来自 7 个公开维护的直播源项目，每日 06:30（北京时间）自动更新
- 合并后按频道归一化去重，每个频道最多保留 3 条备用线路
- 分组：央视 / 卫视 / 地方台 / 港澳台 / 影视 / 体育 / 少儿 / 新闻 / 纪录 / 音乐 / 教育 / 专题 / 国际 / 其他
- EPG：`https://epg.zbds.top/index.php`

## TVBox 配置片段

```json
"lives": [
  {
    "name": "综合直播",
    "type": 0,
    "url": "https://<你的用户名>.github.io/live-tv/live.m3u",
    "playerType": 1,
    "epg": "https://epg.zbds.top/index.php"
  }
]
```

## 免责

本仓库只汇总公开可访问的直播流链接，不存储任何视频内容。版权归各播出机构所有，仅供个人学习测试使用。
