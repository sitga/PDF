#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
创建测试用PDF文件
"""

from PyPDF2 import PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io
import os


def create_test_pdf(filename, content, title):
    """
    创建一个简单的PDF测试文件
    """
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    
    # 绘制标题
    can.setFont("Helvetica-Bold", 24)
    can.drawString(100, 700, title)
    
    # 绘制内容
    can.setFont("Helvetica", 12)
    y_position = 650
    for line in content.split('\n'):
        can.drawString(100, y_position, line)
        y_position -= 20
    
    # 绘制页码信息
    can.setFont("Helvetica-Oblique", 10)
    can.drawString(100, 50, f"文件: {filename}")
    
    can.save()
    packet.seek(0)
    
    # 写入文件
    with open(filename, 'wb') as f:
        f.write(packet.getvalue())
    
    print(f"已创建: {filename}")


def main():
    """
    创建多个测试PDF文件
    """
    output_dir = "./pdf_files"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 创建测试PDF文件
    test_files = [
        ("01_封面.pdf", "这是第一页内容\n包含标题和简介", "文档封面"),
        ("02_第一章.pdf", "第一章内容\n这里是第一章的详细内容\n包含多个段落和说明", "第一章"),
        ("03_第二章.pdf", "第二章内容\n这里是第二章的内容\n继续扩展文档内容", "第二章"),
        ("04_第三章.pdf", "第三章内容\n最后一章的内容\n文档的结尾部分", "第三章"),
        ("05_附录.pdf", "附录内容\n包含参考资料和索引", "附录"),
    ]
    
    for filename, content, title in test_files:
        full_path = os.path.join(output_dir, filename)
        create_test_pdf(full_path, content, title)
    
    # 创建一个非PDF文件用于测试跳过功能
    with open(os.path.join(output_dir, "readme.txt"), 'w', encoding='utf-8') as f:
        f.write("这是一个文本文件，应该被跳过\n")
    
    print("\n测试文件创建完成!")
    print(f"文件位于: {os.path.abspath(output_dir)}")


if __name__ == "__main__":
    main()
