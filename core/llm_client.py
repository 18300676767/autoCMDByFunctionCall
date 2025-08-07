#!/usr/bin/env python3
"""
LLM客户端 - 实现真正的Function Calling
"""

import requests
import json
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class LLMClient:
    """LLM客户端 - 支持真正的Function Calling"""
    
    def __init__(self):
        """初始化LLM客户端"""
        self.endpoint = "http://localhost:11434"
        self.model = "llama3.1:8b"  # 使用支持Function Calling的模型
        # self.model = "qwen2.5:7b"  # 使用支持Function Calling的模型
        self.timeout = 30
        
        logger.info(f"LLM客户端初始化完成，模型: {self.model}")
    
    def call_with_functions(self, messages: List[Dict], tools: List[Dict], context: Dict = None) -> Dict[str, Any]:
        """真正的Function Calling调用"""
        try:
            # 构建请求payload
            payload = {
                "model": self.model,
                "messages": messages,
                "tools": tools,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 2000
                }
            }
            
            # 添加上下文信息到系统消息
            if context:
                system_message = self._build_system_message(context)
                if messages and messages[0]["role"] == "system":
                    messages[0]["content"] = system_message
                else:
                    messages.insert(0, {"role": "system", "content": system_message})
            
            logger.info(f"发送Function Calling请求到Ollama: {self.model}")
            response = requests.post(f"{self.endpoint}/api/chat", json=payload, timeout=self.timeout)
            
            if response.status_code == 200:
                result = response.json()
                return self._process_response(result)
            else:
                logger.error(f"Ollama请求失败: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text}"
                }
                
        except requests.exceptions.Timeout:
            logger.error("Ollama请求超时")
            return {"success": False, "error": "请求超时"}
        except requests.exceptions.ConnectionError:
            logger.error("无法连接到Ollama服务")
            return {"success": False, "error": "无法连接到Ollama服务"}
        except Exception as e:
            logger.error(f"Ollama请求异常: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _build_system_message(self, context: Dict) -> str:
        """构建系统消息"""
        system_prompt = """你是一个智能命令执行助手。当用户提到"镜像"、"docker镜像"、"镜像文件"等关键词时，你必须调用docker_images工具。

可用的工具函数：
- list_files: 列出文件和目录
- read_file: 读取文件内容
- find_file: 使用系统find命令查找文件
- execute_command: 执行系统命令
- get_system_info: 获取系统信息
- get_memory_usage: 查看内存使用情况
- docker_images: 查看Docker镜像
- docker_ps: 查看Docker容器
- ping_host: ping指定主机
- get_public_ip: 获取公网IP地址
- open_url: 在浏览器中打开URL

请使用工具函数来完成任务。"""
        
        # 添加上下文信息
        if context:
            system_prompt += f"\n\n上下文信息:"
            system_prompt += f"\n- 会话ID: {context.get('session_id', 'N/A')}"
            system_prompt += f"\n- 函数调用次数: {context.get('function_calls_count', 0)}"
            system_prompt += f"\n- 最后操作: {context.get('last_function', 'N/A')}"
        
        return system_prompt
    
    def _process_response(self, response: Dict) -> Dict[str, Any]:
        """处理Ollama响应"""
        try:
            # 检查是否有工具调用
            if "message" in response and "tool_calls" in response["message"] and response["message"]["tool_calls"]:
                tool_calls = []
                for tool_call in response["message"]["tool_calls"]:
                    # 处理参数，可能是字符串或字典
                    arguments = tool_call["function"]["arguments"]
                    if isinstance(arguments, str):
                        try:
                            arguments = json.loads(arguments)
                        except:
                            arguments = {"raw": arguments}
                    
                    tool_calls.append({
                        "id": tool_call.get("id"),
                        "name": tool_call["function"]["name"],
                        "arguments": arguments,
                        "description": tool_call.get("description", "")
                    })
                
                return {
                    "success": True,
                    "type": "function_calls",
                    "tool_calls": tool_calls,
                    "message": response.get("message", {})
                }
            else:
                # 普通消息回复
                content = ""
                if "message" in response and "content" in response["message"]:
                    content = response["message"]["content"]
                
                # 尝试解析LLM返回的各种格式的工具调用
                if content:
                    # 方法1: 尝试解析JSON字符串格式
                    if content.strip().startswith('{') and content.strip().endswith('}'):
                        try:
                            parsed_content = json.loads(content)
                            if "name" in parsed_content and "parameters" in parsed_content:
                                # 这是一个工具调用
                                return {
                                    "success": True,
                                    "type": "function_calls",
                                    "tool_calls": [{
                                        "id": f"call_{hash(content)}",
                                        "name": parsed_content["name"],
                                        "arguments": parsed_content.get("parameters", {}),
                                        "description": ""
                                    }],
                                    "message": response.get("message", {})
                                }
                        except json.JSONDecodeError:
                            pass
                    
                    # 方法2: 尝试解析包含JSON的文本格式
                    import re
                    json_pattern = r'\{[^}]*"name"[^}]*"arguments"[^}]*\}'
                    matches = re.findall(json_pattern, content)
                    if matches:
                        try:
                            parsed_content = json.loads(matches[0])
                            if "name" in parsed_content:
                                return {
                                    "success": True,
                                    "type": "function_calls",
                                    "tool_calls": [{
                                        "id": f"call_{hash(content)}",
                                        "name": parsed_content["name"],
                                        "arguments": parsed_content.get("arguments", {}),
                                        "description": ""
                                    }],
                                    "message": response.get("message", {})
                                }
                        except json.JSONDecodeError:
                            pass
                
                return {
                    "success": True,
                    "type": "message",
                    "content": content,
                    "message": response.get("message", {})
                }
                
        except Exception as e:
            logger.error(f"处理响应时出错: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def continue_conversation(self, messages: List[Dict], tool_results: List[Dict]) -> Dict[str, Any]:
        """继续对话，处理工具执行结果"""
        try:
            # 添加工具执行结果到消息历史
            for tool_result in tool_results:
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_result["tool_call_id"],
                    "content": json.dumps(tool_result["result"])
                })
            
            # 构建增强的系统消息，要求LLM分析结果
            analysis_prompt = """请分析刚才执行的结果，并用自然语言回复用户。

请：
1. 理解执行结果的含义
2. 提取关键信息
3. 用通俗易懂的语言解释结果
4. 如果有错误，分析原因并给出建议
5. 如果成功，总结完成了什么任务

请用自然的语言表达，就像在和朋友聊天一样。不要过于正式，要亲切友好。"""
            
            # 添加分析提示到消息历史
            messages.append({"role": "system", "content": analysis_prompt})
            
            # 继续对话
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 1000
                }
            }
            
            logger.info("继续对话，处理工具执行结果")
            response = requests.post(f"{self.endpoint}/api/chat", json=payload, timeout=self.timeout)
            
            if response.status_code == 200:
                result = response.json()
                return self._process_response(result)
            else:
                return {"success": False, "error": f"继续对话失败: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"继续对话时出错: {str(e)}")
            return {"success": False, "error": str(e)}
