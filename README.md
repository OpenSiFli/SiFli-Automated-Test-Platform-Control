# SiFli Automated Test Platform Control

一个用于通过串口控制继电器阵列的Python库。

内部项目，由LLM生成

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

## ✨ 特性

- 🔌 **简单易用**：提供直观的API接口
- 🔒 **类型安全**：完整的类型注解支持
- 🛡️ **错误处理**：完善的异常处理机制
- 🔄 **多种控制模式**：单通道、批量、互锁、全开全关
- 📊 **状态查询**：实时查询继电器状态
- 🎯 **上下文管理器**：自动管理串口连接
- 📝 **完整文档**：详细的使用示例和API文档

## 📦 安装

使用 pip 安装：

```bash
pip install sifli-relay-control
```

使用 uv 安装（推荐）：

```bash
uv pip install sifli-relay-control
```

从源码安装：

```bash
git clone https://github.com/yourusername/sifli-relay-control.git
cd sifli-relay-control
uv pip install -e .
```

## 🚀 快速开始

### 基础使用

```python
from sifli_relay_control import RelayController

# 使用上下文管理器（推荐）
with RelayController('/dev/ttyUSB0') as relay:
    # 打开通道1
    relay.open_channel(1)
    
    # 查询通道状态
    state = relay.get_channel_state(1)
    print(f"通道1状态: {'打开' if state else '关闭'}")
    
    # 关闭通道1
    relay.close_channel(1)
```

### 批量控制

```python
with RelayController('COM3') as relay:
    # 批量打开多个通道
    relay.open_channels([1, 3, 5, 7, 9])
    
    # 批量关闭
    relay.close_channels([1, 3, 5, 7, 9])
    
    # 打开所有通道
    relay.open_all()
    
    # 关闭所有通道
    relay.close_all()
```

### 互锁模式

互锁模式确保同一时间只有一个通道处于打开状态：

```python
with RelayController('/dev/ttyUSB0') as relay:
    # 切换到通道3（自动关闭其他通道）
    relay.switch_to_channel(3)
    
    # 顺序控制
    relay.sequence_control([1, 2, 3, 4, 5], interval=0.5)
```

### 状态查询

```python
with RelayController('/dev/ttyUSB0') as relay:
    # 查询所有通道状态
    states = relay.get_all_states()
    
    # 获取打开的通道列表
    open_channels = relay.get_open_channels()
    print(f"打开的通道: {open_channels}")
    
    # 获取状态字典
    states_dict = relay.get_states_dict()
    for channel, state in states_dict.items():
        print(f"通道{channel}: {'打开' if state else '关闭'}")
```

### 高级功能

```python
with RelayController('/dev/ttyUSB0') as relay:
    # 脉冲模式：打开2秒后自动关闭
    relay.pulse_channel(5, duration=2.0)
    
    # 切换通道状态
    relay.toggle_channel(3)
    
    # 重置所有通道
    relay.reset()
```

## 📚 协议说明

本库支持的继电器阵列使用以下串口协议：

- **波特率**: 9600
- **数据位**: 8
- **停止位**: 1
- **奇偶校验**: 无
- **通道数**: 10

详细的协议规范请参考 [rule.md](rule.md)。

## 🔧 开发

### 环境设置

```bash
# 克隆仓库
git clone https://github.com/yourusername/sifli-relay-control.git
cd sifli-relay-control

# 使用 uv 安装开发依赖
uv pip install -e ".[dev]"
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=sifli_relay_control --cov-report=html

# 运行特定测试
pytest tests/test_protocol.py
```

### 代码格式化

```bash
# 使用 black 格式化代码
black src/sifli_relay_control

# 使用 ruff 检查代码
ruff check src/sifli_relay_control
```

## 📖 示例

更多示例请查看 [examples](examples/) 目录：

- [basic_usage.py](examples/basic_usage.py) - 基础使用示例
- [batch_control.py](examples/batch_control.py) - 批量控制示例
- [interlock_mode.py](examples/interlock_mode.py) - 互锁模式示例

## 🛠️ API 文档

### RelayController

主要的继电器控制器类。

#### 初始化参数

- `port` (str): 串口名称（如 'COM3' 或 '/dev/ttyUSB0'）
- `baudrate` (int): 波特率，默认 9600
- `auto_connect` (bool): 是否自动连接，默认 False
- `max_retries` (int): 最大重试次数，默认 3
- `response_timeout` (float): 响应超时时间（秒），默认 0.2

#### 主要方法

**连接管理**
- `connect()` - 连接到继电器阵列
- `disconnect()` - 断开连接
- `is_connected()` - 检查连接状态

**单通道控制**
- `open_channel(channel)` - 打开指定通道
- `close_channel(channel)` - 关闭指定通道
- `toggle_channel(channel)` - 切换通道状态

**互锁模式**
- `switch_to_channel(channel)` - 互锁模式切换通道

**全通道控制**
- `open_all()` - 打开所有通道
- `close_all()` - 关闭所有通道
- `reset()` - 重置（关闭所有通道）

**批量控制**
- `open_channels(channels)` - 批量打开多个通道
- `close_channels(channels)` - 批量关闭多个通道

**状态查询**
- `get_channel_state(channel)` - 查询单个通道状态
- `get_all_states()` - 查询所有通道状态
- `get_states_dict()` - 获取状态字典
- `get_open_channels()` - 获取打开的通道列表
- `get_closed_channels()` - 获取关闭的通道列表

**高级功能**
- `pulse_channel(channel, duration)` - 脉冲模式
- `sequence_control(channels, interval)` - 顺序控制

## 🤝 贡献

欢迎贡献！请随时提交 Pull Request。

1. Fork 本仓库
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开一个 Pull Request

## 📄 许可证

本项目采用 Apache-2.0 许可证 - 详见 [LICENSE](LICENSE) 文件。

## 📮 联系方式

- 项目主页: https://github.com/yourusername/sifli-relay-control
- 问题反馈: https://github.com/yourusername/sifli-relay-control/issues

## 🙏 致谢

感谢所有为这个项目做出贡献的人！

---

Made with ❤️ by SiFli Team
