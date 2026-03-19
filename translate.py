#!/usr/bin/env python3
"""
PDF翻译脚本 - 保持原版式
依赖: pip install pymupdf deep-translator
"""

import os
import time
import statistics
import pymupdf
from deep_translator import GoogleTranslator

# ============ 配置 ============
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_PDF = os.path.join(SCRIPT_DIR, "Cambridge IGCS  Chemistry_1_Solids, liquids and gases.pdf")
SOURCE_LANG = "en"
TARGET_LANG = "zh-CN"

# 字体路径 (系统自带中文字体)
FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"
FONT_NAME = "ChineseFont"

# 翻译器
translator = GoogleTranslator(source=SOURCE_LANG, target=TARGET_LANG)

# 全局字体缓冲区
_font_buffer = None


def load_font():
    """加载字体到内存"""
    global _font_buffer
    with open(FONT_PATH, "rb") as f:
        _font_buffer = f.read()


def embed_font(page, fontname):
    """在页面中嵌入字体"""
    page.insert_font(fontname=fontname, fontbuffer=_font_buffer)


def translate_text(text):
    """翻译文本，带重试机制"""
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
    """计算文本在指定字体和大小下的显示宽度"""
    try:
        width = page.get_textlength(text, fontname=fontname, fontsize=fontsize)
        return width
    except:
        # 回退估算: 每个字符约 fontsize * 0.5 (英文) 或 fontsize * 0.6 (中文)
        return len(text) * fontsize * 0.55


def calculate_font_size_for_match(width, height, original_text, translated_text, page):
    """
    根据原始区域大小计算字体大小，使中文覆盖区域与英文一致
    
    核心思路：
    1. 估算原始英文的字体大小 (约为高度的1.2倍)
    2. 计算英文文本在原始字体大小下的显示宽度
    3. 根据中文字符数和目标宽度，计算合适的字体大小
    4. 考虑高度限制，可能需要换行
    """
    
    # 估算原始英文的字体大小
    # PDF中通常字体大小约为行高的0.7-0.8
    orig_fontsize_estimate = height * 1.25
    
    # 限制估算的字体大小
    orig_fontsize_estimate = max(6, min(orig_fontsize_estimate, 24))
    
    # 英文宽度 (使用原始估算字体大小)
    english_width = get_text_width(page, original_text, "helv", orig_fontsize_estimate)
    
    # 如果英文比文本框还宽，说明原始文本有换行
    # 此时需要按高度来计算
    if english_width > width:
        # 原始文本有多行，按高度计算
        # 估算原始行数
        avg_char_width = orig_fontsize_estimate * 0.5
        chars_per_line = width / avg_char_width
        num_lines = max(1, len(original_text) / chars_per_line)
        line_height = height / num_lines
        orig_fontsize_estimate = line_height * 0.85
        
        # 重新计算英文在每行的宽度
        english_width = width  # 每行宽度就是文本框宽度
    
    # 中文翻译后的字符数
    chinese_len = len(translated_text)
    
    if chinese_len == 0:
        return orig_fontsize_estimate * 0.8
    
    # 中文字符宽度比例 (约为英文的1.2-1.5倍)
    chinese_char_width_ratio = 1.3
    
    # 目标：让中文宽度 ≈ 英文宽度
    # chinese_len * fontsize * 0.6 ≈ english_width
    # fontsize ≈ english_width / (chinese_len * 0.6)
    target_fontsize = english_width / (chinese_len * 0.88)
    
    # 考虑中文实际显示时每个字符的宽度比例
    # 中文字符宽度约为 fontsize * 0.55-0.65 (使用simhei时)
    # 但翻译后文本可能包含标点和空格，需要调整
    # 纯中文部分宽度约为 fontsize * 0.6
    
    # 限制字体大小范围 (与原始字体大小相近)
    fontsize = max(orig_fontsize_estimate * 0.6, min(target_fontsize, orig_fontsize_estimate * 1.3))
    
    # 高度检查：如果计算出的字体大小会导致文本超出高度
    # 中文字符高度约为 fontsize * 0.8
    text_height = fontsize * 0.85
    if text_height > height:
        fontsize = height * 0.8
    
    return fontsize


def analyze_and_translate(doc):
    """分析并翻译所有页面"""
    total_pages = len(doc)
    print(f"总页数: {total_pages}\n")
    
    translated_count = 0
    failed_count = 0
    
    for page_num, page in enumerate(doc, 1):
        print(f"处理第 {page_num}/{total_pages} 页...")
        
        # 获取文本块
        blocks = page.get_text("blocks")
        
        # 过滤文本块并按Y坐标排序
        text_blocks = [b for b in blocks if b[6] == 0]
        text_blocks.sort(key=lambda b: b[1])
        
        # 嵌入字体到页面
        embed_font(page, FONT_NAME)
        
        for block in text_blocks:
            x0, y0, x1, y1, text, _, _ = block
            
            text = text.strip()
            if not text or len(text) < 2:
                continue
            
            # 翻译
            translated = translate_text(text)
            if not translated:
                failed_count += 1
                continue
            
            # 原始区域尺寸
            original_height = y1 - y0
            original_width = x1 - x0
            
            # 跳过太小的文本块
            if original_height < 5 or original_width < 20:
                continue
            
            # 覆盖原文 (白色矩形)
            rect = pymupdf.Rect(x0, y0, x1, y1)
            page.draw_rect(rect, color=pymupdf.pdfcolor["white"], fill=pymupdf.pdfcolor["white"])
            
            # 计算字体大小，使中文覆盖区域与英文一致
            fontsize = calculate_font_size_for_match(
                original_width, 
                original_height, 
                text, 
                translated,
                page
            )
            
            # 限制字体大小范围
            fontsize = max(6, min(fontsize, 18))
            
            # 插入中文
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
                failed_count += 1
        
        # 每页处理完后稍作延迟，避免API限流
        time.sleep(0.5)
    
    return translated_count, failed_count


def translate_pdf(input_path):
    """翻译PDF并保持排版"""
    
    # 生成输出文件名
    base_name = os.path.splitext(input_path)[0]
    output_path = f"{base_name}_中文.pdf"
    
    # 打开PDF
    print(f"打开PDF: {input_path}")
    doc = pymupdf.open(input_path)
    
    # 加载字体
    print(f"加载字体: {FONT_PATH}")
    load_font()
    
    # 翻译
    translated_count, failed_count = analyze_and_translate(doc)
    
    # 保存
    doc.save(output_path)
    doc.close()
    
    print(f"\n完成!")
    print(f"  翻译段落: {translated_count}")
    print(f"  失败段落: {failed_count}")
    print(f"  输出文件: {output_path}")
    
    return output_path


if __name__ == "__main__":
    translate_pdf(INPUT_PDF)
