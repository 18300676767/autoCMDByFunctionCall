#!/usr/bin/env python3
"""
浏览器操作工具集
"""

import subprocess
import webbrowser
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class BrowserTools:
    """浏览器操作工具类"""
    
    def __init__(self):
        """初始化浏览器工具"""
        logger.info("浏览器操作工具初始化完成")
    
    def open_url(self, url: str) -> Dict[str, Any]:
        """在浏览器中打开URL"""
        try:
            # 确保URL格式正确
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # 使用系统默认浏览器打开
            webbrowser.open(url)
            
            return {
                "success": True,
                "output": f"已在浏览器中打开: {url}",
                "data": {
                    "url": url,
                    "method": "system_default_browser"
                }
            }
            
        except Exception as e:
            logger.error(f"打开URL时出错: {str(e)}")
            return {"success": False, "error": str(e)}
