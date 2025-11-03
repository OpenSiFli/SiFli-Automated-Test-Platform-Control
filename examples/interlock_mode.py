"""
互锁模式示例
演示如何使用互锁模式确保同一时间只有一个通道打开
"""

from sifli_relay_control import RelayController
import time


def basic_interlock():
    """基础互锁示例"""
    print("=== 基础互锁模式 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        # 使用互锁模式切换通道
        channels = [1, 3, 5, 7, 9, 2, 4, 6, 8, 10]
        
        for channel in channels:
            print(f"切换到通道 {channel}")
            relay.switch_to_channel(channel)
            
            # 验证只有当前通道打开
            open_channels = relay.get_open_channels()
            print(f"  打开的通道: {open_channels}")
            assert len(open_channels) == 1, "互锁模式失败：多个通道打开"
            assert open_channels[0] == channel, f"互锁模式失败：通道不匹配"
            
            time.sleep(0.5)
        
        # 清理
        relay.close_all()
        print("互锁测试完成")


def channel_scanner():
    """通道扫描器 - 使用互锁模式顺序扫描所有通道"""
    print("\n=== 通道扫描器 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        print("开始扫描所有通道...")
        
        for channel in range(1, 11):
            relay.switch_to_channel(channel)
            state = relay.get_channel_state(channel)
            status = "✓" if state else "✗"
            print(f"通道 {channel:2d}: {status}")
            time.sleep(0.3)
        
        relay.close_all()
        print("扫描完成")


def sequential_test():
    """顺序测试 - 使用内置的顺序控制方法"""
    print("\n=== 顺序测试 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        # 定义测试序列
        test_sequence = [1, 5, 3, 7, 2, 8, 4, 9, 6, 10]
        
        print(f"测试序列: {test_sequence}")
        relay.sequence_control(test_sequence, interval=0.5)
        
        print("顺序测试完成")


def safety_interlock():
    """安全互锁示例 - 模拟多个设备但只能激活一个的场景"""
    print("\n=== 安全互锁示例 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        devices = {
            1: "电源A",
            2: "电源B",
            3: "电源C",
            4: "负载1",
            5: "负载2",
        }
        
        print("模拟设备切换（确保安全，同一时间只激活一个）")
        
        for channel, device_name in devices.items():
            print(f"\n激活设备: {device_name} (通道 {channel})")
            relay.switch_to_channel(channel)
            
            # 模拟设备工作
            print(f"  {device_name} 正在工作...")
            time.sleep(1)
            
            # 验证安全性
            open_channels = relay.get_open_channels()
            if len(open_channels) == 1:
                print(f"  ✓ 安全检查通过：只有通道 {open_channels[0]} 激活")
            else:
                print(f"  ✗ 安全警告：{len(open_channels)} 个通道同时激活！")
        
        # 关闭所有设备
        print("\n关闭所有设备")
        relay.close_all()
        print("安全互锁测试完成")


def round_robin():
    """轮询模式 - 循环切换通道"""
    print("\n=== 轮询模式 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        print("开始轮询（按 Ctrl+C 停止）...")
        
        try:
            cycle = 0
            while cycle < 3:  # 运行3个周期
                for channel in range(1, 11):
                    relay.switch_to_channel(channel)
                    print(f"周期 {cycle + 1}, 通道 {channel}", end='\r')
                    time.sleep(0.2)
                cycle += 1
            print("\n轮询完成")
        except KeyboardInterrupt:
            print("\n\n轮询已停止")
        finally:
            relay.close_all()


def channel_selector():
    """交互式通道选择器"""
    print("\n=== 交互式通道选择器 ===")
    with RelayController('/dev/ttyUSB0') as relay:
        print("输入通道号 (1-10) 来激活该通道")
        print("输入 0 关闭所有通道")
        print("输入 q 退出")
        
        while True:
            try:
                user_input = input("\n选择通道: ").strip()
                
                if user_input.lower() == 'q':
                    break
                
                channel = int(user_input)
                
                if channel == 0:
                    relay.close_all()
                    print("所有通道已关闭")
                elif 1 <= channel <= 10:
                    relay.switch_to_channel(channel)
                    print(f"已切换到通道 {channel}")
                    
                    # 显示当前状态
                    open_channels = relay.get_open_channels()
                    print(f"当前打开的通道: {open_channels}")
                else:
                    print("无效的通道号，请输入 1-10")
                    
            except ValueError:
                print("请输入有效的数字")
            except KeyboardInterrupt:
                print("\n\n退出选择器")
                break
        
        relay.close_all()
        print("通道选择器已关闭")


def main():
    """主函数"""
    try:
        basic_interlock()
        channel_scanner()
        sequential_test()
        safety_interlock()
        round_robin()
        
        # 交互式示例（取消注释以使用）
        # channel_selector()
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    print("互锁模式示例\n")
    print("互锁模式确保同一时间只有一个通道处于打开状态")
    print("这在需要避免多个设备同时激活的场景中非常有用\n")
    print("请根据实际情况修改串口名称")
    print("Windows: COM3, Linux: /dev/ttyUSB0, macOS: /dev/tty.usbserial-*\n")
    print("="*50 + "\n")
    
    # 运行示例
    # main()
