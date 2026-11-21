# 字体子集压缩与起手 CSS 模板

避免直接在网页/H5 中加载 15MB+ 的完整中文字体。下面提供在多项目间复用的 `fontTools` 静态子集压缩脚本与标准 `@font-face` / 令牌起手样式。

---

## 一、Python `fontTools` 静态子集裁剪方案（保留可变字体字重轴）

### 安装依赖
```bash
pip install fonttools brotli
```

### 裁剪脚本（`subset_font.py`）
读取项目静态模板/页面中真实用到的全部字符，并补全 ASCII 与中文常用标点后压缩为 `.woff2`：

```python
import base64
import subprocess
from pathlib import Path

SOURCE_FONT = Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf")  # 改为你的开源 TTF/OTF/VF 源路径
INPUT_FILES = [Path("index.html")]                          # 改成你的页面或源码列表
OUT_WOFF2 = Path("noto-sans-sc-vf-subset.woff2")

chars = set(chr(c) for c in range(32, 127))
chars.update("，。、·：；？！（）【】「」『』《》“”‘’—…-+/0123456789%×")
for p in INPUT_FILES:
    chars.update(p.read_text(encoding="utf-8"))

chars_file = Path("_chars.txt")
chars_file.write_text("".join(sorted(chars)), encoding="utf-8")

subprocess.run([
    "python", "-m", "fontTools.subset",
    str(SOURCE_FONT),
    f"--text-file={chars_file}",
    f"--output-file={OUT_WOFF2}",
    "--flavor=woff2",
    "--layout-features=*",  # 关键：保留可变字重轴及字距特征，不可省略
], check=True)

print(f"Done: {OUT_WOFF2} -> {OUT_WOFF2.stat().st_size} bytes")
```

> **提示**：对于无法提前枚举全部动态文本的业务后台，可提取“《通用规范汉字表》一二级字（约 3500–6500 字）”做基础包静态托管 + CDN `font-display: swap`，而非把整套 2 万多生僻字全部塞进首屏。

---

## 二、标准 CSS Token 与混排声明起手片段（Astryx Neutral 语义结构映射）

```css
/* 1. 西文数字与符号优先 */
@font-face {
  font-family: "Figtree";
  src: url("/assets/fonts/figtree-400.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Figtree";
  src: url("/assets/fonts/figtree-500.woff2") format("woff2");
  font-weight: 500;
  font-style: normal;
  font-display: swap;
}

/* 2. 可变中文字体（支持 100~900 连续微调） */
@font-face {
  font-family: "NotoSansSC-VF";
  src: url("/assets/fonts/noto-sans-sc-vf-subset.woff2") format("woff2-variations");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
}

/* 3. 语义令牌层（随时可整套替换为 Stone / Butter / 自定义品牌主题） */
:root {
  --color-background-body: #f1f1f1;
  --color-background-surface: #ffffff;
  --color-background-muted: #f4f4f3;
  --color-neutral: rgba(0, 0, 0, 0.055);
  --color-overlay-hover: rgba(0, 0, 0, 0.04);

  /* 单焦点强强调色 */
  --color-accent: #1b1b1b;
  --color-on-accent: #ffffff;

  /* 墨水对比三阶 */
  --color-text-primary: #111111;
  --color-text-secondary: #4a4a4a;
  --color-text-tertiary: #737373;
  --color-text-disabled: #9a9a9a;

  /* 静默细边与状态色点 */
  --color-border-hairline: rgba(0, 0, 0, 0.06);
  --color-border-control: rgba(0, 0, 0, 0.12);
  --color-info: #0074e2;
  --color-success: #198100;
  --color-error: #c9303a;

  /* 同心圆角 */
  --radius-card: 16px;
  --radius-control: 10px;
  --radius-inner: 7px;
  --radius-pill: 9999px;
}

body {
  font-family: "Figtree", "NotoSansSC-VF", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
  background-color: var(--color-background-body);
  color: var(--color-text-primary);
  font-size: 16px;
  line-height: 1.55;
  -webkit-font-smoothing: antialiased;
}

.tabular {
  font-variant-numeric: tabular-nums;
}
```
