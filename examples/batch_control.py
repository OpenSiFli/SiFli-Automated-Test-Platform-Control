"""
批量控制示例
演示如何批量控制多个通道
"""

from sifli_relay_control import RelayController
import time


def batch_open_close():
    """批量打开和关闭通道"""
    print("=== 批量打开和关闭通道 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        # 批量打开奇数通道
        odd_channels = [1, 3, 5, 7, 9]
        print(f"批量打开通道: {odd_channels}")
        relay.open_channels(odd_channels)
        time.sleep(2)
        
        # 查询状态
        states = relay.get_states_dict()
        print("当前状态:")
        for channel, state in states.items():
            status = "●" if state else "○"
            print(f"  通道{channel:2d}: {status}")
        
        time.sleep(1)
        
        # 批量关闭
        print(f"\n批量关闭通道: {odd_channels}")
        relay.close_channels(odd_channels)
        time.sleep(1)
        
        # 批量打开偶数通道
        even_channels = [2, 4, 6, 8, 10]
        print(f"\n批量打开通道: {even_channels}")
        relay.open_channels(even_channels)
        time.sleep(2)
        
        # 清理
        relay.close_all()


def selective_control():
    """选择性控制示例"""
    print("\n=== 选择性控制 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        # 打开一些通道
        relay.open_channels([1, 2, 3, 4, 5])
        print("打开通道 1-5")
        time.sleep(1)
        
        # 获取打开的通道
        open_channels = relay.get_open_channels()
        print(f"当前打开的通道: {open_channels}")
        
        # 只关闭部分通道
        to_close = [2, 4]
        print(f"关闭通道: {to_close}")
        relay.close_channels(to_close)
        time.sleep(1)
        
        # 再次查询
        open_channels = relay.get_open_channels()
        print(f"剩余打开的通道: {open_channels}")
        
        # 清理
        relay.close_all()


def pattern_control():
    """模式控制示例"""
    print("\n=== 模式控制 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        patterns = [
            [1, 3, 5, 7, 9],      # 奇数
            [2, 4, 6, 8, 10],     # 偶数
            [1, 2, 3, 4, 5],      # 前半部分
            [6, 7, 8, 9, 10],     # 后半部分
            [1, 10],              # 边缘
            [5, 6],               # 中间
        ]
        
        for i, pattern in enumerate(patterns, 1):
            print(f"\n模式 {i}: {pattern}")
            relay.open_channels(pattern)
            time.sleep(1)
            relay.close_all()
            time.sleep(0.5)


def wave_effect():
    """波浪效果示例"""
    print("\n=== 波浪效果 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        print("创建波浪效果...")
        
        # 从左到右
        for i in range(1, 11):
            # 打开当前通道和相邻通道
            channels_to_open = []
            if i > 1:
                channels_to_open.append(i - 1)
            channels_to_open.append(i)
            if i < 10:
                channels_to_open.append(i + 1)
            
            relay.open_channels(channels_to_open)
            time.sleep(0.2)
            relay.close_all()
            time.sleep(0.1)
        
        print("波浪效果完成")


def main():
    """主函数"""
    try:
        batch_open_close()
        selective_control()
        pattern_control()
        wave_effect()
    except Exception as e:
        print(f"错误: {e}")


if __name__ == '__main__':
    print("批量控制示例\n")
    print("请根据实际情况修改串口名称")
    print("Windows: COM3, Linux: /dev/ttyUSB0, macOS: /dev/tty.usbserial-*\n")
    print("="*50 + "\n")
    
    # 运行示例
    # main()
