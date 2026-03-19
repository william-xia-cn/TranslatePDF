# TranslatePDF

PDF翻译工具 - 保持原版式，将英文PDF翻译为中文

## 功能特点

- 保持PDF原始排版和格式
- 自动计算字体大小适配原文区域
- 支持多种翻译引擎（Google, DeepL, MyMemory）
- 可配置化设计，易于扩展

## 安装依赖

```bash
pip install pymupdf deep-translator
```

## 使用方法

### 命令行

```bash
# 基本使用
python run_translate.py input.pdf

# 指定输出文件
python run_translate.py input.pdf -o output.pdf

# 使用配置文件
python run_translate.py input.pdf --config config.json

# 指定翻译引擎
python run_translate.py input.pdf --translator deepl --deepl-api-key YOUR_KEY
```

### Python代码

```python
from translator import PDFTranslator

translator = PDFTranslator()
translator.translate("input.pdf", "output.pdf")
```

## 配置文件

编辑 `config.json` 自定义设置：

```json
{
  "source_lang": "en",
  "target_lang": "zh-CN",
  "font_path": "C:\\Windows\\Fonts\\simhei.ttf",
  "font_name": "ChineseFont",
  "translator": "google"
}
```

## OpenCode Skill

本项目已配置为OpenCode Skill，可以在OpenCode中直接使用：

```
用户：帮我翻译 D:\documents\book.pdf
```

## 文件结构

```
TranslatePDF/
├── translator/           # 翻译模块
│   └── __init__.py      # 核心翻译器类
├── .opencode/           # OpenCode配置
│   └── skills/
│       └── pdf-translator/
│           └── SKILL.md
├── config.json          # 配置文件
├── run_translate.py    # 命令行入口
└── README.md
```

## 支持的翻译引擎

| 引擎 | 说明 | 需要API Key |
|------|------|-------------|
| google | Google翻译（免费） | 否 |
| deepl | DeepL翻译 | 是 |
| mymemory | MyMemory翻译 | 否 |

## 注意事项

- 翻译API可能有频率限制，大量翻译时请适当添加延迟
- 中文字体默认使用Windows黑体，可在配置中修改
- 复杂排版的PDF可能需要手动调整
