import subprocess
import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_DIR = os.path.join(SCRIPT_DIR, "venv")
REQUIREMENTS_FILE = os.path.join(SCRIPT_DIR, "requirements.txt")

# 项目所需的依赖列表
REQUIRED_PACKAGES = ["pyautogui"]


def _get_venv_python():
    """取得 venv 内的 Python 可执行文件路径"""
    if os.name == "nt":
        return os.path.join(VENV_DIR, "Scripts", "python.exe")
    return os.path.join(VENV_DIR, "bin", "python")


def _ensure_requirements():
    """如果 requirements.txt 不存在，自动生成"""
    if not os.path.isfile(REQUIREMENTS_FILE):
        print("📝 正在生成 requirements.txt ...")
        with open(REQUIREMENTS_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(REQUIRED_PACKAGES) + "\n")
        print("✅ requirements.txt 已生成")
    else:
        print("📄 已找到 requirements.txt")


def _upgrade_pip(venv_python):
    """升级 venv 内的 pip"""
    print("⬆️  正在升级 pip ...")
    try:
        subprocess.check_call(
            [venv_python, "-m", "pip", "install", "--upgrade", "pip", "--quiet"],
            stdout=subprocess.DEVNULL,
        )
        print("✅ pip 已是最新版本")
    except subprocess.CalledProcessError:
        print("⚠️  pip 升级失败，继续使用当前版本")


def _install_requirements(venv_python):
    """从 requirements.txt 安装依赖"""
    print("📦 正在安装依赖 ...")
    try:
        subprocess.check_call(
            [venv_python, "-m", "pip", "install", "-r", REQUIREMENTS_FILE, "--quiet"]
        )
        print("✅ 所有依赖已安装")
    except subprocess.CalledProcessError:
        print("⚠️  部分依赖安装失败，尝试逐个安装 ...")
        for pkg in REQUIRED_PACKAGES:
            try:
                subprocess.check_call(
                    [venv_python, "-m", "pip", "install", pkg, "--quiet"]
                )
                print(f"   ✅ {pkg}")
            except subprocess.CalledProcessError:
                print(f"   ❌ {pkg} 安装失败")


def _verify_environment(venv_python):
    """验证依赖是否可用"""
    print("🔍 正在验证环境 ...")
    for pkg in REQUIRED_PACKAGES:
        try:
            subprocess.check_call(
                [venv_python, "-c", f"import {pkg}"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            print(f"   ✅ {pkg} 可用")
        except subprocess.CalledProcessError:
            print(f"   ❌ {pkg} 不可用，请手动安装: pip install {pkg}")
            return False
    return True


def setup_venv():
    """自动建立 venv、升级 pip、安装依赖、验证环境后重新运行脚本"""
    # 判断是否已在 venv 中运行
    in_venv = (hasattr(sys, 'real_prefix') or
               (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix))

    if in_venv:
        return  # 已在 venv 中，直接继续

    is_new_venv = not os.path.isdir(VENV_DIR)

    # 如果 venv 不存在则建立
    if is_new_venv:
        print("⏳ 虚拟环境不存在，正在建立 venv ...")
        subprocess.check_call([sys.executable, "-m", "venv", VENV_DIR])
        print("✅ venv 建立完成\n")
    else:
        print("📂 已检测到现有 venv\n")

    venv_python = _get_venv_python()

    # 完善环境流程
    _ensure_requirements()

    if is_new_venv:
        # 新建的 venv 需要升级 pip
        _upgrade_pip(venv_python)

    # 安装依赖
    _install_requirements(venv_python)

    # 验证环境
    if not _verify_environment(venv_python):
        print("\n❌ 环境验证失败，请检查错误信息")
        sys.exit(1)

    print("\n🎉 环境准备就绪！")

    # 用 venv 的 Python 重新执行本脚本
    print("🔄 正在使用 venv 重新启动 ...\n")
    os.execv(venv_python, [venv_python] + sys.argv)

# 先执行 venv 设置
setup_venv()

import pyautogui
import time

# 使用方法：在终端运行 python autoinput.py 你的文件.txt
# 首次运行会自动建立 venv 并安装依赖

def type_txt_file(file_path):
    """读取txt文件并在3秒后模拟键盘输入"""
    
    # 1. 检查文件是否存在
    if not os.path.exists(file_path):
        print(f"❌ 错误：找不到文件 '{file_path}'")
        return
    
    # 2. 读取文件内容
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ 读取文件失败：{e}")
        return
    
    # 如果文件为空
    if not content.strip():
        print("⚠️  文件内容为空，无需输入")
        return
    
    # 3. 显示文件信息
    print(f"📄 已载入文件：{os.path.basename(file_path)}")
    print(f"📏 总字符数：{len(content)}")
    print("\n⏳ 倒计时开始...")
    
    # 4. 3秒倒计时（给你时间切换窗口和点击输入框）
    for i in range(3, 0, -1):
        print(f"   {i} 秒后开始输入，请点击目标输入框...", end="\r")
        time.sleep(1)
    
    print("\n⌨️  正在输入... (请勿移动鼠标或操作键盘)")
    
    # 5. 模拟键盘输入（interval=0.05秒/字，模拟人类打字速度）
    try:
        pyautogui.typewrite(content, interval=0.05)
        print("✅ 输入完成！")
    except Exception as e:
        print(f"❌ 输入过程中出错：{e}")
        print("💡 提示：如果输入被中断，请重新运行程序")

if __name__ == "__main__":
    # 从命令行参数获取文件路径
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # 如果没有参数，让用户手动输入
        file_path = input("请拖入txt文件到此处（或输入路径，留空则读取 input.txt）: ").strip()
        # 如果用户拖入文件，路径可能带引号，去除引号
        file_path = file_path.strip('"').strip("'")

    # 如果路径为空白，默认读取脚本目录下的 input.txt
    if not file_path:
        file_path = os.path.join(SCRIPT_DIR, "input.txt")
        print(f"📄 未指定文件，自动读取: {file_path}")

    type_txt_file(file_path)
    
    # 输入完成后暂停，方便查看结果
    print("\n按 Enter 键退出...")
    input()