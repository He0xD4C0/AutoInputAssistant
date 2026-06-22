import subprocess
import shutil
import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_DIR = os.path.join(SCRIPT_DIR, "venv")
REQUIREMENTS_FILE = os.path.join(SCRIPT_DIR, "requirements.txt")


class Color:
    """ANSI 颜色代码"""
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RED    = "\033[31m"
    GREEN  = "\033[32m"
    YELLOW = "\033[33m"
    CYAN   = "\033[36m"

def _enable_ansi():
    """在 Windows 上启用 ANSI 转义序列支持"""
    if os.name == "nt":
        os.system("")  # 启用 Windows 10+ VT100 支持

_enable_ansi()


def _get_venv_python():
    """取得 venv 内的 Python 可执行文件路径"""
    if os.name == "nt":
        return os.path.join(VENV_DIR, "Scripts", "python.exe")
    return os.path.join(VENV_DIR, "bin", "python")


def _run_with_color_log(cmd, label=""):
    """运行子进程并实时输出彩色日志"""
    if label:
        print(f"{Color.CYAN}{Color.BOLD}▸ {label}{Color.RESET}")

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    for line in process.stdout:
        line = line.rstrip()
        if not line:
            continue
        # 对 pip 输出进行着色
        if "Successfully installed" in line or "already satisfied" in line:
            print(f"  {Color.GREEN}{line}{Color.RESET}")
        elif "WARNING" in line or "warning" in line:
            print(f"  {Color.YELLOW}{line}{Color.RESET}")
        elif "ERROR" in line or "error" in line:
            print(f"  {Color.RED}{line}{Color.RESET}")
        elif "Downloading" in line or "Installing" in line or "Collecting" in line:
            print(f"  {Color.CYAN}{line}{Color.RESET}")
        else:
            print(f"  {Color.DIM}{line}{Color.RESET}")

    process.wait()
    return process.returncode


def _upgrade_pip(venv_python):
    """升级 venv 内的 pip"""
    rc = _run_with_color_log(
        [venv_python, "-m", "pip", "install", "--upgrade", "pip", "--progress-bar", "on"],
        label="⬆️  升级 pip",
    )
    if rc == 0:
        print(f"  {Color.GREEN}✅ pip 已是最新版本{Color.RESET}\n")
    else:
        print(f"  {Color.YELLOW}⚠️  pip 升级失败，继续使用当前版本{Color.RESET}\n")


def _install_requirements(venv_python):
    """从 requirements.txt 安装依赖"""
    rc = _run_with_color_log(
        [venv_python, "-m", "pip", "install", "-r", REQUIREMENTS_FILE, "--progress-bar", "on"],
        label="📦 安装依赖",
    )
    if rc == 0:
        print(f"  {Color.GREEN}✅ 所有依赖已安装{Color.RESET}\n")
    else:
        print(f"  {Color.RED}❌ 依赖安装失败，请检查 requirements.txt{Color.RESET}\n")
        sys.exit(1)


def _is_valid_venv():
    """检查现有 venv 是否完整可用"""
    venv_python = _get_venv_python()
    return os.path.isfile(venv_python)


def setup_venv():
    """自动建立 venv、升级 pip、安装依赖后重新运行脚本"""
    # 判断是否已在 venv 中运行
    in_venv = (hasattr(sys, 'real_prefix') or
               (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix))

    if in_venv:
        return  # 已在 venv 中，直接继续

    # 检查现有 venv 是否完整
    if os.path.isdir(VENV_DIR):
        if _is_valid_venv():
            print("📂 已检测到现有 venv\n")
        else:
            print("⚠️  检测到损坏的 venv，正在删除并重建 ...")
            shutil.rmtree(VENV_DIR)
            subprocess.check_call([sys.executable, "-m", "venv", VENV_DIR])
            print("✅ venv 重建完成\n")
    else:
        print("⏳ 虚拟环境不存在，正在建立 venv ...")
        subprocess.check_call([sys.executable, "-m", "venv", VENV_DIR])
        print("✅ venv 建立完成\n")

    is_new_venv = not os.path.isdir(os.path.join(VENV_DIR, "Lib"))
    venv_python = _get_venv_python()

    if is_new_venv:
        # 新建的 venv 需要升级 pip
        _upgrade_pip(venv_python)

    # 安装依赖
    _install_requirements(venv_python)

    print("\n🎉 环境准备就绪！")

    # 用 venv 的 Python 重新执行本脚本
    print("🔄 正在使用 venv 重新启动 ...\n")
    if os.name == "nt":
        # Windows 下 os.execv 不够稳定，改用 subprocess
        result = subprocess.run([venv_python] + sys.argv)
        sys.exit(result.returncode)
    else:
        os.execv(venv_python, [venv_python] + sys.argv)

# 先执行 venv 设置
setup_venv()

import pyautogui
import keyboard
import time
import threading

# 全局暂停标志
_pause_event = threading.Event()
_pause_event.set()  # 初始为非暂停状态


def _on_f8():
    """F8 按下时切换暂停/继续"""
    if _pause_event.is_set():
        _pause_event.clear()
        print(f"\n{Color.YELLOW}⏸  已暂停 — 再按 F8 继续{Color.RESET}")
    else:
        _pause_event.set()
        print(f"\n{Color.GREEN}▶  已继续{Color.RESET}")


def type_txt_file(file_path):
    """读取txt文件并在3秒后模拟键盘输入，F5 全局暂停/继续"""
    if not os.path.exists(file_path):
        print(f"❌ 错误：找不到文件 '{file_path}'")
        return

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ 读取文件失败：{e}")
        return

    if not content.strip():
        print("⚠️  文件内容为空，无需输入")
        return

    print(f"📄 已载入文件：{os.path.basename(file_path)}")
    print(f"📏 总字符数：{len(content)}")
    print(f"💡 提示：输入过程中按 {Color.CYAN}F8{Color.RESET} 暂停/继续")
    print("\n⏳ 倒计时开始...")

    for i in range(3, 0, -1):
        print(f"   {i} 秒后开始输入，请点击目标输入框...", end="\r")
        time.sleep(1)

    print("\n⌨️  正在输入... (请勿移动鼠标或操作键盘)")

    # 注册全局 F5 热键
    keyboard.add_hotkey("f8", _on_f8)

    try:
        for char in content:
            _pause_event.wait()  # 暂停时阻塞在这里
            if char == '\n':
                pyautogui.press('enter')
            elif char == '\t':
                pyautogui.press('tab')
            else:
                # 直接发送 Unicode 字符，不经过剪贴板
                pyautogui.write(char)
            time.sleep(0.05)
        print("✅ 输入完成！")
    except Exception as e:
        print(f"❌ 输入过程中出错：{e}")
        print("💡 提示：如果输入被中断，请重新运行程序")
    finally:
        keyboard.remove_hotkey("f8")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("请拖入txt文件到此处（或输入路径，留空则读取 input.txt）: ").strip()
        file_path = file_path.strip('"').strip("'")

    if not file_path:
        file_path = os.path.join(SCRIPT_DIR, "input.txt")
        print(f"📄 未指定文件，自动读取: {file_path}")

    type_txt_file(file_path)

    print("\n按 Enter 键退出...")
    input()