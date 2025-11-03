"""
基础使用示例
演示如何使用 RelayController 进行基本操作
"""

from sifli_relay_control import RelayController
import time


def main():
    # 方式1: 使用上下文管理器（推荐）
    print("=== 使用上下文管理器 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        # 打开单个通道
        print("打开通道 1")
        relay.open_channel(1)
        time.sleep(1)
        
        # 查询通道状态
        state = relay.get_channel_state(1)
        print(f"通道 1 状态: {'打开' if state else '关闭'}")
        
        # 关闭通道
        print("关闭通道 1")
        relay.close_channel(1)
        time.sleep(1)
    
    print("\n=== 手动管理连接 ===")
    # 方式2: 手动管理连接
    relay = RelayController('COM3')  # Windows 使用 COM3, Linux 使用 /dev/ttyUSB0
    
    try:
        # 连接
        relay.connect()
        print("已连接到继电器阵列")
        
        # 打开通道
        relay.open_channel(3)
        print("打开通道 3")
        time.sleep(1)
        
        # 切换通道状态
        relay.toggle_channel(3)
        print("切换通道 3 状态")
        time.sleep(1)
        
        # 查询所有通道状态
        states = relay.get_all_states()
        print(f"所有通道状态: {states}")
        
        # 获取打开的通道
        open_channels = relay.get_open_channels()
        print(f"打开的通道: {open_channels}")
        
    finally:
        # 断开连接
        relay.disconnect()
        print("已断开连接")


def pulse_example():
    """脉冲模式示例"""
    print("\n=== 脉冲模式 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        # 打开通道2，持续2秒后自动关闭
        print("通道 2 脉冲 2 秒")
        relay.pulse_channel(2, duration=2.0)
        print("脉冲完成")


def all_channels_example():
    """全通道控制示例"""
    print("\n=== 全通道控制 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        # 打开所有通道
        print("打开所有通道")
        relay.open_all()
        time.sleep(2)
        
        # 关闭所有通道
        print("关闭所有通道")
        relay.close_all()
        time.sleep(1)
        
        # 重置（与 close_all 相同）
        relay.reset()


if __name__ == '__main__':
    # 列出可用的串口
    from sifli_relay_control import SerialPortWrapper
    print("可用的串口:")
    ports = SerialPortWrapper.list_available_ports()
    for port in ports:
        print(f"  - {port['device']}: {port['description']}")
    
    print("\n" + "="*50 + "\n")
    
    # 运行示例（请根据实际情况修改串口名称）
    # main()
    # pulse_example()
    # all_channels_example()
    
    print("\n请修改示例代码中的串口名称后运行")
