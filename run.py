#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
舆情检测系统启动脚本
"""

import sys
import subprocess
import importlib.util
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 7):
        print("❌ 错误: 需要Python 3.7或更高版本")
        print(f"当前版本: {sys.version}")
        sys.exit(1)
    print(f"✅ Python版本检查通过: {sys.version.split()[0]}")

def check_dependencies():
    """检查依赖包"""
    required_packages = [
        'flask',
        'requests', 
        'bs4',
        'jieba',
        'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} 未安装")
    
    if missing_packages:
        print(f"\n⚠️  缺少依赖包: {', '.join(missing_packages)}")
        print("请运行以下命令安装依赖:")
        print("pip install -r requirements.txt")
        return False
    
    return True

def install_dependencies():
    """安装依赖包"""
    print("正在安装依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ 依赖包安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖包安装失败: {e}")
        return False

def create_directories():
    """创建必要的目录"""
    directories = ['templates', 'static/css', 'static/js']
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ 目录已创建: {directory}")

def main():
    """主函数"""
    print("🚀 舆情检测系统启动器")
    print("=" * 50)
    
    # 检查Python版本
    check_python_version()
    
    # 创建目录
    create_directories()
    
    # 检查依赖
    if not check_dependencies():
        print("\n是否自动安装依赖包? (y/n): ", end="")
        choice = input().lower()
        
        if choice in ['y', 'yes', '是']:
            if not install_dependencies():
                sys.exit(1)
        else:
            print("请手动安装依赖包后重新运行")
            sys.exit(1)
    
    print("\n✅ 所有检查通过!")
    print("正在启动舆情检测系统...")
    print("=" * 50)
    
    # 启动Flask应用
    try:
        from app import app
        print("🌐 系统已启动，访问地址: http://localhost:5000")
        print("按 Ctrl+C 停止服务")
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 系统已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 