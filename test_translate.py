#!/usr/bin/env python3
"""快速测试脚本 - 只翻译前2页"""

import os
import time
import pymupdf
from deep_translator import GoogleTranslator

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_PDF = os.path.join(SCRIPT_DIR, "Cambridge IGCS  Chemistry_1_Solids, liquids and gases.pdf")
SOURCE_LANG = "en"
TARGET_LANG = "zh-CN"
FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"
FONT_NAME = "ChineseFont"

translator = GoogleTranslator(source=SOURCE_LANG, target=TARGET_LANG)
_font_buffer = None

def load_font():
    global _font_buffer
    with open(FONT_PATH, "rb") as f:
        _font_buffer = f.read()

def embed_font(page, fontname):
    page.insert_font(fontname=fontname, fontbuffer=_font_buffer)

def translate_text(text):
    text = text.strip()
    if not text or len(text) < 2:
        return None
    for retry in range(3):
        try:
            result = translator.translate(text)
            if result:
                return result
        except Exception as e:
            print(f"    重试 {retry+1}/3: {str(e)[:50]}")
            time.sleep(1)
    return None

def get_text_width(page, text, fontname, fontsize):
    try:
        width = page.get_textlength(text, fontname=fontname, fontsize=fontsize)
        return width
    except:
        return len(text) * fontsize * 0.55

def calculate_font_size_for_match(width, height, original_text, translated_text, page):
    orig_fontsize_estimate = height * 1.25
    orig_fontsize_estimate = max(6, min(orig_fontsize_estimate, 24))
    
    english_width = get_text_width(page, original_text, "helv", orig_fontsize_estimate)
    
    if english_width > width:
        avg_char_width = orig_fontsize_estimate * 0.5
        chars_per_line = width / avg_char_width
        num_lines = max(1, len(original_text) / chars_per_line)
        line_height = height / num_lines
        orig_fontsize_estimate = line_height * 0.85
        english_width = width
    
    chinese_len = len(translated_text)
    
    if chinese_len == 0:
        return orig_fontsize_estimate * 0.8
    
    # 使用修改后的 0.88 比例
    target_fontsize = english_width / (chinese_len * 0.88)
    
    fontsize = max(orig_fontsize_estimate * 0.6, min(target_fontsize, orig_fontsize_estimate * 1.3))
    
    text_height = fontsize * 0.85
    if text_height > height:
        fontsize = height * 0.8
    
    return fontsize

def translate_page(page, page_num, total_pages):
    print(f"处理第 {page_num}/{total_pages} 页...")
    
    blocks = page.get_text("blocks")
    text_blocks = [b for b in blocks if b[6] == 0]
    text_blocks.sort(key=lambda b: b[1])
    
    embed_font(page, FONT_NAME)
    
    translated_count = 0
    for block in text_blocks:
        x0, y0, x1, y1, text, _, _ = block
        
        text = text.strip()
        if not text or len(text) < 2:
            continue
        
        translated = translate_text(text)
        if not translated:
            continue
        
        original_height = y1 - y0
        original_width = x1 - x0
        
        if original_height < 5 or original_width < 20:
            continue
        
        rect = pymupdf.Rect(x0, y0, x1, y1)
        page.draw_rect(rect, color=pymupdf.pdfcolor["white"], fill=pymupdf.pdfcolor["white"])
        
        fontsize = calculate_font_size_for_match(
            original_width, original_height, text, translated, page
        )
        fontsize = max(6, min(fontsize, 18))
        
        try:
            page.insert_text(
                pymupdf.Point(x0, y0 + fontsize * 0.8),
                translated,
                fontname=FONT_NAME,
                fontsize=fontsize,
                color=pymupdf.pdfcolor["black"]
            )
            translated_count += 1
        except Exception as e:
            print(f"    插入文本失败: {str(e)[:30]}")
    
    time.sleep(0.3)
    return translated_count

def main():
    output_path = "Cambridge IGCS  Chemistry_1_Solids, liquids and gases_中文_test.pdf"
    
    print(f"打开PDF: {INPUT_PDF}")
    doc = pymupdf.open(INPUT_PDF)
    
    print(f"加载字体: {FONT_PATH}")
    load_font()
    
    total_pages = len(doc)
    test_pages = 2  # 只翻译前2页
    
    for page_num in range(test_pages):
        print(f"处理第 {page_num + 1}/{test_pages} 页 (共{total_pages}页)...")
        translate_page(doc[page_num], page_num + 1, test_pages)
    
    doc.save(output_path)
    doc.close()
    
    print(f"\n完成! 输出文件: {output_path}")

if __name__ == "__main__":
    main()
