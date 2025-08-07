#!/usr/bin/env python3
"""
AutoCMD By Function Call
基于真正Function Calling的智能命令执行系统
"""

import json
import sys
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

# 导入工具集
from tools.file_tools import FileTools
from tools.command_tools import CommandTools
from tools.ops_tools import OpsTools
from tools.network_tools import NetworkTools
from tools.browser_tools import BrowserTools
from core.llm_client import LLMClient
from core.session_manager import SessionManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AutoCMDFunctionCall:
    """基于真正Function Calling的AutoCMD系统"""
    
    def __init__(self):
        """初始化系统"""
        self.llm_client = LLMClient()
        self.session_manager = SessionManager()
        
        # 初始化工具集
        self.tools = {
            "file_tools": FileTools(),
            "command_tools": CommandTools(),
            "ops_tools": OpsTools(),
            "network_tools": NetworkTools(),
            "browser_tools": BrowserTools()
        }
        
        # 定义可用工具（真正的Function Calling格式）
        self.available_tools = self._define_tools()
        
        # 消息历史
        self.messages = []
        
        logger.info("AutoCMD Function Call 系统初始化完成")
    
    def _define_tools(self) -> List[Dict[str, Any]]:
        """定义可用的工具（Function Calling格式）"""
        return [
            # 文件操作
            {
                "type": "function",
                "function": {
                    "name": "list_files",
                    "description": "列出指定目录的文件和文件夹",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string",
                                "description": "目录路径，默认为当前目录"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "读取文件内容",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "文件路径"
                            }
                        },
                        "required": ["file_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "find_file",
                    "description": "使用系统find命令查找文件",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filename": {
                                "type": "string",
                                "description": "文件名或模式"
                            },
                            "search_path": {
                                "type": "string",
                                "description": "搜索路径，默认为/home"
                            }
                        },
                        "required": ["filename"]
                    }
                }
            },
            
            # 命令操作
            {
                "type": "function",
                "function": {
                    "name": "execute_command",
                    "description": "执行系统命令",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "要执行的命令"
                            }
                        },
                        "required": ["command"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_system_info",
                    "description": "获取系统信息",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_memory_usage",
                    "description": "获取内存使用情况",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "docker_images",
                    "description": "查看Docker镜像，包括镜像名称、标签、大小等信息。支持过滤特定镜像。当用户提到'镜像'、'docker镜像'、'镜像文件'等关键词时使用此工具。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filter": {
                                "type": "string",
                                "description": "可选的过滤关键词，用于筛选特定镜像（如'redis'、'mysql'等）"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "docker_ps",
                    "description": "查看所有Docker容器",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            },
            
            # 网络操作
            {
                "type": "function",
                "function": {
                    "name": "ping_host",
                    "description": "ping指定主机",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "host": {
                                "type": "string",
                                "description": "主机地址"
                            }
                        },
                        "required": ["host"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_public_ip",
                    "description": "获取公网IP地址",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            },
            
            # 浏览器操作
            {
                "type": "function",
                "function": {
                    "name": "open_url",
                    "description": "在浏览器中打开URL",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "要打开的URL"
                            }
                        },
                        "required": ["url"]
                    }
                }
            }
        ]
    
    def execute_function(self, function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """执行函数调用"""
        try:
            logger.info(f"执行函数: {function_name}")
            print(f"🔧 执行: {function_name}")
            
            # 根据函数名分发到对应的工具集
            if function_name in ["list_files", "read_file", "find_file"]:
                result = getattr(self.tools["file_tools"], function_name)(**arguments)
            elif function_name in ["execute_command", "get_system_info", "get_memory_usage"]:
                result = getattr(self.tools["command_tools"], function_name)(**arguments)
            elif function_name in ["docker_images", "docker_ps"]:
                result = getattr(self.tools["ops_tools"], function_name)(**arguments)
            elif function_name in ["ping_host", "get_public_ip"]:
                result = getattr(self.tools["network_tools"], function_name)(**arguments)
            elif function_name in ["open_url"]:
                result = getattr(self.tools["browser_tools"], function_name)(**arguments)
            else:
                result = {"success": False, "error": f"未知函数: {function_name}"}
            
            # 记录到会话历史
            self.session_manager.add_function_call(function_name, arguments, result)
            
            return result
            
        except Exception as e:
            error_msg = f"执行函数 {function_name} 时出错: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "error": error_msg}
    
    def process_user_input(self, user_input: str) -> None:
        """处理用户输入 - 使用真正的Function Calling，增强思维链展示"""
        print(f"\n🎯 用户输入: {user_input}")
        print("=" * 60)
        
        try:
            # 获取上下文信息
            context = self.session_manager.get_context()
            
            # 添加用户消息到历史
            self.messages.append({"role": "user", "content": user_input})
            
            # 调用LLM进行Function Calling
            response = self.llm_client.call_with_functions(
                self.messages, 
                self.available_tools,
                context
            )
            
            # 处理响应
            if response["type"] == "function_calls":
                # 处理工具调用
                tool_results = []
                
                for i, tool_call in enumerate(response["tool_calls"], 1):
                    print(f"\n🔧 执行工具: {tool_call['name']}")
                    print(f"📝 参数: {tool_call['arguments']}")
                    
                    # 执行工具调用
                    result = self.execute_function(tool_call["name"], tool_call["arguments"])
                    
                    # 显示执行结果
                    if result.get("success"):
                        print("✅ 执行成功")
                        self._display_result(result, tool_call['name'])
                    else:
                        print(f"❌ 执行失败: {result.get('error', '未知错误')}")
                    
                    # 记录工具结果
                    tool_results.append({
                        "tool_call_id": tool_call["id"],
                        "result": result
                    })
                
                # 继续对话，处理工具执行结果
                if tool_results:
                    print("\n🤖 分析执行结果...")
                    final_response = self.llm_client.continue_conversation(self.messages, tool_results)
                    
                    if final_response.get("success") and final_response["type"] == "message":
                        print(f"\n💬 {final_response['content']}")
                        self.messages.append({"role": "assistant", "content": final_response["content"]})
                    else:
                        print("❌ 处理工具执行结果时出错")
                
            else:
                # 普通消息回复
                print(f"\n💬 {response['content']}")
                self.messages.append({"role": "assistant", "content": response["content"]})
            
            print("\n" + "─" * 50)
            
        except Exception as e:
            logger.error(f"处理用户输入时出错: {str(e)}")
            print(f"❌ 系统错误: {str(e)}")
    
    def _display_result(self, result: Dict[str, Any], tool_name: str) -> None:
        """增强的结果展示方法"""
        print("📊 执行结果:")
        
        # 根据工具类型选择不同的展示方式
        if tool_name == "list_files":
            self._display_file_list(result)
        elif tool_name == "read_file":
            self._display_file_content(result)
        elif tool_name == "docker_images":
            self._display_docker_images(result)
        elif tool_name == "docker_ps":
            self._display_docker_containers(result)
        elif tool_name == "get_system_info":
            self._display_system_info(result)
        elif tool_name == "get_memory_usage":
            self._display_memory_usage(result)
        elif tool_name == "ping_host":
            self._display_ping_result(result)
        elif tool_name == "open_url":
            self._display_url_opened(result)
        else:
            # 默认展示方式
            if "output" in result:
                print(f"📄 输出内容:\n{result['output']}")
            if "data" in result:
                print(f"📊 数据内容:\n{result['data']}")
    
    def _display_file_list(self, result: Dict[str, Any]) -> None:
        """展示文件列表结果"""
        if "data" in result and "items" in result["data"]:
            items = result["data"]["items"]
            files = [item for item in items if item.get("type") == "文件"]
            dirs = [item for item in items if item.get("type") == "目录"]
            
            print(f"📁 找到 {len(items)} 个项目:")
            print(f"  📂 {len(dirs)} 个文件夹")
            print(f"  📄 {len(files)} 个文件")
            
            if files:
                print("\n📄 文件列表:")
                for item in files:
                    size = item.get('size', 0)
                    if size > 1024*1024:
                        size_str = f"{size/1024/1024:.1f}MB"
                    elif size > 1024:
                        size_str = f"{size/1024:.1f}KB"
                    else:
                        size_str = f"{size}字节"
                    print(f"  - {item['name']} ({size_str})")
        else:
            print("❌ 无法获取文件列表")
    
    def _display_file_content(self, result: Dict[str, Any]) -> None:
        """展示文件内容结果"""
        if "data" in result and "content" in result["data"]:
            content = result["data"]["content"]
            file_path = result["data"].get("file_path", "未知文件")
            
            print(f"📄 文件内容分析:")
            print(f"   📁 文件路径: {file_path}")
            print(f"   📊 内容长度: {len(content)} 字符")
            print(f"   📊 行数估算: {content.count(chr(10)) + 1} 行")
            
            # 分析内容类型
            if content.strip().startswith('{') or content.strip().startswith('['):
                print(f"   📋 内容类型: JSON数据")
            elif content.strip().startswith('#'):
                print(f"   📋 内容类型: 配置文件")
            elif '.py' in file_path:
                print(f"   📋 内容类型: Python代码")
            elif '.md' in file_path:
                print(f"   📋 内容类型: Markdown文档")
            else:
                print(f"   📋 内容类型: 文本文件")
            
            print("\n📄 文件内容预览:")
            print("─" * 50)
            # 只显示前500字符，避免过长
            preview = content[:500] + "..." if len(content) > 500 else content
            print(preview)
            print("─" * 50)
            
            if len(content) > 500:
                print(f"💡 提示: 文件内容较长，仅显示前500字符")
        else:
            print("❌ 无法读取文件内容")
            print("🔍 可能原因: 文件不存在、权限不足或文件损坏")
    
    def _display_docker_images(self, result: Dict[str, Any]) -> None:
        """展示Docker镜像结果"""
        if "data" in result and "images" in result["data"]:
            images = result["data"]["images"]
            print(f"🐳 找到 {len(images)} 个Docker镜像:")
            
            for img in images:
                repo = img.get('repository', 'N/A')
                tag = img.get('tag', 'N/A')
                size = img.get('size', 'N/A')
                print(f"  - {repo}:{tag} ({size})")
        else:
            print("❌ 无法获取Docker镜像信息")
    
    def _display_docker_containers(self, result: Dict[str, Any]) -> None:
        """展示Docker容器结果"""
        if "data" in result and "containers" in result["data"]:
            containers = result["data"]["containers"]
            print(f"🐳 Docker容器 (共 {len(containers)} 个):")
            for container in containers:
                status = container.get('status', 'N/A')
                status_icon = "🟢" if "Up" in status else "🔴"
                print(f"  {status_icon} {container.get('names', 'N/A')}")
                print(f"     容器ID: {container.get('id', 'N/A')}")
                print(f"     镜像: {container.get('image', 'N/A')}")
                print(f"     状态: {status}")
                print()
        else:
            print("❌ 无法获取Docker容器信息")
    
    def _display_system_info(self, result: Dict[str, Any]) -> None:
        """展示系统信息结果"""
        if "data" in result:
            data = result["data"]
            print("💻 系统信息分析:")
            print(f"   🖥️ 操作系统: {data.get('os', 'N/A')}")
            print(f"   🖥️ 主机名: {data.get('hostname', 'N/A')}")
            print(f"   🖥️ 内核版本: {data.get('kernel', 'N/A')}")
            print(f"   🖥️ 架构: {data.get('architecture', 'N/A')}")
            print(f"   🖥️ 处理器: {data.get('processor', 'N/A')}")
            
            # 系统健康度分析
            os_type = data.get('os', '').lower()
            if 'linux' in os_type:
                print(f"   ✅ 系统类型: Linux (稳定可靠)")
            elif 'windows' in os_type:
                print(f"   ⚠️ 系统类型: Windows (注意兼容性)")
            else:
                print(f"   ℹ️ 系统类型: {data.get('os', '未知')}")
            
            # 架构分析
            arch = data.get('architecture', '').lower()
            if 'x86_64' in arch or 'amd64' in arch:
                print(f"   💪 架构: 64位 (高性能)")
            elif 'x86' in arch:
                print(f"   ⚠️ 架构: 32位 (性能受限)")
            else:
                print(f"   ℹ️ 架构: {data.get('architecture', '未知')}")
            
            print(f"\n💡 总结: 当前运行在 {data.get('os', '未知')} 系统上")
        else:
            print("❌ 无法获取系统信息")
            print("🔍 可能原因: 权限不足或系统命令不可用")
    
    def _display_memory_usage(self, result: Dict[str, Any]) -> None:
        """展示内存使用结果"""
        if "data" in result:
            data = result["data"]
            print("💾 内存使用情况分析:")
            print(f"   📊 总内存: {data.get('total', 'N/A')}")
            print(f"   📊 已使用: {data.get('used', 'N/A')}")
            print(f"   📊 可用内存: {data.get('available', 'N/A')}")
            print(f"   📊 使用率: {data.get('usage_percent', 'N/A')}%")
            
            # 内存健康度分析
            usage_percent = data.get('usage_percent', 0)
            if isinstance(usage_percent, str):
                try:
                    usage_percent = float(usage_percent.replace('%', ''))
                except:
                    usage_percent = 0
            
            if usage_percent < 50:
                print(f"   ✅ 内存状态: 健康 (使用率 {usage_percent:.1f}%)")
                print(f"   💡 建议: 内存使用正常，系统运行良好")
            elif usage_percent < 80:
                print(f"   ⚠️ 内存状态: 中等 (使用率 {usage_percent:.1f}%)")
                print(f"   💡 建议: 内存使用较高，建议监控")
            else:
                print(f"   🔴 内存状态: 紧张 (使用率 {usage_percent:.1f}%)")
                print(f"   💡 建议: 内存使用过高，建议释放内存或增加内存")
            
            # 可用内存分析
            available = data.get('available', 'N/A')
            if isinstance(available, str) and 'GB' in available:
                try:
                    available_gb = float(available.replace('GB', ''))
                    if available_gb > 4:
                        print(f"   ✅ 可用内存充足: {available}")
                    elif available_gb > 1:
                        print(f"   ⚠️ 可用内存中等: {available}")
                    else:
                        print(f"   🔴 可用内存不足: {available}")
                except:
                    pass
            
            print(f"\n💡 总结: 当前内存使用率为 {usage_percent:.1f}%")
        else:
            print("❌ 无法获取内存使用信息")
            print("🔍 可能原因: 权限不足或系统命令不可用")
    
    def _display_ping_result(self, result: Dict[str, Any]) -> None:
        """展示ping结果"""
        if "data" in result and "raw_output" in result["data"]:
            raw_output = result["data"]["raw_output"]
            print("🌐 Ping测试结果:")
            print("─" * 50)
            print(raw_output)
            print("─" * 50)
        else:
            print("❌ 无法获取ping结果")
    
    def _display_url_opened(self, result: Dict[str, Any]) -> None:
        """展示URL打开结果"""
        if "data" in result and "url" in result["data"]:
            url = result["data"]["url"]
            print(f"🌐 已在浏览器中打开: {url}")
        else:
            print("❌ 无法打开URL")
    
    def run_interactive(self):
        """运行交互式界面"""
        print("🚀 AutoCMD Function Call 系统启动")
        print("💡 使用真正的Function Calling架构")
        print("💡 输入 'quit' 或 'exit' 退出系统")
        print("💡 输入 'help' 查看帮助")
        print("=" * 60)
        
        while True:
            try:
                user_input = input("\n🤖 请输入您的命令: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 再见!")
                    break
                elif user_input.lower() == 'help':
                    self.show_help()
                elif user_input.lower() == 'history':
                    self.show_history()
                elif user_input.lower() == 'context':
                    self.show_context()
                elif user_input.lower() == 'clear':
                    self.clear_conversation()
                elif user_input:
                    self.process_user_input(user_input)
                else:
                    print("⚠️ 请输入有效的命令")
                    
            except KeyboardInterrupt:
                print("\n👋 再见!")
                break
            except Exception as e:
                logger.error(f"交互式界面错误: {str(e)}")
                print(f"❌ 系统错误: {str(e)}")
    
    def show_help(self):
        """显示帮助信息"""
        print("\n📚 帮助信息")
        print("=" * 40)
        print("💡 支持的命令类型:")
        print("  📁 文件操作: 列出、读取、查找文件")
        print("  💻 系统命令: 执行命令、获取系统信息")
        print("  🐳 Docker: 镜像、容器管理")
        print("  🌐 网络: ping、IP查询")
        print("  🌍 浏览器: 打开URL")
        print("\n💡 特殊命令:")
        print("  help - 显示此帮助")
        print("  history - 显示历史记录")
        print("  context - 显示上下文信息")
        print("  clear - 清空对话历史")
        print("  quit/exit - 退出系统")
    
    def show_history(self):
        """显示历史记录"""
        history = self.session_manager.get_history()
        if not history:
            print("📝 暂无历史记录")
            return
        
        print("\n📝 历史记录")
        print("=" * 40)
        for i, record in enumerate(history[-10:], 1):  # 显示最近10条
            print(f"{i}. {record['timestamp']} - {record['function']}")
    
    def show_context(self):
        """显示上下文信息"""
        context = self.session_manager.get_context()
        print("\n📋 上下文信息")
        print("=" * 40)
        print(f"会话ID: {context.get('session_id', 'N/A')}")
        print(f"开始时间: {context.get('start_time', 'N/A')}")
        print(f"函数调用次数: {context.get('function_calls_count', 0)}")
        print(f"最后操作: {context.get('last_function', 'N/A')}")
        print(f"对话消息数: {len(self.messages)}")
    
    def clear_conversation(self):
        """清空对话历史"""
        self.messages = []
        print("🗑️ 对话历史已清空")

def main():
    """主函数"""
    try:
        auto_cmd = AutoCMDFunctionCall()
        auto_cmd.run_interactive()
    except Exception as e:
        logger.error(f"程序启动失败: {str(e)}")
        print(f"❌ 程序启动失败: {str(e)}")

if __name__ == "__main__":
    main()
