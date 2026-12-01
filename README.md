# UI Design Playbook · 开源设计系统与中文字体工程指南

面向中后台、SaaS、移动端 H5 / UniApp 与轻量前端项目的**可复用界面设计知识库**，提炼自 Meta 开源设计系统 [meta/astryx](https://github.com/meta/astryx) 的设计规范体系，并结合中文界面的排版实测校准而成。

> **核心原则**：本指南记录的是选型方法、设计约束与工程避坑规范，而不是绑定死某一套“标准皮肤”。新项目应根据真实业务密度、设备形态和产品调性按需取用。

---

## 目录导航

| 文件 | 适用时机 | 核心内容 |
| :--- | :--- | :--- |
| [01-open-source-design-system.md](./01-open-source-design-system.md) | 立项选型、架构设计 | 如何按需组合模板与主题 |
| [02-typography-and-fonts.md](./02-typography-and-fonts.md) | 确定字体栈与 CSS 排版 | 中文字体选型、字体子集与版权 |
| [03-high-craft-checklist.md](./03-high-craft-checklist.md) | 代码实现前 / 视觉走查 | 去“AI 模板感”的设计检查清单 |
| [templates/AGENTS-ui-design.md](./templates/AGENTS-ui-design.md) | 开启新仓库 / 指示 AI 写 UI | 可复用的 AI UI 设计规范 |
| [templates/font-subset-workflow.md](./templates/font-subset-workflow.md) | 构建字体资源、配置前端 | 字体子集压缩流水线 |
| [skills/scenic-performance-schedule/SKILL.md](./skills/scenic-performance-schedule/SKILL.md) | 景区演出排班 Excel | 单工作表、单表格、按舞台分组的 A4 竖版排班 Skill |

---

## 新项目快速复用

1. 根据 [01-open-source-design-system.md](./01-open-source-design-system.md) 确定布局模型、信息密度和主题性格。
2. 参考 [02-typography-and-fonts.md](./02-typography-and-fonts.md) 选择字体。
3. 把 [templates/AGENTS-ui-design.md](./templates/AGENTS-ui-design.md) 复制到新项目根目录作为 AGENTS.md。
4. 上线前对照 [03-high-craft-checklist.md](./03-high-craft-checklist.md) 检查。

## 景区演出排班表复用

将原始 Excel 交给支持 Agent Skills 的 AI，调用 [scenic-performance-schedule](./skills/scenic-performance-schedule/SKILL.md)。该 Skill 的强制规则是：**只生成一个工作表和一张连续排班表，不拆分节目表与演员工作量表**；所有场次、演员信息均留在对应节目行中。
