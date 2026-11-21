# 01 · 如何正确使用开源设计系统（以 `meta/astryx` 为范本）

用开源设计系统做出好 UI 的核心，**不是抄回一套固定截图，而是借助它的 CLI / Token / 模板体系，针对不同业务场景快速匹配对应骨架与主题**。

---

## 一、反锁死原则：先选“信息密度”和“任务结构”，再选具体模板

不要把任何一套好看的模板（例如带粘性摘要卡的结账页、或某一套极简灰白卡片流）生搬硬套给所有项目。`meta/astryx` 本身拆成了 **“设计原则（固定不变）× 模板骨架（按流程挑选）× 主题皮肤（按调性热切换）× 密度字阶（按信息量调节）”** 四个独立维度。

### 1.1 按业务场景匹配 `meta/astryx` 模板家族

在使用时，先用官方 CLI 查看全量模板目录，再挑最贴合任务流的那一种：

```bash
# 安装 / 初始化（建议在独立前端或参考仓库中执行）
npx @astryxdesign/cli init --features agents
npx @astryxdesign/cli template --list
npx @astryxdesign/cli build "<你的业务场景描述>"
```

常见经典模板的适用边界（不要混用）：

| 任务类型 | Astryx 典型模板示例 | 核心结构特征 | 什么时候**不要**用它 |
| :--- | :--- | :--- | :--- |
| **分步收集信息、实时产生结果/费用/配额** | `CheckoutWizard` | 主栏承载步骤器 + 当前步字段 + `Back / Continue` 结束该列；独立摘要区（宽屏右侧吸顶、窄屏顶部折叠）实时派生总价 | 只有 3–5 个字段、一次性可填完的单页提需/工单（硬拆步骤条反而增加摩擦） |
| **高频工单、消息、审批台账筛选处理** | `TableInbox` | 主从布局、行优先列表（`Table` / `List` / `Item`）、紧凑工具栏、筛选条与批量操作 | 需要大段图文展示、强品牌宣传或轻松阅读体验的轻 C 端页面 |
| **复杂对象详情（多属性 + 描述 + 进展评论 + 附件）** | `WorkItemDetail` | 顶部面包屑与状态/责任人速改区；正文 `Section` 嵌套柔和 `Card(variant="muted")` 承载引用/评论；侧边或底部归拢 `MetadataList` 键值属性 | 纯展示卡片或只需一步点击确认的极简弹窗 |
| **纯移动端轻量表单 / 看板 / 列表** | AppShell + `Layout` / `Section` / `List` | 单列流、移动端 16px 阅读基准、清晰 `body → surface → card` 层次、二级页面用专属底部操作栏取代全局 Tabbar | 强表格对比、多列并排对照的场景 |

---

### 1.2 用官方主题列表做视觉切换，代码绝不写死颜色

`meta/astryx` 通过 CSS 自定义属性（CSS Custom Properties）暴露语义化颜色与圆角、阴影令牌，原生内置多套主题（且同时支持 Light / Dark 模式自适应）：

```bash
# 查看可用主题与目标构建产物
npx @astryxdesign/cli theme list
```

已知官方主题包（`@astryxdesign/theme-*`）覆盖不同产品性格：
- `neutral`：中性克制的黑白灰工具基座（默认维护主线）
- `stone` / `butter` / `matcha` / `chocolate`：偏温暖、柔和、轻生活或消费品牌的色板变体
- `gothic` / `y2k`：强烈个性化表达风格

**复用铁律：**
1. **业务代码只消费语义 Token**（例如 `--color-background-body`、`--color-background-surface`、`--color-background-card`、`--color-accent`、`--color-text-primary`、`--color-text-secondary`、`--color-border`），**永远不要硬编码 `#1b1b1b` 或 `#f1f1f1` 到业务逻辑中**，这样更换主题皮肤时零改造成本。
2. **框架无关写法**：哪怕新项目不是 React + StyleX（例如 UniApp、Vue 3、小程序或原生 H5），一样可以把这套语义 CSS 变量映射成通用变量表来复用。

---

### 1.3 三档字阶密度（`typography.scale`），按屏幕和用户任务选择

`tokens.stylex.ts` 给出了三种官方起步刻度（以 `h4` 作为正文锚点，其余层级按几何比例外推）：

| 预设档位 | 参数配置 (`base`, `ratio`) | 典型适用场景 |
| :--- | :--- | :--- |
| **Dense / functional** | `{ base: 12, ratio: 1.125 }` | 高密度 ERP / WMS 台账、运维监控台、需要一屏看大量行列数据的 PC 管理后台 |
| **Default** | `{ base: 14, ratio: 1.2 }` | 常规协同办公、标准 SaaS Web 控制台（桌面端默认 `body=14px`） |
| **Airy / editorial** | `{ base: 16, ratio: 1.25 }` | 移动端 H5、轻量申报表、文档/内容阅读、注重高级呼吸感的展示页 |

#### 移动端自适应缩放规律（`design:mobile-typography`）
- 在触屏窄屏（`width < 1024px` 且 `pointer: coarse`）下，Astryx 会将正文基线强制保底到 **`M = max(B, 16)`**（16px 防 iOS 输入框自动放大，同时保证掌上阅读清晰）；
- 并通过公式 `r_pin = r * (B / M)^(1/a)` 重算比例，保证最大展示标题不把小屏幕撑爆、正文却依然舒展好读。

---

## 二、Astryx AI 协同工作流（新项目开篇 3 步）

当让 AI 助手基于 Astryx（或兼容组件库）开发页面时，官方验证过最稳定的防“AI幻觉/跑偏”工作流：

1. **先注入系统上下文**：在工程中运行 `astryx init --features agents`，或将本仓库 [templates/AGENTS-ui-design.md](./templates/AGENTS-ui-design.md) 设为规则，禁止模型退化回手写原始 `<div>` 堆砌。
2. **按“框架优先（Frame-first）”搭建**：先定全页壳层（`Layout` / `AppShell`）和各区块尺寸预算，再决定哪里用行列表（`Table` / `List/Item`）、哪里用卡片（`Card`）或分组（`Section`）。
3. **查准再写（不猜 Props）**：每次用到新组件，先通过 `astryx component <Name>` 或 `--detail full` 读实际属性签名；不确定是否走样时，对照 `astryx docs is-my-code-good --full` 逐项审计（组件归属、Raw SVG、内联 `style`、真实空/错/窄屏状态）。
