#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PDF合并工具测试脚本
创建测试PDF文件并验证合并功能
"""

import os
import sys
import shutil
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    try:
        from PyPDF2 import PdfReader, PdfWriter
    except ImportError:
        print("错误：未安装PDF处理库，请运行以下命令安装：")
        print("  pip install pypdf")
        sys.exit(1)

from pdf_merger import PDFMerger, merge_pdf_folder


def create_test_pdf(file_path: str, page_count: int, title: str):
    """
    创建测试用的PDF文件
    
    参数:
        file_path: PDF文件保存路径
        page_count: 页数
        title: 文档标题
    """
    writer = PdfWriter()
    
    for i in range(page_count):
        writer.add_blank_page(width=612, height=792)
    
    with open(file_path, 'wb') as f:
        writer.write(f)
    
    print(f"  创建测试文件: {Path(file_path).name} ({page_count} 页)")


def create_corrupted_pdf(file_path: str):
    """
    创建损坏的PDF文件（用于测试错误处理）
    
    参数:
        file_path: PDF文件保存路径
    """
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("这不是一个有效的PDF文件")
    print(f"  创建损坏文件: {Path(file_path).name}")


def setup_test_environment():
    """设置测试环境，创建测试文件夹和测试PDF文件"""
    test_folder = Path(__file__).parent / "test_pdfs"
    output_file = test_folder / "merged_output.pdf"
    
    if test_folder.exists():
        shutil.rmtree(test_folder)
    
    test_folder.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "=" * 60)
    print("设置测试环境")
    print("=" * 60)
    print(f"测试文件夹: {test_folder}")
    print("\n创建测试PDF文件:")
    
    test_files = [
        ("01_文档A.pdf", 3, "文档A"),
        ("02_文档B.pdf", 2, "文档B"),
        ("03_文档C.pdf", 4, "文档C"),
        ("10_中文测试文档.pdf", 2, "中文测试"),
        ("20_测试文档_最终版.pdf", 3, "最终版"),
    ]
    
    for filename, pages, title in test_files:
        create_test_pdf(test_folder / filename, pages, title)
    
    create_corrupted_pdf(test_folder / "99_损坏文件.pdf")
    
    non_pdf_file = test_folder / "非PDF文件.txt"
    with open(non_pdf_file, 'w', encoding='utf-8') as f:
        f.write("这是一个文本文件，应该被跳过")
    print(f"  创建非PDF文件: {non_pdf_file.name}")
    
    return test_folder, output_file


def run_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("PDF合并工具测试")
    print("=" * 60)
    
    test_folder, output_file = setup_test_environment()
    
    print("\n" + "=" * 60)
    print("执行合并测试")
    print("=" * 60)
    
    success = merge_pdf_folder(str(test_folder), str(output_file))
    
    print("\n" + "=" * 60)
    print("验证测试结果")
    print("=" * 60)
    
    if not output_file.exists():
        print("✗ 测试失败: 输出文件不存在")
        return False
    
    try:
        reader = PdfReader(str(output_file))
        actual_pages = len(reader.pages)
        expected_pages = 3 + 2 + 4 + 2 + 3
        
        print(f"输出文件: {output_file}")
        print(f"预期总页数: {expected_pages}")
        print(f"实际总页数: {actual_pages}")
        
        if actual_pages == expected_pages:
            print("✓ 页数验证通过")
        else:
            print("✗ 页数验证失败")
            return False
            
    except Exception as e:
        print(f"✗ 读取输出文件失败: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("测试类功能测试")
    print("=" * 60)
    
    merger = PDFMerger(str(test_folder), str(test_folder / "test_output.pdf"))
    pdf_files = merger.get_pdf_files()
    
    print(f"找到PDF文件数: {len(pdf_files)}")
    expected_pdf_count = 7
    if len(pdf_files) == expected_pdf_count:
        print(f"✓ PDF文件数量正确 ({expected_pdf_count}，含已生成的merged_output.pdf)")
    else:
        print(f"✗ PDF文件数量错误，预期 {expected_pdf_count}，实际 {len(pdf_files)}")
        return False
    
    print("\n文件排序验证:")
    for i, f in enumerate(pdf_files, 1):
        print(f"  {i}. {f.name}")
    
    sorted_names = [f.name for f in pdf_files]
    expected_order = [
        "01_文档A.pdf",
        "02_文档B.pdf", 
        "03_文档C.pdf",
        "10_中文测试文档.pdf",
        "20_测试文档_最终版.pdf",
        "99_损坏文件.pdf",
        "merged_output.pdf"
    ]
    
    if sorted_names == expected_order:
        print("✓ 文件排序正确")
    else:
        print("✗ 文件排序错误")
        return False
    
    print("\n" + "=" * 60)
    print("清理测试文件")
    print("=" * 60)
    
    cleanup = input("是否删除测试文件夹? (y/n): ").strip().lower()
    if cleanup == 'y':
        shutil.rmtree(test_folder)
        print(f"已删除: {test_folder}")
    else:
        print(f"保留测试文件夹: {test_folder}")
    
    print("\n" + "=" * 60)
    print("✓ 所有测试通过!")
    print("=" * 60)
    return True


def test_empty_folder():
    """测试空文件夹情况"""
    print("\n" + "=" * 60)
    print("测试空文件夹处理")
    print("=" * 60)
    
    test_folder = Path(__file__).parent / "empty_test_folder"
    test_folder.mkdir(exist_ok=True)
    
    success = merge_pdf_folder(str(test_folder))
    
    shutil.rmtree(test_folder)
    
    if not success:
        print("✓ 空文件夹处理正确（返回失败）")
        return True
    else:
        print("✗ 空文件夹处理错误")
        return False


def test_nonexistent_folder():
    """测试不存在的文件夹"""
    print("\n" + "=" * 60)
    print("测试不存在的文件夹处理")
    print("=" * 60)
    
    success = merge_pdf_folder("/不存在的文件夹路径/abc123")
    
    if not success:
        print("✓ 不存在的文件夹处理正确（返回失败）")
        return True
    else:
        print("✗ 不存在的文件夹处理错误")
        return False


if __name__ == "__main__":
    all_passed = True
    
    all_passed = run_tests() and all_passed
    all_passed = test_empty_folder() and all_passed
    all_passed = test_nonexistent_folder() and all_passed
    
    print("\n" + "=" * 60)
    if all_passed:
        print("全部测试通过! ✓")
    else:
        print("部分测试失败! ✗")
    print("=" * 60)
