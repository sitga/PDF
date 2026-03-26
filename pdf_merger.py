#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
批量PDF文件自动合并工具
功能：自动读取指定文件夹内所有PDF文件，按文件名顺序批量合并为一个完整PDF文档
"""

import os
import sys
from PyPDF2 import PdfWriter, PdfReader


def get_pdf_files(folder_path):
    """
    获取指定文件夹内所有PDF文件，按文件名排序
    
    参数:
        folder_path (str): 文件夹路径
        
    返回:
        list: 排序后的PDF文件路径列表
    """
    pdf_files = []
    
    # 检查文件夹是否存在
    if not os.path.exists(folder_path):
        print(f"错误：文件夹不存在 - {folder_path}")
        return pdf_files
    
    # 遍历文件夹
    for filename in os.listdir(folder_path):
        # 构建完整文件路径
        file_path = os.path.join(folder_path, filename)
        
        # 检查是否为文件且后缀为.pdf（不区分大小写）
        if os.path.isfile(file_path) and filename.lower().endswith('.pdf'):
            pdf_files.append(file_path)
    
    # 按文件名排序（支持中文排序）
    pdf_files.sort(key=lambda x: os.path.basename(x))
    
    return pdf_files


def is_valid_pdf(file_path):
    """
    检查PDF文件是否有效（未损坏）
    
    参数:
        file_path (str): PDF文件路径
        
    返回:
        bool: True表示有效，False表示损坏或无法读取
    """
    try:
        with open(file_path, 'rb') as file:
            reader = PdfReader(file)
            # 尝试读取第一页，验证文件完整性
            if len(reader.pages) > 0:
                return True
        return False
    except Exception:
        return False


def merge_pdfs(pdf_files, output_path):
    """
    合并多个PDF文件为一个
    
    参数:
        pdf_files (list): PDF文件路径列表
        output_path (str): 输出文件路径
        
    返回:
        tuple: (成功合并的文件列表, 总页数, 失败的文件列表)
    """
    merger = PdfWriter()
    successful_files = []
    failed_files = []
    total_pages = 0
    
    for pdf_file in pdf_files:
        filename = os.path.basename(pdf_file)
        
        # 检查PDF是否有效
        if not is_valid_pdf(pdf_file):
            failed_files.append(filename)
            print(f"跳过损坏文件: {filename}")
            continue
        
        try:
            # 读取并添加PDF
            with open(pdf_file, 'rb') as file:
                reader = PdfReader(file)
                page_count = len(reader.pages)
                
                for page in reader.pages:
                    merger.add_page(page)
                
                successful_files.append(filename)
                total_pages += page_count
                print(f"已添加: {filename} ({page_count}页)")
        
        except Exception as e:
            failed_files.append(filename)
            print(f"处理失败 {filename}: {str(e)}")
    
    # 写入合并后的文件
    if successful_files:
        try:
            with open(output_path, 'wb') as output_file:
                merger.write(output_file)
            print(f"\n合并完成！文件已保存至: {output_path}")
        except Exception as e:
            print(f"保存文件失败: {str(e)}")
            failed_files.extend(successful_files)
            successful_files = []
            total_pages = 0
    
    return successful_files, total_pages, failed_files


def main():
    """
    主函数：处理命令行参数并执行PDF合并
    """
    # 默认配置
    input_folder = "./pdf_files"   # 输入文件夹
    output_file = "./merged.pdf"   # 输出文件
    
    # 处理命令行参数
    if len(sys.argv) > 1:
        input_folder = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    # 转换为绝对路径
    input_folder = os.path.abspath(input_folder)
    output_file = os.path.abspath(output_file)
    
    print("=" * 60)
    print("批量PDF合并工具".center(60))
    print("=" * 60)
    print(f"输入文件夹: {input_folder}")
    print(f"输出文件: {output_file}")
    print("-" * 60)
    
    # 获取PDF文件列表
    pdf_files = get_pdf_files(input_folder)
    
    if not pdf_files:
        print("未找到任何PDF文件！")
        print("\n使用方法:")
        print(f"  python {os.path.basename(__file__)} [输入文件夹路径] [输出文件路径]")
        print("\n示例:")
        print(f"  python {os.path.basename(__file__)} ./my_pdfs ./combined.pdf")
        return
    
    print(f"找到 {len(pdf_files)} 个PDF文件\n")
    
    # 执行合并
    successful_files, total_pages, failed_files = merge_pdfs(pdf_files, output_file)
    
    # 打印统计信息
    print("\n" + "=" * 60)
    print("合并统计".center(60))
    print("=" * 60)
    
    print(f"\n成功合并文件数: {len(successful_files)}")
    
    if successful_files:
        print("成功合并的文件:")
        for i, filename in enumerate(successful_files, 1):
            print(f"  {i}. {filename}")
    
    if failed_files:
        print(f"\n失败/跳过文件数: {len(failed_files)}")
        print("失败/跳过的文件:")
        for i, filename in enumerate(failed_files, 1):
            print(f"  {i}. {filename}")
    
    print(f"\n合并总页数: {total_pages}")
    print("=" * 60)


if __name__ == "__main__":
    main()
