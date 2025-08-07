#!/usr/bin/env python3
"""
网络操作工具集
"""

import subprocess
import requests
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class NetworkTools:
    """网络操作工具类"""
    
    def __init__(self):
        """初始化网络工具"""
        logger.info("网络操作工具初始化完成")
    
    def ping_host(self, host: str) -> Dict[str, Any]:
        """ping指定主机"""
        try:
            # 根据操作系统选择ping命令
            if subprocess.run("which ping", shell=True, capture_output=True).returncode == 0:
                command = f"ping -c 4 {host}"
            else:
                command = f"ping -n 4 {host}"
            
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return {
                    "success": True,
                    "output": f"Ping {host} 结果:",
                    "data": {
                        "host": host,
                        "raw_output": result.stdout,
                        "command": command
                    }
                }
            else:
                return {"success": False, "error": f"Ping失败: {result.stderr}"}
                
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Ping超时"}
        except Exception as e:
            logger.error(f"Ping主机时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_public_ip(self) -> Dict[str, Any]:
        """获取公网IP地址"""
        try:
            # 使用多个服务获取公网IP
            services = [
                "https://api.ipify.org",
                "https://httpbin.org/ip",
                "https://icanhazip.com"
            ]
            
            for service in services:
                try:
                    response = requests.get(service, timeout=10)
                    if response.status_code == 200:
                        ip = response.text.strip()
                        return {
                            "success": True,
                            "output": "公网IP地址:",
                            "data": {
                                "ip": ip,
                                "service": service
                            }
                        }
                except:
                    continue
            
            return {"success": False, "error": "无法获取公网IP地址"}
            
        except Exception as e:
            logger.error(f"获取公网IP时出错: {str(e)}")
            return {"success": False, "error": str(e)}
