"""
常量定义模块
定义协议中使用的所有常量
"""

from enum import IntEnum


class CommandType(IntEnum):
    """命令类型"""
    CONTROL = 0xA0  # 控制命令帧头
    QUERY = 0xA1    # 查询命令帧头


class OperationType(IntEnum):
    """操作类型"""
    CLOSE = 0x00    # 关闭
    OPEN = 0x01     # 打开
    INTERLOCK = 0x02  # 互锁模式


class ChannelAddress(IntEnum):
    """特殊通道地址"""
    ALL_CHANNELS = 0xFF  # 所有通道
    QUERY_ALL = 0x00     # 查询所有通道时使用


class ChannelState(IntEnum):
    """通道状态"""
    CLOSED = 0x00   # 关闭
    OPEN = 0x01     # 打开


# 串口配置常量
SERIAL_BAUDRATE = 9600
SERIAL_BYTESIZE = 8
SERIAL_STOPBITS = 1
SERIAL_PARITY = 'N'  # None
SERIAL_TIMEOUT = 0.2  # 200ms 超时

# 通道范围
MIN_CHANNEL = 1
MAX_CHANNEL = 10
TOTAL_CHANNELS = 10

# 命令长度
SINGLE_COMMAND_LENGTH = 4
MULTI_COMMAND_MIN_LENGTH = 6

# 响应超时
RESPONSE_TIMEOUT = 0.2  # 200ms
MAX_RETRIES = 3  # 最大重试次数
