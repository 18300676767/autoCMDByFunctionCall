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
            import platform
            import socket
            
            info = {
                "os": platform.system(),
                "hostname": socket.gethostname(),
                "kernel": platform.release(),
                "architecture": platform.machine(),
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
                
                # 获取内核版本
                try:
                    result = subprocess.run("uname -r", shell=True, capture_output=True, text=True)
                    if result.returncode == 0:
                        info["kernel"] = result.stdout.strip()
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
            import psutil
            
            # 使用psutil获取内存信息
            memory = psutil.virtual_memory()
            
            # 转换为GB
            total_gb = memory.total / (1024**3)
            available_gb = memory.available / (1024**3)
            used_gb = memory.used / (1024**3)
            
            # 格式化显示
            total_str = f"{total_gb:.1f}GB"
            available_str = f"{available_gb:.1f}GB"
            used_str = f"{used_gb:.1f}GB"
            usage_percent = memory.percent
            
            data = {
                "total": total_str,
                "available": available_str,
                "used": used_str,
                "usage_percent": usage_percent,
                "raw_output": f"总内存: {total_str}, 已使用: {used_str}, 可用: {available_str}, 使用率: {usage_percent:.1f}%"
            }
            
            return {
                "success": True,
                "output": "内存使用情况:",
                "data": data
            }
            
        except ImportError:
            # 如果psutil不可用，使用系统命令
            try:
                if platform.system() == "Linux":
                    # Linux系统使用free命令
                    result = subprocess.run("free -h", shell=True, capture_output=True, text=True)
                    if result.returncode == 0:
                        # 解析free命令输出
                        lines = result.stdout.strip().split('\n')
                        if len(lines) >= 2:
                            mem_line = lines[1].split()
                            if len(mem_line) >= 7:
                                total = mem_line[1]
                                used = mem_line[2]
                                available = mem_line[6]
                                
                                # 计算使用率
                                try:
                                    total_kb = int(mem_line[1].replace('Gi', '').replace('Mi', '').replace('Ki', ''))
                                    used_kb = int(mem_line[2].replace('Gi', '').replace('Mi', '').replace('Ki', ''))
                                    usage_percent = (used_kb / total_kb) * 100
                                except:
                                    usage_percent = 0
                                
                                data = {
                                    "total": total,
                                    "used": used,
                                    "available": available,
                                    "usage_percent": usage_percent,
                                    "raw_output": result.stdout
                                }
                                
                                return {
                                    "success": True,
                                    "output": "内存使用情况:",
                                    "data": data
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
                                "message": "Windows系统内存信息"
                            }
                        }
            except Exception as e:
                logger.error(f"使用系统命令获取内存信息失败: {str(e)}")
            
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
