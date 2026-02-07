#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
网络访问诊断工具
检查Web UI外部访问配置
"""

import socket
import subprocess
import platform
import requests

def get_local_ip():
    """获取本地IP地址"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"

def check_port_binding():
    """检查端口绑定情况"""
    print("🔍 端口绑定检查...")
    try:
        if platform.system() == "Windows":
            result = subprocess.run(["netstat", "-an"], capture_output=True, text=True)
            lines = result.stdout.split('\n')
            for line in lines:
                if ":7860" in line and "LISTENING" in line:
                    print(f"   ✓ 端口7860正在监听: {line.strip()}")
                    return True
        else:
            result = subprocess.run(["netstat", "-tlnp"], capture_output=True, text=True)
            if ":7860" in result.stdout:
                print("   ✓ 端口7860正在监听")
                return True
    except Exception as e:
        print(f"   ❌ 检查失败: {e}")
    return False

def check_firewall():
    """检查防火墙状态(Windows)"""
    print("\n🛡️ 防火墙检查...")
    if platform.system() == "Windows":
        try:
            # 检查防火墙状态
            result = subprocess.run(["netsh", "advfirewall", "show", "allprofiles"], 
                                  capture_output=True, text=True)
            if "State" in result.stdout:
                print("   防火墙配置摘要:")
                lines = result.stdout.split('\n')
                for line in lines:
                    if "State" in line or "防火墙状态" in line:
                        print(f"   {line.strip()}")
            
            # 检查端口规则
            result = subprocess.run(["netsh", "advfirewall", "firewall", "show", "rule", "name=all"], 
                                  capture_output=True, text=True)
            port_rules = [line for line in result.stdout.split('\n') if "7860" in line]
            if port_rules:
                print("   找到7860端口相关规则:")
                for rule in port_rules[:5]:  # 只显示前5个
                    print(f"   {rule.strip()}")
            else:
                print("   ⚠️ 未找到7860端口的防火墙规则")
                
        except Exception as e:
            print(f"   ❌ 防火墙检查失败: {e}")
    else:
        print("   Linux系统防火墙检查需要sudo权限")

def test_local_access():
    """测试本地访问"""
    print("\n🏠 本地访问测试...")
    try:
        response = requests.get("http://localhost:7860", timeout=5)
        if response.status_code == 200:
            print("   ✓ 本地访问正常")
            return True
        else:
            print(f"   ❌ 本地访问失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ 本地访问异常: {e}")
        return False

def test_network_access(local_ip):
    """测试网络访问"""
    print(f"\n🌐 网络访问测试 ({local_ip}:7860)...")
    try:
        response = requests.get(f"http://{local_ip}:7860", timeout=5)
        if response.status_code == 200:
            print("   ✓ 网络访问正常")
            return True
        else:
            print(f"   ❌ 网络访问失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ 网络访问异常: {e}")
        return False

def suggest_solutions():
    """提供建议解决方案"""
    print("\n💡 解决方案建议:")
    print("1. 检查防火墙设置:")
    print("   Windows: Windows安全中心 → 防火墙和网络保护 → 允许应用通过防火墙")
    print("   或使用命令: netsh advfirewall firewall add rule name=\"Gradio7860\" dir=in action=allow protocol=TCP localport=7860")
    print("")
    print("2. 确认网络配置:")
    print("   - 确保设备在同一局域网")
    print("   - 检查路由器设置是否有访问限制")
    print("   - 确认IP地址正确")
    print("")
    print("3. 重启服务:")
    print("   - 停止当前服务")
    print("   - 重新启动Gradio服务")
    print("")
    print("4. 临时测试:")
    print("   - 可以尝试设置share=True来创建公网链接测试")

def main():
    print("🌐 Web UI网络访问诊断工具")
    print("=" * 50)
    
    local_ip = get_local_ip()
    print(f"📍 本地IP地址: {local_ip}")
    print(f"📍 访问地址: http://{local_ip}:7860")
    print()
    
    # 执行各项检查
    port_ok = check_port_binding()
    firewall_check = check_firewall()
    local_ok = test_local_access()
    network_ok = test_network_access(local_ip)
    
    print("\n" + "=" * 50)
    print("📋 诊断结果:")
    print(f"   端口绑定: {'✓ 正常' if port_ok else '❌ 异常'}")
    print(f"   本地访问: {'✓ 正常' if local_ok else '❌ 异常'}")
    print(f"   网络访问: {'✓ 正常' if network_ok else '❌ 异常'}")
    
    if port_ok and local_ok and not network_ok:
        print("\n⚠️  问题可能原因:")
        print("   - 防火墙阻止了外部访问")
        print("   - 路由器设置了访问限制")
        print("   - 网络配置问题")
        suggest_solutions()
    elif not port_ok:
        print("\n❌ 服务未正确绑定到网络接口")
        print("   请检查Gradio启动配置")
    else:
        print("\n✅ 网络配置正常")

if __name__ == "__main__":
    main()