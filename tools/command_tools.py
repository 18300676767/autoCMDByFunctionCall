#!/usr/bin/env python3
"""
命令操作工具集
"""

import subprocess
import platform
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class CommandTools:
    """命令操作工具类"""
    
    def __init__(self):
        """初始化命令工具"""
        logger.info("命令操作工具初始化完成")
    
    def execute_command(self, command: str) -> Dict[str, Any]:
        """执行系统命令"""
        try:
            # 安全检查
            if self._is_dangerous_command(command):
                return {"success": False, "error": f"危险命令被阻止: {command}"}
            
            logger.info(f"执行命令: {command}")
            
            # 执行命令
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "success": result.returncode == 0,
                "output": f"命令执行结果:",
                "data": {
                    "command": command,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "returncode": result.returncode
                }
            }
            
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "命令执行超时"}
        except Exception as e:
            logger.error(f"执行命令时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        try:
            info = {
                "platform": platform.system(),
                "platform_version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version()
            }
            
            # 获取更多系统信息
            if platform.system() == "Linux":
                # 获取Linux发行版信息
                try:
                    result = subprocess.run("cat /etc/os-release", shell=True, capture_output=True, text=True)
                    if result.returncode == 0:
                        for line in result.stdout.split('\n'):
                            if line.startswith('PRETTY_NAME='):
                                info["distribution"] = line.split('=')[1].strip('"')
                                break
                except:
                    pass
            
            return {
                "success": True,
                "output": "系统信息:",
                "data": info
            }
            
        except Exception as e:
            logger.error(f"获取系统信息时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """获取内存使用情况"""
        try:
            if platform.system() == "Linux":
                # Linux系统使用free命令
                result = subprocess.run("free -h", shell=True, capture_output=True, text=True)
                if result.returncode == 0:
                    return {
                        "success": True,
                        "output": "内存使用情况:",
                        "data": {
                            "raw_output": result.stdout,
                            "command": "free -h"
                        }
                    }
            elif platform.system() == "Windows":
                # Windows系统使用wmic命令
                result = subprocess.run("wmic OS get TotalVisibleMemorySize,FreePhysicalMemory /Value", 
                                     shell=True, capture_output=True, text=True)
                if result.returncode == 0:
                    return {
                        "success": True,
                        "output": "内存使用情况:",
                        "data": {
                            "raw_output": result.stdout,
                            "command": "wmic OS get TotalVisibleMemorySize,FreePhysicalMemory /Value"
                        }
                    }
            else:
                # 其他系统
                return {
                    "success": True,
                    "output": "内存使用情况:",
                    "data": {
                        "message": f"当前系统 {platform.system()} 暂不支持内存查询"
                    }
                }
            
            return {"success": False, "error": "无法获取内存信息"}
            
        except Exception as e:
            logger.error(f"获取内存使用情况时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _is_dangerous_command(self, command: str) -> bool:
        """检查是否为危险命令"""
        dangerous_patterns = [
            "rm -rf",
            "dd if=",
            "mkfs",
            "fdisk",
            "shutdown",
            "reboot",
            "kill -9",
            "pkill",
            "killall",
            ":(){ :|:& };:",
            "> /dev/sda"
        ]
        
        command_lower = command.lower()
        for pattern in dangerous_patterns:
            if pattern in command_lower:
                return True
        
        return False
