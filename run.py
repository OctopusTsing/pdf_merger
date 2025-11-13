#!/usr/bin/env python3
"""
PDF合并工具启动脚本
支持Mac和Windows系统
"""

import sys
import os

# 将当前目录添加到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from pdf_merger import main
    main()
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保已安装所需依赖: pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"程序启动失败: {e}")
    sys.exit(1)