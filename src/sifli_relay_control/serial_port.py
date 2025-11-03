"""
串口通信模块
负责底层串口通信
"""

import time
import logging
from typing import Optional
import serial
from serial.tools import list_ports

from .constants import (
    SERIAL_BAUDRATE, SERIAL_BYTESIZE, SERIAL_STOPBITS,
    SERIAL_PARITY, SERIAL_TIMEOUT, RESPONSE_TIMEOUT
)
from .exceptions import (
    SerialPortError, PortNotOpenError, PortOpenError, ResponseTimeoutError
)


logger = logging.getLogger(__name__)


class SerialPortWrapper:
    """串口通信封装类"""
    
    def __init__(
        self,
        port: str,
        baudrate: int = SERIAL_BAUDRATE,
        bytesize: int = SERIAL_BYTESIZE,
        stopbits: int = SERIAL_STOPBITS,
        parity: str = SERIAL_PARITY,
        timeout: float = SERIAL_TIMEOUT
    ):
        """
        初始化串口包装器
        
        Args:
            port: 串口名称 (如 'COM3' 或 '/dev/ttyUSB0')
            baudrate: 波特率，默认9600
            bytesize: 数据位，默认8
            stopbits: 停止位，默认1
            parity: 奇偶校验，默认'N'(无)
            timeout: 读取超时时间(秒)，默认0.2
        """
        self.port = port
        self.baudrate = baudrate
        self.bytesize = bytesize
        self.stopbits = stopbits
        self.parity = parity
        self.timeout = timeout
        self._serial: Optional[serial.Serial] = None
    
    def open(self) -> None:
        """
        打开串口
        
        Raises:
            PortOpenError: 串口打开失败
        """
        if self._serial is not None and self._serial.is_open:
            logger.warning(f"串口 {self.port} 已经打开")
            return
        
        try:
            self._serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=self.bytesize,
                stopbits=self.stopbits,
                parity=self.parity,
                timeout=self.timeout
            )
            # 清空缓冲区
            self._serial.reset_input_buffer()
            self._serial.reset_output_buffer()
            logger.info(f"成功打开串口 {self.port}")
        except serial.SerialException as e:
            raise PortOpenError(f"打开串口 {self.port} 失败: {e}")
    
    def close(self) -> None:
        """关闭串口"""
        if self._serial is not None and self._serial.is_open:
            self._serial.close()
            logger.info(f"关闭串口 {self.port}")
        self._serial = None
    
    def is_open(self) -> bool:
        """检查串口是否打开"""
        return self._serial is not None and self._serial.is_open
    
    def write(self, data: bytes) -> int:
        """
        写入数据到串口
        
        Args:
            data: 要发送的字节数据
            
        Returns:
            写入的字节数
            
        Raises:
            PortNotOpenError: 串口未打开
            SerialPortError: 写入失败
        """
        if not self.is_open():
            raise PortNotOpenError("串口未打开，无法写入数据")
        
        try:
            # 清空输入缓冲区，避免读取到旧数据
            self._serial.reset_input_buffer()
            
            written = self._serial.write(data)
            self._serial.flush()
            
            logger.debug(f"发送数据: {' '.join(f'{b:02X}' for b in data)}")
            return written
        except serial.SerialException as e:
            raise SerialPortError(f"写入数据失败: {e}")
    
    def read(self, size: int = 1, timeout: Optional[float] = None) -> bytes:
        """
        从串口读取数据
        
        Args:
            size: 要读取的字节数
            timeout: 读取超时时间(秒)，None表示使用默认值
            
        Returns:
            读取的字节数据
            
        Raises:
            PortNotOpenError: 串口未打开
            ResponseTimeoutError: 读取超时
            SerialPortError: 读取失败
        """
        if not self.is_open():
            raise PortNotOpenError("串口未打开，无法读取数据")
        
        try:
            # 使用指定的超时时间
            if timeout is not None:
                old_timeout = self._serial.timeout
                self._serial.timeout = timeout
            
            data = self._serial.read(size)
            
            # 恢复原超时时间
            if timeout is not None:
                self._serial.timeout = old_timeout
            
            if len(data) < size:
                raise ResponseTimeoutError(
                    f"读取超时，期望{size}字节，实际收到{len(data)}字节"
                )
            
            logger.debug(f"接收数据: {' '.join(f'{b:02X}' for b in data)}")
            return data
        except serial.SerialException as e:
            raise SerialPortError(f"读取数据失败: {e}")
    
    def read_until_expected(
        self,
        expected_length: int,
        timeout: float = RESPONSE_TIMEOUT
    ) -> bytes:
        """
        读取指定长度的数据，带超时
        
        Args:
            expected_length: 期望读取的字节数
            timeout: 超时时间(秒)
            
        Returns:
            读取的字节数据
        """
        return self.read(expected_length, timeout)
    
    def __enter__(self):
        """上下文管理器入口"""
        self.open()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()
        return False
    
    def __del__(self):
        """析构函数"""
        self.close()
    
    @staticmethod
    def list_available_ports() -> list:
        """
        列出所有可用的串口
        
        Returns:
            可用串口列表，每个元素包含端口信息
        """
        ports = list_ports.comports()
        return [
            {
                'device': port.device,
                'name': port.name,
                'description': port.description,
                'hwid': port.hwid
            }
            for port in ports
        ]
