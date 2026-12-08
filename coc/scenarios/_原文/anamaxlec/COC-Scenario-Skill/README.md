# CoC Scenario Generator 🎲

> 基于现代都市传说与真实城市地理的克苏鲁的呼唤（Call of Cthulhu）跑团剧本生成器

[![OpenCode Skill](https://img.shields.io/badge/OpenCode-Skill-blue)](https://opencode.ai/docs/skills/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![中文](https://img.shields.io/badge/语言-中文-red)]()

## ✨ 特色

- **都市传说改编** — 20+ 预置中文都市传说，6 条英文传说含本地化指南，将互联网流传的真实传说转化为 CoC 剧本核心谜团
- **真实城市映射** — 8 座中国城市（上海/北京/重庆/深圳/成都/广州/西安/南京）的真实地理数据、地标、本地传说，让玩家可以在地图软件上查阅场景
- **经典剧本结构** — 内置 6 套参考剧本的叙事结构与机制设计，借鉴不照搬
- **双格式输出** — 同时生成 Markdown（Keeper 可读）和 JSON/YAML（机器可解析）格式
- **OpenCode Skill** — 作为 [opencode](https://opencode.ai) 的 Agent Skill 开箱即用

## 📦 项目结构

```
coc-scenario/
├── SKILL.md                           # OpenCode Skill 入口（含完整指令）
├── README.md                           # 本文件
├── LICENSE                             # MIT 许可证
├── data/
│   ├── urban_legends_cn.yaml           # 中文都市传说知识库（20 条）
│   ├── urban_legends_en.yaml           # 英文都市传说（6 条 + 本地化指南）
│   ├── real_cities.yaml                # 8 座中国城市真实数据
│   └── reference_scenarios.yaml        # 参考剧本库 + 设计原则
├── templates/
│   ├── scenario_template.md            # Markdown 输出模板
│   ├── scenario_template.json          # JSON 输出模板
│   └── scenario_template.yaml          # YAML 输出模板
├── plugins/
│   ├── web_search.py                   # 都市传说网络搜索工具
│   └── output_formatter.py             # 输出格式化工具（Markdown/JSON/YAML）
└── examples/
    ├── example_cn.md                   # 完整示例剧本（Markdown）
    └── example_cn.json                 # 完整示例剧本（JSON）
```

## 🚀 安装

### 作为 OpenCode Skill 安装（推荐）

将本项目放置到 opencode 的 skill 目录下：

```bash
# 全局安装（所有项目可用）
git clone https://github.com/YOUR_USERNAME/coc-scenario.git \
  ~/.config/opencode/skills/coc-scenario

# 或项目级安装（仅当前项目可用）
git clone https://github.com/YOUR_USERNAME/coc-scenario.git \
  .opencode/skills/coc-scenario
```

重启 opencode 后，skill 会自动被发现。在对话中说"生成CoC剧本"即可触发。

### 作为独立知识库使用

数据文件（`data/` 目录下的 YAML）和模板文件（`templates/` 目录）可以独立于 opencode 使用：

```python
import yaml

with open("data/urban_legends_cn.yaml") as f:
    legends = yaml.safe_load(f)

for legend in legends["legends"]:
    print(f"{legend['name']} ({legend['category']})")
```

## 🎮 使用示例

在 opencode 对话中直接输入：

```
请生成一个以上海为背景的CoC剧本，主题是地铁灵异，4人团，普通难度
```

```
参考《都市传说调查局》的结构，生成一个深圳科技恐怖主题的CoC剧本，3-5人团
```

```
基于"电梯里的第四个人"这个都市传说，生成一个北京背景的CoC短篇剧本
```

```
生成一个成都背景的CoC剧本，主题为身体恐怖，只输出JSON格式
```

## 📖 知识库概览

### 都市传说（中文，20 条）

| 分类 | 传说名称 | 适合城市 | SAN 损失 |
|------|----------|----------|----------|
| 超自然 | 电梯里的第四个人 | 全国 | 1d2 |
| 超自然 | 末班地铁的额外站点 | 北京/上海/广州 | 1d3 |
| 超自然 | 午夜便利店 | 全国 | 1d2 |
| 超自然 | 老小区的猫 | 重庆/成都 | 1d2 |
| 超自然 | 镜子里的十秒延迟 | 全国 | 1d4 |
| 心理 | 第二遍电话 | 全国 | 1d3 |
| 心理 | 忘掉的名字 | 全国 | 1d6 |
| 心理 | 单车后座 | 全国小城市 | 1d2 |
| 科技 | 404楼层 | 深圳/杭州 | 1d4 |
| 科技 | 群聊中的第N+1人 | 全国 | 1d3 |
| 科技 | 导航软件的幽灵路线 | 全国 | 1d4 |
| 社会 | 送餐小哥的最后一单 | 全国 | 1d3 |
| 社会 | 深圳不眠人 | 深圳 | 1d3 |
| 身体 | BLACK指甲油 | 全国 | 1d6 |
| 身体 | 睡眠时间差 | 全国 | 1d4 |
| 特殊地点 | 地下商场的第0层 | 上海 | 1d3 |
| 特殊地点 | 重庆8D迷宫 | 重庆 | 1d4 |
| 特殊地点 | 西安地铁2号线的幽灵站 | 西安 | 1d3 |
| 特殊地点 | 成都的雨不会停 | 成都 | 1d2 |
| 社会 | 天门架 | 长沙 | 1d3 |

### 覆盖城市（8 座）

上海 · 北京 · 重庆 · 深圳 · 成都 · 广州 · 西安 · 南京

每座城市包含：关键区域与真实地址、地下空间网络、本地传说、适合主题。

## 📐 剧本设计原则

1. **真实感第一** — 所有地名、路名、地标必须真实，天气季节符合实际
2. **恐怖递进** — Hook → 异常 → 违和 → 恐惧 → 真相，SAN 检定逐步升级
3. **玩家能动性** — 每个场景至少 3 种可行行动，避免线性叙事
4. **传说反转** — 公开版本 vs 真实版本的差异是探索动力
5. **本地化改编** — 恐惧源贴合中国社会（996、内卷、微信群、外卖平台）
6. **参考借鉴结构** — 借鉴叙事机制不照搬内容，标注参考来源

## 📝 示例剧本

项目包含一个完整的示例剧本「末班地铁」：

- [Markdown 格式](examples/example_cn.md) — 适合 Keeper 直接阅读
- [JSON 格式](examples/example_cn.json) — 适合程序解析

示例剧本概要：上海地铁 11 号线末班车在两站之间停靠了一个不存在的站点"恤焉路"，站台上的"乘客"没有瞳孔。调查员有 72 小时揭开维度裂缝的真相。

## 🛠 插件工具

### `plugins/web_search.py` — 都市传说搜索

搜索互联网获取都市传说素材，分析其 CoC 适配度：

```python
from plugins.web_search import search_urban_legends, analyze_legend_for_coc

results = search_urban_legends(theme="supernatural", city="上海", max_results=5)
analysis = analyze_legend_for_coc("深夜地铁末班车出现不存在的站点...", "末班车额外站")
```

### `plugins/output_formatter.py` — 输出格式化

将剧本数据转换为 Markdown / JSON / YAML 格式：

```python
from plugins.output_formatter import scenario_to_markdown, scenario_to_json, save_scenario

md = scenario_to_markdown(scenario_data)
json_str = scenario_to_json(scenario_data)
paths = save_scenario(scenario_data, "./output", formats=["markdown", "json"])
```

## 🤝 贡献

欢迎贡献！你可以：

- **添加都市传说** — 在 `data/urban_legends_cn.yaml` 或 `urban_legends_en.yaml` 中添加新条目
- **添加城市数据** — 在 `data/real_cities.yaml` 中添加新的中国城市
- **添加参考剧本** — 在 `data/reference_scenarios.yaml` 中添加新的剧本结构参考
- **改进模板** — 优化 `templates/` 中的输出模板
- **提交示例** — 在 `examples/` 中添加更多示例剧本

### 都市传说条目格式

```yaml
- id: ul_cn_0XX
  name: "传说名称"
  category: "supernatural|psychological|technological|societal|bodily"
  region: "城市名或全国"
  era: ["现代"]
  summary: |
    传说内容的简要描述...
  hooks:
    - "关键钩子1"
    - "关键钩子2"
  atmosphere: "氛围关键词"
  coc_elements:
    mythos: "关联的克苏鲁神话元素"
    sanity_loss: "1d3"
    possible_creature: "可能的相关生物"
```

## ⚖️ 许可证

[MIT License](LICENSE)

## ⚠️ 免责声明

- 本项目生成的剧本仅供 tabletop RPG 游戏使用
- 都市传说改编保持娱乐性质，不传播迷信
- 真实地名的使用仅用于增加游戏沉浸感
- 参考他人剧本时已在附录中标注来源
- 所有都市传说条目均来源于互联网公开流传版本

---

<p align="center">
  Made with 🐙 for the CoC community
</p>