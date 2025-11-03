"""
继电器控制核心模块
提供高级API用于控制继电器阵列
"""

import logging
import time
from typing import List, Optional, Dict

from .serial_port import SerialPortWrapper
from .protocol import RelayProtocol
from .constants import (
    OperationType, MIN_CHANNEL, MAX_CHANNEL, 
    TOTAL_CHANNELS, MAX_RETRIES, RESPONSE_TIMEOUT
)
from .exceptions import (
    RelayControlError, InvalidChannelError, ResponseTimeoutError
)


logger = logging.getLogger(__name__)


class RelayController:
    """
    继电器阵列控制器
    
    提供简单易用的API来控制10路继电器阵列
    支持单通道、多通道、互锁模式等多种控制方式
    
    Example:
        >>> # 使用上下文管理器
        >>> with RelayController('/dev/ttyUSB0') as relay:
        ...     relay.open_channel(1)
        ...     relay.close_channel(1)
        
        >>> # 手动管理
        >>> relay = RelayController('COM3')
        >>> relay.connect()
        >>> relay.open_all()
        >>> relay.disconnect()
    """
    
    def __init__(
        self,
        port: str,
        baudrate: int = 9600,
        auto_connect: bool = False,
        max_retries: int = MAX_RETRIES,
        response_timeout: float = RESPONSE_TIMEOUT
    ):
        """
        初始化继电器控制器
        
        Args:
            port: 串口名称 (如 'COM3' 或 '/dev/ttyUSB0')
            baudrate: 波特率，默认9600
            auto_connect: 是否自动连接，默认False
            max_retries: 命令失败时的最大重试次数
            response_timeout: 响应超时时间(秒)
        """
        self.port = port
        self.baudrate = baudrate
        self.max_retries = max_retries
        self.response_timeout = response_timeout
        
        self._serial = SerialPortWrapper(port, baudrate)
        self._protocol = RelayProtocol()
        
        if auto_connect:
            self.connect()
    
    def connect(self) -> None:
        """
        连接到继电器阵列
        
        Raises:
            PortOpenError: 串口打开失败
        """
        self._serial.open()
        logger.info(f"成功连接到继电器阵列 (端口: {self.port})")
    
    def disconnect(self) -> None:
        """断开与继电器阵列的连接"""
        self._serial.close()
        logger.info("已断开与继电器阵列的连接")
    
    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self._serial.is_open()
    
    def _send_command(self, command: bytes, expected_response_length: int = 0) -> Optional[bytes]:
        """
        发送命令并接收响应（内部方法）
        
        Args:
            command: 要发送的命令
            expected_response_length: 期望的响应长度，0表示不需要响应
            
        Returns:
            响应数据，如果不需要响应则返回None
        """
        for attempt in range(self.max_retries):
            try:
                # 发送命令
                self._serial.write(command)
                
                # 如果需要响应，读取数据
                if expected_response_length > 0:
                    response = self._serial.read_until_expected(
                        expected_response_length,
                        self.response_timeout
                    )
                    return response
                
                # 短暂延迟，确保设备处理命令
                time.sleep(0.01)
                return None
                
            except ResponseTimeoutError as e:
                logger.warning(f"命令超时 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    raise
                time.sleep(0.05)  # 重试前短暂延迟
            except Exception as e:
                logger.error(f"发送命令失败: {e}")
                raise
    
    # ============ 单通道控制 ============
    
    def open_channel(self, channel: int) -> None:
        """
        打开指定通道
        
        Args:
            channel: 通道号 (1-10)
            
        Raises:
            InvalidChannelError: 通道号无效
            PortNotOpenError: 串口未打开
        """
        command = self._protocol.build_single_control_command(
            channel, OperationType.OPEN
        )
        self._send_command(command)
        logger.info(f"打开通道 {channel}")
    
    def close_channel(self, channel: int) -> None:
        """
        关闭指定通道
        
        Args:
            channel: 通道号 (1-10)
            
        Raises:
            InvalidChannelError: 通道号无效
            PortNotOpenError: 串口未打开
        """
        command = self._protocol.build_single_control_command(
            channel, OperationType.CLOSE
        )
        self._send_command(command)
        logger.info(f"关闭通道 {channel}")
    
    def toggle_channel(self, channel: int) -> None:
        """
        切换通道状态（如果打开则关闭，如果关闭则打开）
        
        Args:
            channel: 通道号 (1-10)
        """
        current_state = self.get_channel_state(channel)
        if current_state:
            self.close_channel(channel)
        else:
            self.open_channel(channel)
    
    # ============ 互锁模式 ============
    
    def switch_to_channel(self, channel: int) -> None:
        """
        互锁模式：打开指定通道，关闭其他所有通道
        确保同一时间只有一个通道处于打开状态
        
        Args:
            channel: 通道号 (1-10)
            
        Raises:
            InvalidChannelError: 通道号无效
            PortNotOpenError: 串口未打开
        """
        command = self._protocol.build_single_control_command(
            channel, OperationType.INTERLOCK
        )
        self._send_command(command)
        logger.info(f"互锁模式：切换到通道 {channel}")
    
    # ============ 全通道控制 ============
    
    def open_all(self) -> None:
        """
        打开所有通道
        
        Raises:
            PortNotOpenError: 串口未打开
        """
        command = self._protocol.build_all_control_command(OperationType.OPEN)
        self._send_command(command)
        logger.info("打开所有通道")
    
    def close_all(self) -> None:
        """
        关闭所有通道
        
        Raises:
            PortNotOpenError: 串口未打开
        """
        command = self._protocol.build_all_control_command(OperationType.CLOSE)
        self._send_command(command)
        logger.info("关闭所有通道")
    
    # ============ 多通道批量控制 ============
    
    def open_channels(self, channels: List[int]) -> None:
        """
        批量打开多个通道
        
        Args:
            channels: 通道号列表
            
        Raises:
            InvalidChannelError: 通道号无效
            PortNotOpenError: 串口未打开
            
        Example:
            >>> relay.open_channels([1, 3, 5, 7])
        """
        command = self._protocol.build_multi_control_command(
            channels, OperationType.OPEN
        )
        self._send_command(command)
        logger.info(f"批量打开通道: {channels}")
    
    def close_channels(self, channels: List[int]) -> None:
        """
        批量关闭多个通道
        
        Args:
            channels: 通道号列表
            
        Raises:
            InvalidChannelError: 通道号无效
            PortNotOpenError: 串口未打开
            
        Example:
            >>> relay.close_channels([2, 4, 6, 8])
        """
        command = self._protocol.build_multi_control_command(
            channels, OperationType.CLOSE
        )
        self._send_command(command)
        logger.info(f"批量关闭通道: {channels}")
    
    # ============ 状态查询 ============
    
    def get_channel_state(self, channel: int) -> bool:
        """
        查询单个通道状态
        
        Args:
            channel: 通道号 (1-10)
            
        Returns:
            True表示打开，False表示关闭
            
        Raises:
            InvalidChannelError: 通道号无效
            PortNotOpenError: 串口未打开
            ResponseTimeoutError: 响应超时
        """
        command = self._protocol.build_query_single_command(channel)
        response = self._send_command(command, expected_response_length=4)
        state = self._protocol.parse_single_query_response(response, channel)
        logger.debug(f"通道 {channel} 状态: {'打开' if state else '关闭'}")
        return state
    
    def get_all_states(self) -> List[bool]:
        """
        查询所有通道状态
        
        Returns:
            状态列表，索引0对应通道1，True表示打开，False表示关闭
            
        Raises:
            PortNotOpenError: 串口未打开
            ResponseTimeoutError: 响应超时
            
        Example:
            >>> states = relay.get_all_states()
            >>> print(f"通道1状态: {'打开' if states[0] else '关闭'}")
        """
        command = self._protocol.build_query_all_command()
        expected_length = 2 + TOTAL_CHANNELS + 1  # 帧头 + FF + 10个状态 + 校验
        response = self._send_command(command, expected_response_length=expected_length)
        states = self._protocol.parse_all_query_response(response)
        logger.debug(f"所有通道状态: {states}")
        return states
    
    def get_states_dict(self) -> Dict[int, bool]:
        """
        获取所有通道状态的字典形式
        
        Returns:
            字典，键为通道号(1-10)，值为状态(True/False)
            
        Example:
            >>> states = relay.get_states_dict()
            >>> print(f"通道3: {'打开' if states[3] else '关闭'}")
        """
        states = self.get_all_states()
        return {i + 1: state for i, state in enumerate(states)}
    
    def get_open_channels(self) -> List[int]:
        """
        获取所有打开的通道号列表
        
        Returns:
            打开的通道号列表
            
        Example:
            >>> open_channels = relay.get_open_channels()
            >>> print(f"打开的通道: {open_channels}")
        """
        states = self.get_all_states()
        return [i + 1 for i, state in enumerate(states) if state]
    
    def get_closed_channels(self) -> List[int]:
        """
        获取所有关闭的通道号列表
        
        Returns:
            关闭的通道号列表
        """
        states = self.get_all_states()
        return [i + 1 for i, state in enumerate(states) if not state]
    
    # ============ 便捷方法 ============
    
    def reset(self) -> None:
        """
        重置所有通道（关闭所有通道）
        """
        self.close_all()
        logger.info("重置继电器阵列")
    
    def pulse_channel(self, channel: int, duration: float = 1.0) -> None:
        """
        脉冲模式：打开通道指定时间后自动关闭
        
        Args:
            channel: 通道号 (1-10)
            duration: 持续时间(秒)，默认1秒
        """
        self.open_channel(channel)
        time.sleep(duration)
        self.close_channel(channel)
        logger.info(f"通道 {channel} 脉冲 {duration}秒")
    
    def sequence_control(self, channels: List[int], interval: float = 0.5) -> None:
        """
        顺序控制：依次打开通道，每次只打开一个（使用互锁模式）
        
        Args:
            channels: 通道号列表
            interval: 每个通道之间的间隔时间(秒)
        """
        for channel in channels:
            self.switch_to_channel(channel)
            time.sleep(interval)
        logger.info(f"顺序控制完成: {channels}")
    
    # ============ 上下文管理器支持 ============
    
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        # 可选：退出时关闭所有通道
        # self.close_all()
        self.disconnect()
        return False
    
    def __repr__(self) -> str:
        """字符串表示"""
        status = "已连接" if self.is_connected() else "未连接"
        return f"<RelayController(port={self.port}, status={status})>"
