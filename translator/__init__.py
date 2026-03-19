"""
PDF Translator - 模块化翻译工具
支持多种翻译API，保持PDF原版式
"""

import os
import time
import argparse
import json
from pathlib import Path

try:
    import pymupdf
except ImportError:
    print("请安装 pymupdf: pip install pymupdf")

try:
    from deep_translator import GoogleTranslator, DeepL, MyMemoryTranslator
except ImportError:
    print("请安装 deep-translator: pip install deep-translator")


class PDFTranslator:
    """PDF翻译器类"""
    
    # 默认配置
    DEFAULT_SOURCE_LANG = "en"
    DEFAULT_TARGET_LANG = "zh-CN"
    DEFAULT_FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"
    DEFAULT_FONT_NAME = "ChineseFont"
    
    def __init__(self, config: dict = None):
        """初始化翻译器"""
        self.config = config or {}
        self.source_lang = self.config.get("source_lang", self.DEFAULT_SOURCE_LANG)
        self.target_lang = self.config.get("target_lang", self.DEFAULT_TARGET_LANG)
        self.font_path = self.config.get("font_path", self.DEFAULT_FONT_PATH)
        self.font_name = self.config.get("font_name", self.DEFAULT_FONT_NAME)
        self.translator_type = self.config.get("translator", "google")
        
        self._font_buffer = None
        self._translator = self._create_translator()
    
    def _create_translator(self):
        """创建翻译器实例"""
        if self.translator_type == "google":
            return GoogleTranslator(source=self.source_lang, target=self.target_lang)
        elif self.translator_type == "deepl":
            api_key = self.config.get("deepl_api_key", "")
            return DeepL(api_key=api_key, use_free=True)
        elif self.translator_type == "mymemory":
            return MyMemoryTranslator(source=self.source_lang, target=self.target_lang)
        else:
            return GoogleTranslator(source=self.source_lang, target=self.target_lang)
    
    def load_font(self):
        """加载字体到内存"""
        if self._font_buffer is None:
            with open(self.font_path, "rb") as f:
                self._font_buffer = f.read()
    
    def embed_font(self, page):
        """在页面中嵌入字体"""
        page.insert_font(fontname=self.font_name, fontbuffer=self._font_buffer)
    
    def translate_text(self, text: str) -> str:
        """翻译文本，带重试机制"""
        text = text.strip()
        if not text or len(text) < 2:
            return None
        
        for retry in range(3):
            try:
                result = self._translator.translate(text)
                if result:
                    return result
            except Exception as e:
                print(f"    重试 {retry+1}/3: {str(e)[:50]}")
                time.sleep(1)
        return None
    
    def get_text_width(self, page, text, fontsize):
        """计算文本显示宽度"""
        try:
            return page.get_textlength(text, fontname="helv", fontsize=fontsize)
        except:
            return len(text) * fontsize * 0.55
    
    def calculate_font_size(self, width, height, original_text, translated_text, page):
        """根据原始区域计算字体大小"""
        orig_fontsize = max(6, min(height * 1.25, 24))
        
        english_width = self.get_text_width(page, original_text, orig_fontsize)
        
        if english_width > width:
            avg_char_width = orig_fontsize * 0.5
            chars_per_line = width / avg_char_width
            num_lines = max(1, len(original_text) / chars_per_line)
            line_height = height / num_lines
            orig_fontsize = line_height * 0.85
            english_width = width
        
        chinese_len = len(translated_text) if translated_text else 0
        
        if chinese_len == 0:
            return orig_fontsize * 0.8
        
        target_fontsize = english_width / (chinese_len * 0.88)
        fontsize = max(orig_fontsize * 0.6, min(target_fontsize, orig_fontsize * 1.3))
        
        text_height = fontsize * 0.85
        if text_height > height:
            fontsize = height * 0.8
        
        return fontsize
    
    def translate_page(self, page, progress_callback=None):
        """翻译单个页面"""
        blocks = page.get_text("blocks")
        text_blocks = [b for b in blocks if b[6] == 0]
        text_blocks.sort(key=lambda b: b[1])
        
        self.embed_font(page)
        
        translated_count = 0
        failed_count = 0
        
        for i, block in enumerate(text_blocks):
            x0, y0, x1, y1, text, _, _ = block
            
            text = text.strip()
            if not text or len(text) < 2:
                continue
            
            translated = self.translate_text(text)
            if not translated:
                failed_count += 1
                continue
            
            original_height = y1 - y0
            original_width = x1 - x0
            
            if original_height < 5 or original_width < 20:
                continue
            
            # 覆盖原文
            rect = pymupdf.Rect(x0, y0, x1, y1)
            page.draw_rect(rect, color=pymupdf.pdfcolor["white"], fill=pymupdf.pdfcolor["white"])
            
            fontsize = self.calculate_font_size(original_width, original_height, text, translated, page)
            fontsize = max(6, min(fontsize, 18))
            
            try:
                page.insert_text(
                    pymupdf.Point(x0, y0 + fontsize * 0.8),
                    translated,
                    fontname=self.font_name,
                    fontsize=fontsize,
                    color=pymupdf.pdfcolor["black"]
                )
                translated_count += 1
            except Exception as e:
                print(f"    插入文本失败: {str(e)[:30]}")
                failed_count += 1
            
            if progress_callback:
                progress_callback(i + 1, len(text_blocks))
        
        time.sleep(0.3)
        return translated_count, failed_count
    
    def translate(self, input_path: str, output_path: str = None, progress_callback=None):
        """翻译PDF文件"""
        input_path = Path(input_path)
        
        if output_path is None:
            output_path = input_path.parent / f"{input_path.stem}_中文{input_path.suffix}"
        
        print(f"打开PDF: {input_path}")
        doc = pymupdf.open(input_path)
        
        print(f"加载字体: {self.font_path}")
        self.load_font()
        
        total_pages = len(doc)
        total_translated = 0
        total_failed = 0
        
        for page_num in range(total_pages):
            print(f"处理第 {page_num + 1}/{total_pages} 页...")
            page = doc[page_num]
            translated, failed = self.translate_page(page, progress_callback)
            total_translated += translated
            total_failed += failed
        
        doc.save(str(output_path))
        doc.close()
        
        print(f"\n完成!")
        print(f"  翻译段落: {total_translated}")
        print(f"  失败段落: {total_failed}")
        print(f"  输出文件: {output_path}")
        
        return str(output_path)


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(description="PDF翻译工具 - 保持原版式")
    parser.add_argument("input", help="输入PDF文件路径")
    parser.add_argument("-o", "--output", help="输出PDF文件路径")
    parser.add_argument("-c", "--config", help="配置文件路径 (JSON)")
    parser.add_argument("-t", "--translator", default="google", 
                        choices=["google", "deepl", "mymemory"], 
                        help="翻译引擎 (默认: google)")
    parser.add_argument("--deepl-api-key", help="DeepL API密钥")
    parser.add_argument("--font", help="中文字体路径")
    
    args = parser.parse_args()
    
    # 加载配置
    config = {}
    if args.config and Path(args.config).exists():
        with open(args.config) as f:
            config = json.load(f)
    
    # 命令行参数覆盖配置
    if args.translator:
        config["translator"] = args.translator
    if args.deepl_api_key:
        config["deepl_api_key"] = args.deepl_api_key
    if args.font:
        config["font_path"] = args.font
    
    # 执行翻译
    translator = PDFTranslator(config)
    translator.translate(args.input, args.output)


if __name__ == "__main__":
    main()
