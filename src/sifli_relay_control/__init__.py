"""
SiFli Relay Control Library

一个用于控制继电器阵列的Python库
支持通过串口控制10路继电器阵列
"""

__version__ = "0.1.0"
__author__ = "SiFli"
__license__ = "MIT"

from .relay import RelayController
from .serial_port import SerialPortWrapper
from .protocol import RelayProtocol
from .constants import (
    CommandType,
    OperationType,
    ChannelState,
    MIN_CHANNEL,
    MAX_CHANNEL,
    TOTAL_CHANNELS,
)
from .exceptions import (
    RelayControlError,
    SerialPortError,
    PortNotOpenError,
    PortOpenError,
    CommandError,
    InvalidChannelError,
    InvalidCommandError,
    ResponseError,
    ResponseTimeoutError,
    InvalidResponseError,
    ChecksumError,
)

# 设置日志
import logging

logging.getLogger(__name__).addHandler(logging.NullHandler())

# 导出的公共API
__all__ = [
    # 主要类
    "RelayController",
    "SerialPortWrapper",
    "RelayProtocol",
    # 常量
    "CommandType",
    "OperationType",
    "ChannelState",
    "MIN_CHANNEL",
    "MAX_CHANNEL",
    "TOTAL_CHANNELS",
    # 异常
    "RelayControlError",
    "SerialPortError",
    "PortNotOpenError",
    "PortOpenError",
    "CommandError",
    "InvalidChannelError",
    "InvalidCommandError",
    "ResponseError",
    "ResponseTimeoutError",
    "InvalidResponseError",
    "ChecksumError",
]
