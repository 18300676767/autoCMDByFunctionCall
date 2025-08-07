#!/usr/bin/env python3
"""
会话管理器 - 管理上下文和历史记录
"""

import uuid
import json
import logging
from datetime import datetime
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class SessionManager:
    """会话管理器"""
    
    def __init__(self):
        """初始化会话管理器"""
        self.session_id = str(uuid.uuid4())
        self.start_time = datetime.now()
        self.history = []
        self.context = {
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat(),
            "function_calls_count": 0,
            "last_function": None,
            "last_result": None
        }
        
        logger.info(f"会话管理器初始化完成，会话ID: {self.session_id}")
    
    def add_function_call(self, function_name: str, arguments: Dict, result: Dict) -> None:
        """添加函数调用记录"""
        try:
            # 创建历史记录
            history_record = {
                "timestamp": datetime.now().isoformat(),
                "function": function_name,
                "arguments": arguments,
                "result": result,
                "success": result.get("success", False)
            }
            
            # 添加到历史记录
            self.history.append(history_record)
            
            # 更新上下文
            self.context["function_calls_count"] += 1
            self.context["last_function"] = function_name
            self.context["last_result"] = result
            
            # 保持历史记录在合理范围内（最多100条）
            if len(self.history) > 100:
                self.history = self.history[-100:]
            
            logger.info(f"添加函数调用记录: {function_name}")
            
        except Exception as e:
            logger.error(f"添加函数调用记录时出错: {str(e)}")
    
    def get_history(self) -> List[Dict]:
        """获取历史记录"""
        return self.history.copy()
    
    def get_context(self) -> Dict[str, Any]:
        """获取当前上下文"""
        return self.context.copy()
    
    def get_recent_context(self, limit: int = 5) -> List[Dict]:
        """获取最近的上下文信息"""
        recent = self.history[-limit:] if self.history else []
        return [
            {
                "function": record["function"],
                "arguments": record["arguments"],
                "success": record["success"],
                "timestamp": record["timestamp"]
            }
            for record in recent
        ]
    
    def clear_history(self) -> None:
        """清空历史记录"""
        self.history.clear()
        self.context["function_calls_count"] = 0
        self.context["last_function"] = None
        self.context["last_result"] = None
        logger.info("历史记录已清空")
    
    def export_session(self, file_path: str) -> bool:
        """导出会话数据"""
        try:
            session_data = {
                "session_id": self.session_id,
                "start_time": self.start_time.isoformat(),
                "context": self.context,
                "history": self.history
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"会话数据已导出到: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"导出会话数据时出错: {str(e)}")
            return False
    
    def import_session(self, file_path: str) -> bool:
        """导入会话数据"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            
            self.session_id = session_data.get("session_id", self.session_id)
            self.start_time = datetime.fromisoformat(session_data.get("start_time", self.start_time.isoformat()))
            self.context = session_data.get("context", self.context)
            self.history = session_data.get("history", self.history)
            
            logger.info(f"会话数据已从 {file_path} 导入")
            return True
            
        except Exception as e:
            logger.error(f"导入会话数据时出错: {str(e)}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取会话统计信息"""
        total_calls = len(self.history)
        successful_calls = sum(1 for record in self.history if record.get("success", False))
        failed_calls = total_calls - successful_calls
        
        # 统计函数调用频率
        function_counts = {}
        for record in self.history:
            func_name = record["function"]
            function_counts[func_name] = function_counts.get(func_name, 0) + 1
        
        # 获取最常用的函数
        most_used = sorted(function_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat(),
            "total_calls": total_calls,
            "successful_calls": successful_calls,
            "failed_calls": failed_calls,
            "success_rate": (successful_calls / total_calls * 100) if total_calls > 0 else 0,
            "most_used_functions": most_used,
            "session_duration": (datetime.now() - self.start_time).total_seconds()
        }
