#!/usr/bin/env python3
"""
文件操作工具集
"""

import os
import subprocess
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class FileTools:
    """文件操作工具类"""
    
    def __init__(self):
        """初始化文件工具"""
        logger.info("文件操作工具初始化完成")
    
    def list_files(self, path: str = ".") -> Dict[str, Any]:
        """列出指定目录的文件和文件夹"""
        try:
            if not os.path.exists(path):
                return {"success": False, "error": f"路径不存在: {path}"}
            
            items = []
            for item in os.listdir(path):
                item_path = os.path.join(path, item)
                item_type = "目录" if os.path.isdir(item_path) else "文件"
                size = os.path.getsize(item_path) if os.path.isfile(item_path) else 0
                
                items.append({
                    "name": item,
                    "type": item_type,
                    "size": size,
                    "path": item_path
                })
            
            # 按类型和名称排序
            items.sort(key=lambda x: (x["type"] == "文件", x["name"].lower()))
            
            return {
                "success": True,
                "output": f"目录 {path} 的内容:",
                "data": {
                    "path": path,
                    "items": items,
                    "total_files": len([i for i in items if i["type"] == "文件"]),
                    "total_dirs": len([i for i in items if i["type"] == "目录"])
                }
            }
            
        except Exception as e:
            logger.error(f"列出文件时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def read_file(self, file_path: str) -> Dict[str, Any]:
        """读取文件内容"""
        try:
            if not os.path.exists(file_path):
                return {"success": False, "error": f"文件不存在: {file_path}"}
            
            if not os.path.isfile(file_path):
                return {"success": False, "error": f"路径不是文件: {file_path}"}
            
            # 检查文件大小
            file_size = os.path.getsize(file_path)
            if file_size > 1024 * 1024:  # 1MB
                return {"success": False, "error": f"文件过大 ({file_size} bytes)，请使用其他工具"}
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                "success": True,
                "output": f"文件 {file_path} 的内容:",
                "data": {
                    "file_path": file_path,
                    "content": content,
                    "size": file_size,
                    "lines": len(content.splitlines())
                }
            }
            
        except UnicodeDecodeError:
            return {"success": False, "error": f"文件编码不支持: {file_path}"}
        except Exception as e:
            logger.error(f"读取文件时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def find_file(self, filename: str, search_path: str = "/home") -> Dict[str, Any]:
        """使用系统find命令查找文件"""
        try:
            # 构建find命令
            command = f"find {search_path} -name '*{filename}*' -type f 2>/dev/null"
            
            # 执行命令
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode != 0 and not result.stdout.strip():
                return {"success": False, "error": f"未找到文件: {filename}"}
            
            # 解析结果
            files = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    try:
                        file_stat = os.stat(line.strip())
                        files.append({
                            "path": line.strip(),
                            "name": os.path.basename(line.strip()),
                            "size": file_stat.st_size,
                            "modified": file_stat.st_mtime
                        })
                    except Exception:
                        continue
            
            if files:
                return {
                    "success": True,
                    "output": f"找到 {len(files)} 个匹配的文件:",
                    "data": {
                        "filename": filename,
                        "search_path": search_path,
                        "found_files": files,
                        "count": len(files)
                    }
                }
            else:
                return {"success": False, "error": f"未找到文件: {filename}"}
                
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "搜索超时"}
        except Exception as e:
            logger.error(f"查找文件时出错: {str(e)}")
            return {"success": False, "error": str(e)}
