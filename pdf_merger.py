#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PDF批量合并工具
功能：自动读取指定文件夹内所有PDF文件，按文件名顺序批量合并为一个完整PDF文档
"""

import os
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    try:
        from PyPDF2 import PdfReader, PdfWriter
    except ImportError:
        print("错误：未安装PDF处理库，请运行以下命令安装：")
        print("  pip install pypdf")
        print("  或")
        print("  pip install PyPDF2")
        sys.exit(1)


class PDFMerger:
    """PDF合并器类，负责处理PDF文件的合并操作"""
    
    def __init__(self, input_folder: str, output_file: str):
        """
        初始化PDF合并器
        
        参数:
            input_folder: 输入文件夹路径
            output_file: 输出PDF文件路径
        """
        self.input_folder = Path(input_folder)
        self.output_file = Path(output_file)
        self.merged_files = []
        self.total_pages = 0
        self.failed_files = []
        
    def get_pdf_files(self) -> list:
        """
        获取文件夹内所有PDF文件，按文件名排序
        
        返回:
            排序后的PDF文件路径列表
        """
        if not self.input_folder.exists():
            print(f"错误：文件夹不存在 - {self.input_folder}")
            return []
        
        pdf_files = []
        for file_path in self.input_folder.iterdir():
            if file_path.is_file() and file_path.suffix.lower() == '.pdf':
                pdf_files.append(file_path)
        
        pdf_files.sort(key=lambda x: x.name.lower())
        return pdf_files
    
    def merge_pdfs(self) -> bool:
        """
        合并所有PDF文件
        
        返回:
            合并是否成功
        """
        pdf_files = self.get_pdf_files()
        
        if not pdf_files:
            print("警告：未找到任何PDF文件")
            return False
        
        print(f"\n{'='*60}")
        print(f"PDF批量合并工具")
        print(f"{'='*60}")
        print(f"输入文件夹: {self.input_folder}")
        print(f"输出文件: {self.output_file}")
        print(f"发现PDF文件数量: {len(pdf_files)}")
        print(f"{'='*60}\n")
        
        writer = PdfWriter()
        
        for pdf_path in pdf_files:
            try:
                reader = PdfReader(str(pdf_path))
                page_count = len(reader.pages)
                
                for page in reader.pages:
                    writer.add_page(page)
                
                self.merged_files.append({
                    'name': pdf_path.name,
                    'pages': page_count
                })
                self.total_pages += page_count
                
                print(f"  [成功] {pdf_path.name} ({page_count} 页)")
                
            except Exception as e:
                self.failed_files.append({
                    'name': pdf_path.name,
                    'error': str(e)
                })
                print(f"  [失败] {pdf_path.name} - 错误: {e}")
        
        if not self.merged_files:
            print("\n错误：没有成功合并任何PDF文件")
            return False
        
        output_dir = self.output_file.parent
        if not output_dir.exists():
            output_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(self.output_file, 'wb') as output:
                writer.write(output)
        except Exception as e:
            print(f"\n错误：写入输出文件失败 - {e}")
            return False
        
        self._print_summary()
        return True
    
    def _print_summary(self):
        """打印合并统计信息"""
        print(f"\n{'='*60}")
        print("合并统计信息")
        print(f"{'='*60}")
        print(f"成功合并文件数: {len(self.merged_files)}")
        print(f"合并总页数: {self.total_pages}")
        print(f"输出文件: {self.output_file}")
        
        if self.merged_files:
            print(f"\n已合并文件列表:")
            for i, file_info in enumerate(self.merged_files, 1):
                print(f"  {i}. {file_info['name']} ({file_info['pages']} 页)")
        
        if self.failed_files:
            print(f"\n失败文件数: {len(self.failed_files)}")
            print("失败文件列表:")
            for file_info in self.failed_files:
                print(f"  - {file_info['name']}: {file_info['error']}")
        
        print(f"{'='*60}\n")


def merge_pdf_folder(input_folder: str, output_file: str = None) -> bool:
    """
    合并指定文件夹内的所有PDF文件
    
    参数:
        input_folder: 输入文件夹路径
        output_file: 输出PDF文件路径（可选，默认为输入文件夹内的merged_output.pdf）
    
    返回:
        合并是否成功
    """
    input_path = Path(input_folder)
    
    if output_file is None:
        output_file = input_path / "merged_output.pdf"
    
    merger = PDFMerger(input_folder, output_file)
    return merger.merge_pdfs()


def main():
    """主函数，处理命令行参数并执行合并操作"""
    if len(sys.argv) < 2:
        print("使用方法:")
        print(f"  python {sys.argv[0]} <输入文件夹路径> [输出文件路径]")
        print("\n示例:")
        print(f"  python {sys.argv[0]} ./pdf_folder")
        print(f"  python {sys.argv[0]} ./pdf_folder ./output/merged.pdf")
        print("\n说明:")
        print("  - 如果不指定输出文件路径，默认输出到输入文件夹内的 merged_output.pdf")
        print("  - 支持中文文件名和中文路径")
        print("  - 自动跳过非PDF文件和损坏的PDF文件")
        return
    
    input_folder = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = merge_pdf_folder(input_folder, output_file)
    
    if success:
        print("✓ PDF合并完成！")
    else:
        print("✗ PDF合并失败！")
        sys.exit(1)


if __name__ == "__main__":
    main()
