# UI Design Playbook · 开源设计系统与中文字体工程指南

面向中后台、SaaS、移动端 H5 / UniApp 与轻量前端项目的**可复用界面设计知识库**，提炼自 Meta 开源设计系统 [`meta/astryx`](https://github.com/meta/astryx) 的设计规范体系，并结合中文界面的排版实测校准而成。

> **核心原则**：本指南记录的是**选型方法、设计约束与工程避坑规范**，而不是绑定死某一套“标准皮肤”。开源设计系统本身提供多套模板（Wizard / Inbox / Detail / Dashboard 等）与多套主题（Neutral / Stone / Butter / Matcha 等），所有新项目均应根据真实业务密度、设备形态和产品调性按需取用。

---

## 目录导航

| 文件 | 适用时机 | 核心内容 |
| :--- | :--- | :--- |
| [01-open-source-design-system.md](./01-open-source-design-system.md) | 立项选型、架构设计 | 如何用 `meta/astryx` 多模板 + 多主题按需组合，避免把所有页面写成一个模子 |
| [02-typography-and-fonts.md](./02-typography-and-fonts.md) | 确定字体栈与 CSS 排版 | 思源黑体 VF + Figtree 混排方案、UI 专用开源中文字体选型矩阵、WOFF2 裁剪与版权红线 |
| [03-high-craft-checklist.md](./03-high-craft-checklist.md) | 代码实现前 / 视觉走查 | 去“AI 模板感”的 7 条硬性检查清单（留白梯度、表面层级、单焦点、中文精修、CSP 与交互细节） |
| [templates/AGENTS-ui-design.md](./templates/AGENTS-ui-design.md) | 开启新仓库 / 指示 AI 写 UI | **直接复制给 AI 或写入项目 `AGENTS.md`**：让模型按规范自主选模板、写样式与自检 |
| [templates/font-subset-workflow.md](./templates/font-subset-workflow.md) | 构建字体资源、配置前端 | Python `fontTools` 静态子集压缩流水线 + `@font-face` 与语义 Token CSS 起手模板 |

---

## 新项目 30 秒快速复用路径

1. **定调性与模板**（不要套死模板）：
   先根据 [01-open-source-design-system.md](./01-open-source-design-system.md) 确定三件事——**页面布局模型**（表单向导 / 列表看板 / 主从收件箱 / 对象详情）、**密度字阶**（Dense / Default / Airy）、**主题性格**（Neutral / Stone / Butter 等）。
2. **配字体栈**：
   参考 [02-typography-and-fonts.md](./02-typography-and-fonts.md) 选择适配该产品调性的可商用开源字体（通用首选 `"Figtree", "Noto Sans SC"`；高密度表格工具可选 `Sarasa UI SC`）。
3. **注入 AI 设计规范**：
   把 [templates/AGENTS-ui-design.md](./templates/AGENTS-ui-design.md) 复制到新项目根目录作为 `AGENTS.md`（或发给 AI），避免模型硬编码 `#hex` 颜色、乱堆 Card 边框或做出均等密度的“表单流水账”。
4. **上线前扫雷**：
   对照 [03-high-craft-checklist.md](./03-high-craft-checklist.md) 做一次“眯眼测试”和字体子集/授权核对。
