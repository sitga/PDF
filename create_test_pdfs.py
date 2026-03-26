#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建测试 PDF 文件脚本
"""

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
except ImportError:
    print("正在安装 reportlab...")
    import subprocess
    subprocess.check_call(["pip", "install", "reportlab"])
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4

import os

# 创建测试PDF文件
for i in range(1, 4):
    filename = f'pdfs/测试文件_{i:02d}.pdf'
    c = canvas.Canvas(filename, pagesize=A4)
    c.setFont('Helvetica', 24)
    c.drawString(100, 700, f'Test PDF File {i}')
    c.drawString(100, 650, f'Page 1 of {i}')
    c.showPage()
    if i > 1:
        c.drawString(100, 700, f'Test PDF File {i} - Page 2')
        c.showPage()
    c.save()
    print(f'Created: {filename} with {i} page(s)')

# 创建一个非PDF文件
with open('pdfs/说明.txt', 'w', encoding='utf-8') as f:
    f.write('这是一个说明文件，应该被跳过')
print('Created: pdfs/说明.txt (should be skipped)')

print("\n测试文件创建完成！")
