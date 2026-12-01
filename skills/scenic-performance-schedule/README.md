# 景区演出排班表 Skill

用于把景区演出节目单整理成**单工作表、单表格**的 A4 竖版 Excel。

## 使用场景

把原始演出排班 Excel 交给支持 Agent Skills 的 AI，并要求：

> 使用 scenic-performance-schedule Skill，按舞台分组整理这份排班表，保留全部节目、时间、演员和备注，输出一张 A4 竖版 Excel，并检查 PDF 打印效果。

## 最重要的规则

- 只有一个工作表、一个连续排班表。
- 不拆成节目表和演员工作量表。
- 舞台分组；节目只列一次；该节目的所有时间按顺序纵向列在同一个单元格。
- 演员和已有工作量说明保留在对应节目行。
- 舞台整体时间左对齐，舞台标题使用高辨识度色带。
- 行高按内容动态计算；A4 自动分页，绝不为单页而裁切内容。

## 目录

- SKILL.md：Agent 执行规范与完整工作流
- references/layout-rules.md：版式、颜色、行高和分页规范
- references/data-validation.md：源数据识别、时间校验与交付检查
- scripts/build_schedule.py：从按舞台分组的三列表格生成可编辑 Excel，可选导出 PDF

## 本地运行

需要 Python 3.9+ 和 openpyxl：

    pip install openpyxl
    python scripts/build_schedule.py input.xlsx -o output.xlsx --pdf

PDF 导出还需要安装 LibreOffice。若未安装，脚本仍会生成 Excel，并提示 PDF 无法导出。

## 输入结构

脚本会在源工作表中查找以下表头（支持常见同义词）：

| 节目名称 | 演出时间 | 演出人员 |
|---|---|---|
| 一号舞台 | 08:30–17:00 | （空） |
| 节目 A | 08:30–09:00（互动）；09:30–10:00（场务） | 演员甲（全日2场｜累计1小时） |

舞台行的演出人员列留空；节目行必须位于对应舞台标题行之后。

若源文件结构不同，请先由 Agent 检查并映射数据，不得静默丢弃字段。
