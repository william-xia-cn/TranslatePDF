#!/usr/bin/env python3
"""极简测试 - 只翻译1段话"""

import pymupdf
from deep_translator import GoogleTranslator

INPUT_PDF = "Cambridge IGCS  Chemistry_1_Solids, liquids and gases.pdf"
FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"
FONT_NAME = "ChineseFont"

translator = GoogleTranslator(source="en", target="zh-CN")

def test_translate():
    doc = pymupdf.open(INPUT_PDF)
    page = doc[0]
    
    blocks = page.get_text("blocks")
    text_blocks = [b for b in blocks if b[6] == 0]
    text_blocks.sort(key=lambda b: b[1])
    
    if not text_blocks:
        print("No text blocks found")
        return
    
    block = text_blocks[0]
    x0, y0, x1, y1, text, _, _ = block
    print(f"原文: {text[:50]}...")
    
    translated = translator.translate(text.strip())
    print(f"译文: {translated[:50]}...")
    
    width = x1 - x0
    height = y1 - y0
    print(f"区域: {width}x{height}")
    
    # 用0.6比例（旧）
    fontsize_old = width / (len(translated) * 0.6)
    print(f"旧算法字体大小: {fontsize_old:.1f}")
    
    # 用0.88比例（新）
    fontsize_new = width / (len(translated) * 0.88)
    print(f"新算法字体大小: {fontsize_new:.1f}")
    
    doc.close()

if __name__ == "__main__":
    test_translate()
