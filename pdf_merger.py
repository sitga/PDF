#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF 批量合并工具
==============
功能：自动读取指定文件夹内所有 PDF 文件，按文件名顺序批量合并为一个完整 PDF 文档
作者：AI Assistant
日期：2026-03-26

依赖库：
    - PyPDF2 (PDF 处理核心库)

安装依赖：
    pip install PyPDF2
"""

import os
import sys
from pathlib import Path
from typing import List, Tuple, Optional
from datetime import datetime

# 导入 PDF 处理库
try:
    from PyPDF2 import PdfMerger, PdfReader
except ImportError:
    print("错误：缺少必要的依赖库 PyPDF2")
    print("请运行以下命令安装：pip install PyPDF2")
    sys.exit(1)


class PDFMergerTool:
    """
    PDF 批量合并工具类
    
    功能：
        - 自动扫描指定目录下的所有 PDF 文件
        - 按文件名排序后合并
        - 自动跳过非 PDF 文件和损坏的 PDF 文件
        - 支持中文文件名和中文路径
        - 输出合并统计信息
    """
    
    def __init__(self, input_folder: str, output_file: str):
        """
        初始化 PDF 合并工具
        
        参数：
            input_folder: 输入文件夹路径（包含待合并的 PDF 文件）
            output_file: 输出合并后的 PDF 文件路径
        """
        self.input_folder = Path(input_folder)
        self.output_file = Path(output_file)
        
        # 统计信息
        self.success_files: List[str] = []      # 成功合并的文件列表
        self.failed_files: List[Tuple[str, str]] = []  # 失败的文件列表 (文件名, 错误原因)
        self.skipped_files: List[str] = []      # 跳过的非 PDF 文件列表
        self.total_pages: int = 0               # 合并总页数
    
    def _get_pdf_files(self) -> List[Path]:
        """
        获取指定文件夹中的所有 PDF 文件，并按文件名排序
        
        返回：
            按文件名排序后的 PDF 文件路径列表
        """
        pdf_files = []
        
        # 检查输入文件夹是否存在
        if not self.input_folder.exists():
            raise FileNotFoundError(f"输入文件夹不存在: {self.input_folder}")
        
        if not self.input_folder.is_dir():
            raise NotADirectoryError(f"指定的路径不是文件夹: {self.input_folder}")
        
        # 遍历文件夹中的所有文件
        for item in self.input_folder.iterdir():
            if item.is_file():
                # 检查文件扩展名（不区分大小写）
                if item.suffix.lower() == '.pdf':
                    pdf_files.append(item)
                else:
                    # 记录非 PDF 文件
                    self.skipped_files.append(item.name)
        
        # 按文件名排序（支持中文文件名）
        pdf_files.sort(key=lambda x: x.name)
        
        return pdf_files
    
    def _validate_pdf(self, pdf_path: Path) -> Tuple[bool, Optional[int], Optional[str]]:
        """
        验证 PDF 文件是否有效，并返回页数
        
        参数：
            pdf_path: PDF 文件路径
            
        返回：
            (是否有效, 页数, 错误信息)
        """
        try:
            # 尝试读取 PDF 文件
            reader = PdfReader(str(pdf_path))
            page_count = len(reader.pages)
            return True, page_count, None
        except Exception as e:
            # 捕获所有异常，标记为损坏文件
            error_msg = str(e)
            return False, None, error_msg
    
    def merge(self) -> bool:
        """
        执行 PDF 合并操作
        
        返回：
            合并是否成功
        """
        print("=" * 60)
        print("PDF 批量合并工具")
        print("=" * 60)
        print(f"输入文件夹: {self.input_folder.absolute()}")
        print(f"输出文件: {self.output_file.absolute()}")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 60)
        
        try:
            # 获取所有 PDF 文件
            pdf_files = self._get_pdf_files()
            
            if not pdf_files:
                print("警告：未找到任何 PDF 文件")
                return False
            
            print(f"发现 {len(pdf_files)} 个 PDF 文件")
            print("-" * 60)
            
            # 创建 PDF 合并器
            merger = PdfMerger()
            
            # 逐个处理 PDF 文件
            for index, pdf_path in enumerate(pdf_files, 1):
                print(f"[{index}/{len(pdf_files)}] 正在处理: {pdf_path.name}")
                
                # 验证 PDF 文件
                is_valid, page_count, error_msg = self._validate_pdf(pdf_path)
                
                if not is_valid:
                    print(f"      ⚠ 跳过损坏文件: {error_msg}")
                    self.failed_files.append((pdf_path.name, error_msg))
                    continue
                
                try:
                    # 追加到合并器
                    merger.append(str(pdf_path))
                    self.success_files.append(pdf_path.name)
                    self.total_pages += page_count
                    print(f"      ✓ 成功添加 ({page_count} 页)")
                except Exception as e:
                    error_msg = str(e)
                    print(f"      ✗ 合并失败: {error_msg}")
                    self.failed_files.append((pdf_path.name, error_msg))
            
            print("-" * 60)
            
            # 检查是否有成功合并的文件
            if not self.success_files:
                print("错误：没有成功合并任何 PDF 文件")
                merger.close()
                return False
            
            # 确保输出目录存在
            output_dir = self.output_file.parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 写入合并后的文件
            print(f"正在保存合并后的文件...")
            merger.write(str(self.output_file))
            merger.close()
            
            print(f"✓ 合并完成: {self.output_file.absolute()}")
            return True
            
        except Exception as e:
            print(f"✗ 合并过程中发生错误: {str(e)}")
            return False
    
    def print_statistics(self):
        """
        打印合并统计信息
        """
        print("=" * 60)
        print("合并统计信息")
        print("=" * 60)
        
        # 成功合并的文件
        print(f"\n【成功合并】共 {len(self.success_files)} 个文件:")
        if self.success_files:
            for i, filename in enumerate(self.success_files, 1):
                print(f"  {i}. {filename}")
        else:
            print("  无")
        
        # 跳过的非 PDF 文件
        print(f"\n【跳过文件】共 {len(self.skipped_files)} 个非 PDF 文件:")
        if self.skipped_files:
            for i, filename in enumerate(self.skipped_files, 1):
                print(f"  {i}. {filename}")
        else:
            print("  无")
        
        # 失败的文件
        print(f"\n【失败文件】共 {len(self.failed_files)} 个文件:")
        if self.failed_files:
            for i, (filename, error) in enumerate(self.failed_files, 1):
                print(f"  {i}. {filename}")
                print(f"     原因: {error}")
        else:
            print("  无")
        
        # 汇总信息
        print("\n" + "=" * 60)
        print("汇总")
        print("=" * 60)
        print(f"成功合并文件数: {len(self.success_files)}")
        print(f"合并总页数: {self.total_pages}")
        print(f"跳过文件数: {len(self.skipped_files)}")
        print(f"失败文件数: {len(self.failed_files)}")
        print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)


def main():
    """
    主函数 - 命令行入口
    
    使用方法：
        python pdf_merger.py <输入文件夹> <输出文件>
        
    示例：
        python pdf_merger.py ./pdfs ./output/merged.pdf
    """
    # 默认配置
    default_input_folder = "./pdfs"
    default_output_file = "./output/merged.pdf"
    
    # 解析命令行参数
    if len(sys.argv) >= 3:
        input_folder = sys.argv[1]
        output_file = sys.argv[2]
    elif len(sys.argv) == 2:
        input_folder = sys.argv[1]
        output_file = default_output_file
    else:
        input_folder = default_input_folder
        output_file = default_output_file
    
    # 创建合并工具实例
    merger = PDFMergerTool(input_folder, output_file)
    
    # 执行合并
    success = merger.merge()
    
    # 打印统计信息
    merger.print_statistics()
    
    # 返回退出码
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
