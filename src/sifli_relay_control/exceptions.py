"""
自定义异常模块
定义库中使用的所有异常类
"""


class RelayControlError(Exception):
    """继电器控制基础异常"""
    pass


class SerialPortError(RelayControlError):
    """串口通信异常"""
    pass


class PortNotOpenError(SerialPortError):
    """串口未打开异常"""
    pass


class PortOpenError(SerialPortError):
    """串口打开失败异常"""
    pass


class CommandError(RelayControlError):
    """命令相关异常"""
    pass


class InvalidChannelError(CommandError):
    """无效的通道号异常"""
    pass


class InvalidCommandError(CommandError):
    """无效的命令异常"""
    pass


class ResponseError(RelayControlError):
    """响应相关异常"""
    pass


class ResponseTimeoutError(ResponseError):
    """响应超时异常"""
    pass


class InvalidResponseError(ResponseError):
    """无效的响应数据异常"""
    pass


class ChecksumError(ResponseError):
    """校验和错误异常"""
    pass
