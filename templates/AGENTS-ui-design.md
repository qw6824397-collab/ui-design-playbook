# AGENTS UI Design Rules（可跨项目直接复用的 AI 设计约束模板）

> 用途：开启新项目时，将本文件精简或整篇放进项目根目录 `AGENTS.md`（或直接发给 AI 助手作为前置设计规范），防止 AI 生成“均等间距、白底贴横线、多焦点打架、死黑中文字”的通用模板页。

---

## 1. 先定选型与密度，严禁绑死同一套皮肤和布局

在编写任何页面或原型前，**先根据当前业务需求完成下面 3 项确认**（若不明确则主动确认或从开源设计系统中检索最佳匹配，禁止无脑照搬上一次的页面样板）：

1. **业务结构模板匹配**（参考 `meta/astryx` `@astryxdesign/cli` 思路）：
   - 先用 `astryx template --list` / `astryx build "<需求>"` 检索最接近的任务骨架：
     - **分步有实时结果/费用/配额的流程** → Wizard 向导模型（步骤条仅作用域于表单主列，实时派生摘要独立成区，动作条结束于表单列而非强行铺满全屏）；
     - **高频筛选/台账/收件箱处理** → Master-Detail / `TableInbox` 模型（行优先渲染，工具栏与主表联动）；
     - **复杂对象与进度跟踪** → `WorkItemDetail` 模型（顶栏上下文 + 结构化元数据清单 + 内嵌 `muted` 进展引用块 + 附件与评论流）；
     - **移动端 H5 轻量操作台** → 单列卡/列表流 + 一级 Tab 切换 + 二级详情退掉 Tabbar 改用底栏单主操作。
2. **主题皮肤选型**：
   - 可选 `neutral` / `stone` / `butter` / `matcha` / `chocolate` / `gothic` / `y2k` 或业务自定 Token；
   - **铁律**：代码中只写语义 CSS 变量 / 令牌（`--color-background-body`、`--color-background-surface`、`--color-background-card`、`--color-accent`、`--color-text-primary`、`--color-text-secondary`、`--color-border`、`--color-info/success/warning/error`），**禁止硬编码具体十六进制色值**，确保明/暗模式与主题皮肤可随时热替换。
3. **字阶密度档位**：
   - 复杂 PC 后台/数据表格：`Dense/functional` (`base: 12, ratio: 1.125`)
   - 常规通用 Web 工具：`Default` (`base: 14, ratio: 1.2`)
   - 移动端 H5 / 申报流 / 旗舰展示页：`Airy/editorial` (`base: 16, ratio: 1.25`)，触控端正文基线不低于 `16px`。

---

## 2. 字体与中文排版约束

- **默认字体栈（通用首选）**：
  `font-family: "Figtree", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;`
  开启等宽数字：`font-variant-numeric: tabular-nums;`（让数字/日期/编号走 `Figtree`，汉字走可变思源黑体）。
- **按场景可替换的合法真开源 UI 字体**（优先选 `SIL OFL` / `IPA` / `GPL` 明确允许网络嵌字体的字库）：
  - 极客工具 / 高密度数据表：`Sarasa UI SC`（更纱黑体 UI）
  - 克制现代列表：`LXGW Neo XiHei`（霞鹜新晰黑）
  - 科技展示大屏：`Glow Sans`（未来荧黑，西文建议前置 `Figtree`/`Inter`）
  - 长文阅读通知：`LXGW WenKai Screen`（霞鹜文楷屏幕阅读版，不用于高密度表格按钮）
- **版权与打包红线**：
  - **禁止**把苹果苹方（`PingFang SC` 及第三方提取包）或微软雅黑字体文件打包进源码静态资产或 Web WOFF2；仅可写在 `font-family` 回退链末尾。
  - **禁止**直接给 Web/H5 加载未裁剪的十几 MB 全量字体包；必须按字符集裁剪成百 KB 级 WOFF2（保留 `--layout-features=*` 可变轴）并启用 `font-display: swap`。
- **中文光学微调规则**：
  - 大标题降字重：Page/Display 标题用 `400–500` 替代笨重的 `600/700`；分节标题权重（`15.5px–16px / 500`）不得低于下方列表主标题；
  - 行高与孤字：正文/说明行高放在 `1.55–1.65`；短标题加 `text-wrap: balance;` 或留足横宽，防止“最后一字单独折行”；
  - 灰阶分层：只保留主墨黑（`#111`/`#000`）、正文次黑（`#474747`）、辅助元信息（`#6a6a6a`/`#737373`），禁止辅助字浅到分不清是否禁用。

---

## 3. 架构与防“AI 感”硬性红线

1. **间距必须拉出三档差距**：紧邻标签/状态 `4–8px` vs 同组元素 `12–16px` vs 板块间隔 `24–40px`；严禁全页统统 `12px`/`16px` 平铺。
2. **留白先于边框（Space precedes containment）**：能用对齐和间距分清结构时，不要把每条列表塞进独立边框 `Card` 里，也不要堆砌毫无信息量的固定小图标方框。
3. **单焦点原则**：同一局部视野内只允许**唯一一个主动作**使用高强调实心填充（`--color-accent`）；右上角头像、次要开关、筛选项一律退居中性色；状态只用 `StatusDot` + 文字，不把 `Badge` 当花哨装饰。
4. **单一边框语言**：依靠 `body → surface → card` 浅色表面差，或极细边界、或低层级阴影其中之一表达层次，禁止“全白底 + 通栏灰线 + 四宫格竖线 + 重阴影”叠加。
5. **同心圆角与表单减噪**：嵌套圆角满足 `inner = max(0, outer - padding)`；绝大多数输入必填的表单反标“选填”，不要满屏标红 `*`；二级详情页按需隐藏底层全局 Tabbar 换取底部主次动作栏（左次贴字、右主填满剩余宽度）。
6. **技术卫生**：受控输入；禁写内联 `onclick="..."`（用统一 `data-act` 事件委托以兼容 CSP 与小程序环境）；交付可交互原型或 H5 前须实际检查字体 `document.fonts` 加载与移动端 3x 视口下无截断溢出。
