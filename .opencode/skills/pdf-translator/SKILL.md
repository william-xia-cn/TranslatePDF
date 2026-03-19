---
name: pdf-translator
description: PDF翻译工具 - 将英文PDF翻译为中文，保持原版式
---

# PDF翻译技能

当你被要求翻译PDF文件时，使用以下方法：

## 使用方法

1. **找到PDF文件**：确认要翻译的PDF文件路径

2. **运行翻译命令**：
   ```bash
   cd D:\Onedrive\Workstudio\opencode\TranslatePDF
   python run_translate.py <PDF文件路径>
   ```

3. **指定输出文件**（可选）：
   ```bash
   python run_translate.py <输入文件> -o <输出文件>
   ```

## 支持的功能

- 英文PDF翻译为中文
- 保持原始排版和格式
- 自动计算字体大小适配原文区域
- 支持多种翻译引擎（Google, DeepL, MyMemory）

## 配置选项

可以通过 `config.json` 修改以下设置：
- `source_lang`: 源语言（默认: en）
- `target_lang`: 目标语言（默认: zh-CN）
- `font_path`: 中文字体路径
- `translator`: 翻译引擎 (google/deepl/mymemory)

## 示例

```
用户：帮我翻译这个PDF
你：请问PDF文件在哪里？

用户：D:\documents\book.pdf
你：运行翻译命令...
```
