#!/usr/bin/env python3
"""
运维操作工具集
"""

import subprocess
import logging
from typing import Dict, Any
import re

logger = logging.getLogger(__name__)

class OpsTools:
    """运维操作工具类"""
    
    def __init__(self):
        """初始化运维工具"""
        logger.info("运维操作工具初始化完成")
    
    def docker_images(self, filter: str = None) -> Dict[str, Any]:
        """列出所有Docker镜像"""
        try:
            # 构建命令
            command = "docker images"
            if filter:
                # 使用grep过滤结果
                command = f"docker images | grep -i '{filter}'"
            
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                # 解析镜像数据
                images = self._parse_docker_images_output(result.stdout)
                
                return {
                    "success": True,
                    "output": f"Docker镜像列表{f' (过滤: {filter})' if filter else ''}:",
                    "data": {
                        "raw_output": result.stdout,
                        "images": images,
                        "command": command,
                        "filter": filter
                    }
                }
            else:
                return {"success": False, "error": f"Docker命令执行失败: {result.stderr}"}
                
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Docker命令执行超时"}
        except Exception as e:
            logger.error(f"获取Docker镜像时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _parse_docker_images_output(self, output: str) -> list:
        """解析docker images命令的输出"""
        images = []
        lines = output.strip().split('\n')
        
        # 跳过标题行
        for line in lines[1:]:
            if line.strip():
                # 使用正则表达式解析
                # 格式示例: ollama/ollama                       latest             4a2a279b0520   7 days ago      2.27GB
                
                # 匹配模式：仓库名 + 多个空格 + TAG + 多个空格 + IMAGE_ID + 多个空格 + CREATED + 多个空格 + SIZE
                pattern = r'^(.+?)\s+(\S+)\s+(\S+)\s+(.+?)\s+(\S+)$'
                match = re.match(pattern, line.strip())
                
                if match:
                    repository = match.group(1).strip()
                    tag = match.group(2).strip()
                    image_id = match.group(3).strip()
                    created = match.group(4).strip()
                    size = match.group(5).strip()
                    
                    images.append({
                        "repository": repository,
                        "tag": tag,
                        "image_id": image_id,
                        "created": created,
                        "size": size
                    })
                else:
                    # 如果正则匹配失败，尝试简单的空格分割
                    parts = line.split()
                    if len(parts) >= 5:
                        # 从后往前解析
                        size = parts[-1]
                        created_parts = []
                        i = len(parts) - 2
                        
                        # 收集CREATED部分（可能包含多个单词）
                        while i >= 0 and parts[i] != "ago":
                            created_parts.insert(0, parts[i])
                            i -= 1
                        if i >= 0 and parts[i] == "ago":
                            created_parts.insert(0, parts[i])
                            i -= 1
                        
                        # 解析IMAGE_ID和TAG
                        if i >= 0:
                            image_id = parts[i]
                            i -= 1
                        else:
                            image_id = "unknown"
                        
                        if i >= 0:
                            tag = parts[i]
                            i -= 1
                        else:
                            tag = "unknown"
                        
                        # 剩下的都是REPOSITORY
                        repository = " ".join(parts[:i+1]) if i >= 0 else "unknown"
                        
                        images.append({
                            "repository": repository,
                            "tag": tag,
                            "image_id": image_id,
                            "created": " ".join(created_parts),
                            "size": size
                        })
        
        return images
    
    def docker_ps(self) -> Dict[str, Any]:
        """列出所有Docker容器"""
        try:
            result = subprocess.run("docker ps -a", shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                # 解析容器数据
                containers = self._parse_docker_ps_output(result.stdout)
                
                return {
                    "success": True,
                    "output": "Docker容器列表:",
                    "data": {
                        "raw_output": result.stdout,
                        "containers": containers,
                        "command": "docker ps -a"
                    }
                }
            else:
                return {"success": False, "error": f"Docker命令执行失败: {result.stderr}"}
                
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Docker命令执行超时"}
        except Exception as e:
            logger.error(f"获取Docker容器时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _parse_docker_ps_output(self, output: str) -> list:
        """解析docker ps命令的输出"""
        containers = []
        lines = output.strip().split('\n')
        
        # 跳过标题行
        for line in lines[1:]:
            if line.strip():
                # 使用正则表达式解析每一行
                # 格式: CONTAINER ID IMAGE COMMAND CREATED STATUS PORTS NAMES
                parts = line.split()
                if len(parts) >= 7:
                    container_id = parts[0]
                    image = parts[1]
                    command = parts[2]
                    created = parts[3]
                    status = parts[4]
                    ports = parts[5]
                    names = parts[6]
                    
                    containers.append({
                        "id": container_id,
                        "image": image,
                        "command": command,
                        "created": created,
                        "status": status,
                        "ports": ports,
                        "names": names
                    })
        
        return containers
