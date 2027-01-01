# UAV-Agent-Lab 学习与部署指南

## 一、项目定位

本项目为轻量级本地无人机智能体教学实验平台，
参考 AerialClaw 的架构思想独立实现。

主要验证大语言模型工具调用、任务分析、
多机型任务匹配及安全规则等基础机制。

目前使用 Mock 模拟数据，不连接真实无人机，
不包含真实飞行控制功能。

## 二、通过本项目能够学习什么？

1. 本地大语言模型的安装与部署。
2. Python 调用 Ollama REST API。
3. JSON 数据格式及结构化输出。
4. Function Calling（工具调用）。
5. AgentLoop（智能体决策循环）。
6. 无人机设备状态查询及数据管理。
7. 多机型任务匹配与任务单生成。
8. 独立安全规则及人工审批机制。
9. 程序测试及实验结果记录。

本项目暂不涉及 ROS2、SLAM、真实飞控、
YOLO 模型训练和真实无人机自主导航。

## 三、开发环境准备

建议配置：

- Windows 10/11
- Python 3.13（已在 3.13.9 验证）
- Ollama
- 16GB 系统内存
- NVIDIA 显卡，建议 8GB 显存或以上
- 至少预留 15GB 磁盘空间

没有独立显卡也可以尝试 CPU 推理，
但运行速度可能明显降低。

本项目不要求 Docker、Conda 或第三方 Python 库。

### 3.1 安装 Python

官网下载：

https://www.python.org/downloads/windows/

建议选择 Python 3.13 系列的 Windows 安装版本。

安装后打开 PowerShell，执行：

    python --version

能够正常显示 Python 版本即可。

### 3.2 安装 Ollama

官网下载：

https://ollama.com/download/windows

安装完成后，重新打开 PowerShell，执行：

    ollama --version

检查本地服务：

    Invoke-RestMethod http://localhost:11434/api/tags

能够返回模型列表，说明本地服务正常。

### 3.3 下载模型

在 PowerShell 中执行：

    ollama pull qwen3:8b

模型默认量化版本约为 5.2GB，
下载时间由网络条件决定。

首次学习只需要下载 8B 模型，
暂时不需要下载 14B 或更大的模型。

查看已经安装的模型：

    ollama list

测试模型：

    ollama run qwen3:8b

输入一个简单的问题，确认能够正常回答。
完成后输入 /bye 退出对话。

另开 PowerShell，可以使用以下命令查看
正在加载的模型及 CPU/GPU 分配情况：

    ollama ps

## 四、获取项目代码

访问：

https://github.com/sbwrice0822/UAV-Agent-Lab

方法一：直接下载

点击 Code，然后点击 Download ZIP。
下载后解压到本地文件夹。

方法二：使用 Git

如果电脑已经安装 Git，可以执行：

    git clone https://github.com/sbwrice0822/UAV-Agent-Lab.git
    cd UAV-Agent-Lab

如果采用 ZIP 下载方式，需要在 PowerShell 中
进入解压后的项目目录。

使用 dir 命令检查当前目录，
确认能够看到以下四个 Python 文件：

    agent_smoke.py
    safety_rules.py
    agent_guarded.py
    fleet_proposal.py

## 五、实验一：基础智能体

运行：

    python agent_smoke.py

观察：

- 模型如何选择工具。
- 工具调用名称及参数。
- 无人机状态如何返回。
- 气象数据如何返回。
- 模型如何根据工具结果生成分析。

本实验主要学习 Function Calling 和 AgentLoop。

正常情况下，程序会生成最终回答，并保存实验记录。

## 六、实验二：安全规则

运行：

    python safety_rules.py

预期看到：

    Tests passed: 6/6

阅读代码中的 assess_mock_risk 函数。

理解为什么飞行安全不能完全由大模型判断，
以及为什么必须采用独立的确定性规则。

注意：程序中的风险阈值仅为模拟测试值，
不代表任何真实无人机的运行限制。

## 七、实验三：智能体与安全规则集成

运行：

    python agent_guarded.py

观察智能体调用无人机和气象查询工具，
并将数据交给 Python 安全规则引擎处理。

学习以下状态的含义：

- review_required
- approval_granted
- flight_command_allowed

在预设异常场景下，程序应提示人工复核，
并禁止自动下发飞行指令。

## 八、实验四：多机型任务匹配

运行：

    python fleet_proposal.py

观察推荐设备、任务类型、异常来源、
任务区域和审批状态等结构化信息。

理解为什么电量最高的无人机，
不一定是最合适的任务设备。

本实验主要学习设备能力匹配、JSON 结构化
输出和任务审批记录生成。

## 九、拓展练习

练习一：修改模拟设备数据。

在 agent_smoke.py 中修改无人机状态数据，
观察智能体的查询结果是否同步变化。

练习二：修改模拟风险参数。

分别测试正常数据、异常数据及缺失数据，
观察安全规则输出变化。

练习三：增加模拟设备。

尝试增加一架 F550 模拟无人机，并配置
设备编号、状态、功能和允许的工具参数。

练习四：修改任务类型。

配置不同设备的任务能力，观察智能体
能否根据任务要求选择合适的候选设备。

修改成功后，应能够说明修改了哪些代码、
解决了什么问题，以及实际测试结果。

## 十、常见问题

### Python 无法识别

确认 Python 已安装，并重新打开 PowerShell。

### Ollama 无法连接

确认 Ollama 已经在后台运行。

执行：

    ollama list

或者：

    Invoke-RestMethod http://localhost:11434/api/tags

### 模型不存在

执行：

    ollama pull qwen3:8b

### 找不到 Python 文件

检查当前 PowerShell 的工作目录。

执行：

    dir

确认当前目录包含需要执行的 Python 文件。

### 模型运行缓慢

执行：

    ollama ps

检查模型是否由 GPU 完整加载。

可以关闭暂时不使用的高占用软件，
降低 GPU 和系统内存的竞争。

## 十一、实验成果记录

建议每位学习者记录：

- Python 和 Ollama 版本
- CPU、显卡、系统内存
- 模型名称与实际加载情况
- 工具调用是否正确
- 程序运行耗时
- 修改内容及测试结果
- 遇到的问题及解决方法

部分程序会在 results 文件夹中自动生成 JSON
原始运行记录，可以作为实验过程的依据。

本项目的目标是理解基本智能体机制，
而不是仅仅运行程序、复制代码或获得输出。
