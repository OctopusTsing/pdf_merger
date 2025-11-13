#!/usr/bin/env python3
"""
创建示例PDF文件用于测试合并功能
"""

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import os

def create_sample_pdf(filename, content):
    """创建简单的PDF文件"""
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    
    # 设置字体和大小
    c.setFont("Helvetica", 12)
    
    # 添加标题
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 100, f"Sample PDF: {filename}")
    
    # 添加内容
    c.setFont("Helvetica", 12)
    y_position = height - 150
    
    lines = content.split('\n')
    for line in lines:
        if y_position < 100:  # 如果接近页面底部，创建新页面
            c.showPage()
            y_position = height - 100
        
        c.drawString(100, y_position, line)
        y_position -= 20
    
    c.save()
    print(f"Created: {filename}")

if __name__ == "__main__":
    # 创建测试用的PDF文件
    test_files = [
        ("sample1.pdf", "这是第一个测试PDF文件\n\n包含一些示例文本内容\n用于测试PDF合并功能\n\n页面1内容\n页面2内容"),
        ("sample2.pdf", "这是第二个测试PDF文件\n\n包含不同的文本内容\n用于验证合并顺序\n\n第二份文档的内容"),
        ("sample3.pdf", "这是第三个测试PDF文件\n\n包含更多测试内容\n确保合并功能正常工作\n\n第三份文档\n最终测试")
    ]
    
    for filename, content in test_files:
        create_sample_pdf(filename, content)
    
    print(f"\n创建了 {len(test_files)} 个示例PDF文件用于测试")
    print("现在可以运行 python run.py 来测试PDF合并功能")