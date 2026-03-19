#!/usr/bin/env python3
"""
TranslatePDF - PDF翻译工具的命令行入口
用法:
    python run_translate.py input.pdf
    python run_translate.py input.pdf -o output.pdf
    python run_translate.py input.pdf --config config.json
"""

import sys
import os

# 将当前目录添加到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from translator import main

if __name__ == "__main__":
    main()
