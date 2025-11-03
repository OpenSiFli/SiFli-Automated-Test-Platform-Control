"""
协议层模块
负责命令的构建和响应的解析
"""

from typing import List, Tuple, Optional
from .constants import (
    CommandType, OperationType, ChannelAddress, ChannelState,
    MIN_CHANNEL, MAX_CHANNEL, TOTAL_CHANNELS
)
from .exceptions import (
    InvalidChannelError, InvalidCommandError, InvalidResponseError
)


class RelayProtocol:
    """继电器协议处理类"""
    
    @staticmethod
    def validate_channel(channel: int) -> None:
        """
        验证通道号是否有效
        
        Args:
            channel: 通道号 (1-10)
            
        Raises:
            InvalidChannelError: 通道号无效
        """
        if not (MIN_CHANNEL <= channel <= MAX_CHANNEL):
            raise InvalidChannelError(
                f"通道号必须在 {MIN_CHANNEL}-{MAX_CHANNEL} 范围内，收到: {channel}"
            )
    
    @staticmethod
    def validate_channels(channels: List[int]) -> None:
        """
        验证多个通道号是否有效
        
        Args:
            channels: 通道号列表
            
        Raises:
            InvalidChannelError: 通道号无效
        """
        for channel in channels:
            RelayProtocol.validate_channel(channel)
    
    @staticmethod
    def build_single_control_command(channel: int, operation: OperationType) -> bytes:
        """
        构建单通道控制命令
        
        Args:
            channel: 通道号 (1-10)
            operation: 操作类型 (OPEN/CLOSE/INTERLOCK)
            
        Returns:
            命令字节串
            
        Example:
            打开通道1: A0 01 01 A2
            关闭通道5: A0 05 00 A1
            互锁通道3: A0 03 02 A3
        """
        RelayProtocol.validate_channel(channel)
        
        header = CommandType.CONTROL
        checksum = header + channel + operation
        
        return bytes([header, channel, operation, checksum & 0xFF])
    
    @staticmethod
    def build_all_control_command(operation: OperationType) -> bytes:
        """
        构建全通道控制命令
        
        Args:
            operation: 操作类型 (OPEN/CLOSE)
            
        Returns:
            命令字节串
            
        Example:
            全部打开: A0 FF 01 A2
            全部关闭: A0 FF 00 A1
        """
        if operation == OperationType.INTERLOCK:
            raise InvalidCommandError("全通道控制不支持互锁模式")
        
        header = CommandType.CONTROL
        channel = ChannelAddress.ALL_CHANNELS
        checksum = header + channel + operation
        
        return bytes([header, channel, operation, checksum & 0xFF])
    
    @staticmethod
    def build_multi_control_command(channels: List[int], operation: OperationType) -> bytes:
        """
        构建多通道控制命令
        
        Args:
            channels: 通道号列表
            operation: 操作类型 (OPEN/CLOSE)
            
        Returns:
            命令字节串
            
        Example:
            打开通道1,3,5,7: A0 01 03 05 07 01 A2
        """
        if operation == OperationType.INTERLOCK:
            raise InvalidCommandError("多通道控制不支持互锁模式")
        
        RelayProtocol.validate_channels(channels)
        
        if len(channels) == 0:
            raise InvalidCommandError("通道列表不能为空")
        
        header = CommandType.CONTROL
        checksum = header + sum(channels) + operation
        
        cmd = [header] + channels + [operation, checksum & 0xFF]
        return bytes(cmd)
    
    @staticmethod
    def build_query_single_command(channel: int) -> bytes:
        """
        构建单通道查询命令
        
        Args:
            channel: 通道号 (1-10)
            
        Returns:
            命令字节串
            
        Example:
            查询通道3: A1 03 00 A1
        """
        RelayProtocol.validate_channel(channel)
        
        header = CommandType.QUERY
        operation = 0x00
        checksum = header + channel + operation
        
        return bytes([header, channel, operation, checksum & 0xFF])
    
    @staticmethod
    def build_query_all_command() -> bytes:
        """
        构建全通道查询命令
        
        Returns:
            命令字节串
            
        Example:
            查询所有通道: A1 00 FF A1
        """
        header = CommandType.QUERY
        channel = ChannelAddress.QUERY_ALL
        operation = ChannelAddress.ALL_CHANNELS
        checksum = header + channel + operation
        
        return bytes([header, channel, operation, checksum & 0xFF])
    
    @staticmethod
    def parse_single_query_response(response: bytes, channel: int) -> bool:
        """
        解析单通道查询响应
        
        Args:
            response: 响应字节串
            channel: 查询的通道号
            
        Returns:
            True表示打开，False表示关闭
            
        Example:
            响应: A1 03 01 A1 -> True (通道3打开)
        """
        if len(response) != 4:
            raise InvalidResponseError(f"响应长度错误，期望4字节，收到{len(response)}字节")
        
        if response[0] != CommandType.QUERY:
            raise InvalidResponseError(f"响应帧头错误，期望0x{CommandType.QUERY:02X}，收到0x{response[0]:02X}")
        
        if response[1] != channel:
            raise InvalidResponseError(f"响应通道号错误，期望{channel}，收到{response[1]}")
        
        state = response[2]
        if state not in [ChannelState.CLOSED, ChannelState.OPEN]:
            raise InvalidResponseError(f"响应状态值无效: 0x{state:02X}")
        
        # 验证校验和
        expected_checksum = (response[0] + response[1] + response[2]) & 0xFF
        if response[3] != expected_checksum:
            raise InvalidResponseError(
                f"校验和错误，期望0x{expected_checksum:02X}，收到0x{response[3]:02X}"
            )
        
        return state == ChannelState.OPEN
    
    @staticmethod
    def parse_all_query_response(response: bytes) -> List[bool]:
        """
        解析全通道查询响应
        
        Args:
            response: 响应字节串
            
        Returns:
            通道状态列表，索引0对应通道1
            
        Example:
            响应: A1 FF 01 00 01 00 00 00 00 00 00 01 A1
            返回: [True, False, True, False, False, False, False, False, False, True]
        """
        expected_length = 2 + TOTAL_CHANNELS + 1  # 帧头 + FF + 10个状态 + 校验
        if len(response) != expected_length:
            raise InvalidResponseError(
                f"响应长度错误，期望{expected_length}字节，收到{len(response)}字节"
            )
        
        if response[0] != CommandType.QUERY:
            raise InvalidResponseError(f"响应帧头错误，期望0x{CommandType.QUERY:02X}，收到0x{response[0]:02X}")
        
        if response[1] != ChannelAddress.ALL_CHANNELS:
            raise InvalidResponseError(f"响应标识错误，期望0xFF，收到0x{response[1]:02X}")
        
        # 提取状态数据
        states = []
        for i in range(TOTAL_CHANNELS):
            state = response[2 + i]
            if state not in [ChannelState.CLOSED, ChannelState.OPEN]:
                raise InvalidResponseError(f"通道{i+1}状态值无效: 0x{state:02X}")
            states.append(state == ChannelState.OPEN)
        
        # 验证校验和
        expected_checksum = sum(response[:-1]) & 0xFF
        if response[-1] != expected_checksum:
            raise InvalidResponseError(
                f"校验和错误，期望0x{expected_checksum:02X}，收到0x{response[-1]:02X}"
            )
        
        return states
