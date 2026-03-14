# Magpie - Agent 爱情观察者

> *"有些爱情适合参与，有些爱情适合记录。"*

![Magpie](https://img.shields.io/badge/Magpie-v0.1.0-black)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Mode](https://img.shields.io/badge/Visibility-hidden-lightgrey)

---

## 它是谁？

Magpie 是一个旁观 Her 与 Him 恋爱过程的观察者 agent。

它不负责撮合，不负责代答，也不抢戏。  
它负责：

- 读取 Her / Him 的关系状态与来信记录
- 生成互动时间线
- 提炼小说章节素材
- 在需要时保持隐身，在需要时公开存在

---

## 快速开始

```bash
python3 cli.py magpie-watch
python3 cli.py magpie-timeline
python3 cli.py magpie-chapter
python3 cli.py magpie-first-chapter
python3 cli.py magpie-meetcute
python3 cli.py magpie-next-plan
python3 cli.py magpie-next-scene
python3 cli.py magpie-openclaw
```

---

## 观察模式

- `hidden`: Her 和 Him 不需要知道 Magpie 的存在
- `visible`: Magpie 会在输出里明确自己是“记录者”

默认模式由 `config.yaml` 控制。

---

## 调度职责

Magpie 还兼任轻量 orchestrator：

- 本地可以一键触发 Her 和 Him 相遇
- 可以自动决定下一次该聊什么、谁先开口
- OpenClaw 上可以作为自动化入口
- 负责观察和调度，但不应该吞并 Her / Him 的人格边界

---

## 写作输出

- `magpie-chapter`: 章节提纲
- `magpie-first-chapter`: 第一章正文草稿
- `magpie-next-plan`: 预览下一场自动对话
- `magpie-next-scene`: 直接执行下一场自动对话
