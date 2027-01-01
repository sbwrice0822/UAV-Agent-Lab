# UAV-Agent-Lab

Lightweight Local UAV Agent Prototype

## 项目简介

基于 Python 和 Ollama 的轻量级无人机智能体
概念验证项目，参考 AerialClaw 的架构思想独立实现。

主要功能：

- 本地大语言模型调用
- AgentLoop 工具调用循环
- 无人机模拟状态查询
- 气象模拟数据查询
- 确定性安全规则
- 多机型任务匹配
- 待人工审批任务单生成

本项目仅用于模拟实验及教学学习，
不包含真实无人机控制功能。

## 测试环境

- Windows
- Python 3.13.9
- Ollama
- Qwen3-8B / Qwen3-14B

## 模型准备

    ollama pull qwen3:8b

## 运行方式

基础智能体：

    python agent_smoke.py

安全规则测试：

    python safety_rules.py

带安全约束的智能体：

    python agent_guarded.py

多机任务方案生成：

    python fleet_proposal.py

## 说明

所有设备和气象数据均为 Mock 模拟数据。
安全规则中的阈值仅供程序测试，
不得作为实际无人机飞行安全标准。

本项目不是 AerialClaw 的完整复现。

## 学生学习与部署指南

详细安装步骤、实验内容及拓展练习，请查看 [LEARNING_GUIDE.md](LEARNING_GUIDE.md)。
