# AutoCMD By Function Call

基于Function Calling的本地智能命令执行系统

## 项目简介

AutoCMD By Function Call 利用本地Ollama大模型（默认qwen2.5:7b/llama3.1:8b），通过Function Calling机制，自动理解自然语言命令并直接调用对应的系统工具函数，支持文件、命令、运维、网络、浏览器等多种操作。

##  主要特性

-  **Function Calling**：LLM直接生成函数调用，无需硬编码规则
-  **本地LLM**：支持Ollama本地部署，默认qwen2.5:7b/llama3.1:8b
-  **多工具集成**：文件、命令、运维、网络、浏览器等一站式支持
-  **上下文记忆**：自动维护会话历史与上下文
-  **安全防护**：危险命令检测、权限与超时控制
-  **交互友好**：过程与结果实时输出，便于追踪
-  **智能过滤**：支持Docker镜像过滤、文件搜索等高级功能
-  **错误处理**：完善的异常处理和错误恢复机制

##  工具集合

### 文件操作工具
- **`list_files`** - 列出指定目录的文件和文件夹
- **`read_file`** - 读取文件内容
- **`find_file`** - 使用系统find命令查找文件

### 命令操作工具
- **`execute_command`** - 执行系统命令
- **`get_system_info`** - 获取系统信息
- **`get_memory_usage`** - 查看内存使用情况

### 运维操作工具
- **`docker_images`** - 查看Docker镜像（支持过滤）
- **`docker_ps`** - 查看Docker容器

### 网络操作工具
- **`ping_host`** - ping指定主机
- **`get_public_ip`** - 获取公网IP地址

### 浏览器操作工具
- **`open_url`** - 在浏览器中打开URL

##  目录结构

```
autoCMDByFunctionCall/
├── core/
│   ├── llm_client.py      # LLM客户端，支持Function Calling
│   └── session_manager.py # 会话管理，维护上下文历史
├── tools/
│   ├── browser_tools.py   # 浏览器操作工具
│   ├── command_tools.py   # 命令执行工具
│   ├── file_tools.py      # 文件操作工具
│   ├── network_tools.py   # 网络操作工具
│   └── ops_tools.py       # 运维操作工具
├── main.py                # 主程序入口
├── README.md              # 项目说明文档
└── requirements.txt       # Python依赖包
```

##  快速开始

### 环境要求

- Python 3.8+
- Ollama (本地部署)
- 支持Function Calling的模型 (qwen2.5:7b/llama3.1:8b)

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd autoCMDByFunctionCall
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **启动Ollama服务**
```bash
# 安装Ollama (如果未安装)
curl -fsSL https://ollama.ai/install.sh | sh

# 启动Ollama服务
ollama serve

# 下载模型 (新终端)
ollama pull qwen2.5:7b
# 或
ollama pull llama3.1:8b
```

4. **运行系统**
```bash
python main.py
```

##  使用示例

### 文件操作
```
 请输入您的命令: 查看当前目录的文件
 请输入您的命令: 读取README.md文件内容
 请输入您的命令: 查找所有.py文件
```

### 系统监控
```
 请输入您的命令: 查看系统信息
 请输入您的命令: 检查内存使用情况
 请输入您的命令: 执行ls -la命令
```

### Docker管理
```
 请输入您的命令: 查看所有Docker镜像
 请输入您的命令: 查看关于redis的镜像有哪些
 请输入您的命令: 查看Docker容器状态
```

### 网络诊断
```
 请输入您的命令: ping百度网站
 请输入您的命令: 获取公网IP地址
```

### 浏览器操作
```
 请输入您的命令: 打开百度网站
 请输入您的命令: 在浏览器中访问GitHub
```

## 🔧 配置说明

### 模型配置
在 `core/llm_client.py` 中修改模型设置：
```python
self.model = "qwen2.5:7b"  # 默认模型
# 或
self.model = "llama3.1:8b"  # 备选模型
```

### Ollama服务地址
默认使用本地服务：`http://localhost:11434`

##  安全特性

- **危险命令检测**：自动识别并阻止危险系统命令
- **权限控制**：限制文件访问和系统操作范围
- **超时保护**：防止长时间运行的命令阻塞系统
- **错误恢复**：完善的异常处理和错误提示

##  高级功能

### Docker镜像过滤
支持按关键词过滤Docker镜像：
```python
# 查看所有Redis相关镜像
docker_images(filter="redis")

# 查看所有MySQL相关镜像  
docker_images(filter="mysql")
```

### 智能文件搜索
支持多种文件搜索模式：
```python
# 按文件名搜索
find_file(filename="*.py")

# 按路径搜索
find_file(filename="config", search_path="/etc")
```

### 上下文记忆
系统自动维护会话历史，支持连续对话：
- 记住之前的操作结果
- 支持引用之前的文件路径
- 智能理解上下文关系

##  故障排除

### 常见问题

1. **Ollama连接失败**
   - 检查Ollama服务是否启动：`ollama serve`
   - 确认服务地址：`http://localhost:11434`

2. **模型下载失败**
   - 使用国内镜像源
   - 检查网络连接
   - 尝试其他模型

3. **权限错误**
   - 检查文件访问权限
   - 确认Docker服务状态
   - 验证网络连接

### 日志查看
系统运行时会输出详细日志，包括：
- 函数调用过程
- 执行结果状态
- 错误信息详情

##  贡献指南

欢迎提交Issue和Pull Request！

### 开发环境
1. Fork项目
2. 创建功能分支
3. 提交代码
4. 创建Pull Request

### 代码规范
- 遵循PEP 8编码规范
- 添加适当的注释和文档
- 确保测试通过

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 致谢

- Ollama团队提供的本地LLM服务
- 开源社区的支持和贡献

---

** 享受智能命令执行的乐趣！**
