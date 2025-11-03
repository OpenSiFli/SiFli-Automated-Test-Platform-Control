"""
测试协议层
"""

import pytest
from sifli_relay_control.protocol import RelayProtocol
from sifli_relay_control.constants import (
    CommandType, OperationType, ChannelAddress, ChannelState
)
from sifli_relay_control.exceptions import (
    InvalidChannelError, InvalidCommandError, InvalidResponseError
)


class TestChannelValidation:
    """测试通道验证"""
    
    def test_valid_channels(self):
        """测试有效的通道号"""
        for channel in range(1, 11):
            RelayProtocol.validate_channel(channel)  # 不应抛出异常
    
    def test_invalid_channel_zero(self):
        """测试无效通道号: 0"""
        with pytest.raises(InvalidChannelError):
            RelayProtocol.validate_channel(0)
    
    def test_invalid_channel_negative(self):
        """测试无效通道号: 负数"""
        with pytest.raises(InvalidChannelError):
            RelayProtocol.validate_channel(-1)
    
    def test_invalid_channel_too_large(self):
        """测试无效通道号: 超过10"""
        with pytest.raises(InvalidChannelError):
            RelayProtocol.validate_channel(11)


class TestSingleControlCommands:
    """测试单通道控制命令"""
    
    def test_open_channel_1(self):
        """测试打开通道1命令"""
        cmd = RelayProtocol.build_single_control_command(1, OperationType.OPEN)
        assert cmd == bytes([0xA0, 0x01, 0x01, 0xA2])
    
    def test_close_channel_5(self):
        """测试关闭通道5命令"""
        cmd = RelayProtocol.build_single_control_command(5, OperationType.CLOSE)
        assert cmd == bytes([0xA0, 0x05, 0x00, 0xA5])
    
    def test_interlock_channel_3(self):
        """测试互锁模式通道3命令"""
        cmd = RelayProtocol.build_single_control_command(3, OperationType.INTERLOCK)
        assert cmd == bytes([0xA0, 0x03, 0x02, 0xA5])
    
    def test_invalid_channel(self):
        """测试无效通道号"""
        with pytest.raises(InvalidChannelError):
            RelayProtocol.build_single_control_command(15, OperationType.OPEN)


class TestAllControlCommands:
    """测试全通道控制命令"""
    
    def test_open_all(self):
        """测试打开所有通道命令"""
        cmd = RelayProtocol.build_all_control_command(OperationType.OPEN)
        assert cmd == bytes([0xA0, 0xFF, 0x01, 0xA0])
    
    def test_close_all(self):
        """测试关闭所有通道命令"""
        cmd = RelayProtocol.build_all_control_command(OperationType.CLOSE)
        assert cmd == bytes([0xA0, 0xFF, 0x00, 0x9F])
    
    def test_interlock_all_not_supported(self):
        """测试全通道不支持互锁模式"""
        with pytest.raises(InvalidCommandError):
            RelayProtocol.build_all_control_command(OperationType.INTERLOCK)


class TestMultiControlCommands:
    """测试多通道控制命令"""
    
    def test_open_multiple_channels(self):
        """测试打开多个通道"""
        cmd = RelayProtocol.build_multi_control_command([1, 3, 5, 7], OperationType.OPEN)
        assert cmd == bytes([0xA0, 0x01, 0x03, 0x05, 0x07, 0x01, 0xB1])
    
    def test_close_multiple_channels(self):
        """测试关闭多个通道"""
        cmd = RelayProtocol.build_multi_control_command([2, 4, 6, 8], OperationType.CLOSE)
        assert cmd == bytes([0xA0, 0x02, 0x04, 0x06, 0x08, 0x00, 0xB4])
    
    def test_empty_channel_list(self):
        """测试空通道列表"""
        with pytest.raises(InvalidCommandError):
            RelayProtocol.build_multi_control_command([], OperationType.OPEN)
    
    def test_invalid_channel_in_list(self):
        """测试列表中包含无效通道"""
        with pytest.raises(InvalidChannelError):
            RelayProtocol.build_multi_control_command([1, 2, 15], OperationType.OPEN)
    
    def test_interlock_not_supported(self):
        """测试多通道不支持互锁模式"""
        with pytest.raises(InvalidCommandError):
            RelayProtocol.build_multi_control_command([1, 2], OperationType.INTERLOCK)


class TestQueryCommands:
    """测试查询命令"""
    
    def test_query_single_channel(self):
        """测试查询单通道命令"""
        cmd = RelayProtocol.build_query_single_command(3)
        assert cmd == bytes([0xA1, 0x03, 0x00, 0xA4])
    
    def test_query_all_channels(self):
        """测试查询所有通道命令"""
        cmd = RelayProtocol.build_query_all_command()
        assert cmd == bytes([0xA1, 0x00, 0xFF, 0xA0])


class TestResponseParsing:
    """测试响应解析"""
    
    def test_parse_single_query_response_open(self):
        """测试解析单通道查询响应 - 打开状态"""
        response = bytes([0xA1, 0x03, 0x01, 0xA5])
        state = RelayProtocol.parse_single_query_response(response, 3)
        assert state is True
    
    def test_parse_single_query_response_closed(self):
        """测试解析单通道查询响应 - 关闭状态"""
        response = bytes([0xA1, 0x05, 0x00, 0xA6])
        state = RelayProtocol.parse_single_query_response(response, 5)
        assert state is False
    
    def test_parse_single_query_invalid_length(self):
        """测试响应长度错误"""
        response = bytes([0xA1, 0x03, 0x01])  # 缺少校验位
        with pytest.raises(InvalidResponseError):
            RelayProtocol.parse_single_query_response(response, 3)
    
    def test_parse_single_query_invalid_header(self):
        """测试响应帧头错误"""
        response = bytes([0xA0, 0x03, 0x01, 0xA4])  # 错误的帧头
        with pytest.raises(InvalidResponseError):
            RelayProtocol.parse_single_query_response(response, 3)
    
    def test_parse_single_query_invalid_channel(self):
        """测试响应通道号错误"""
        response = bytes([0xA1, 0x05, 0x01, 0xA7])
        with pytest.raises(InvalidResponseError):
            RelayProtocol.parse_single_query_response(response, 3)  # 期望通道3，收到5
    
    def test_parse_single_query_invalid_checksum(self):
        """测试校验和错误"""
        response = bytes([0xA1, 0x03, 0x01, 0xFF])  # 错误的校验和
        with pytest.raises(InvalidResponseError):
            RelayProtocol.parse_single_query_response(response, 3)
    
    def test_parse_all_query_response(self):
        """测试解析所有通道查询响应"""
        # 通道1,3,10打开，其他关闭
        response = bytes([0xA1, 0xFF, 0x01, 0x00, 0x01, 0x00, 0x00, 
                         0x00, 0x00, 0x00, 0x00, 0x01, 0xA5])
        states = RelayProtocol.parse_all_query_response(response)
        expected = [True, False, True, False, False, False, False, False, False, True]
        assert states == expected
    
    def test_parse_all_query_invalid_length(self):
        """测试全通道查询响应长度错误"""
        response = bytes([0xA1, 0xFF, 0x01, 0x00])  # 长度不足
        with pytest.raises(InvalidResponseError):
            RelayProtocol.parse_all_query_response(response)
