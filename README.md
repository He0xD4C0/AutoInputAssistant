# AutoInputAssistant

自动键盘输入助手 — 读取 `.txt` 文件并模拟键盘逐字输入。

你也受够了这个对吧：

![AutoInputAssistant](image.png)


## 功能

- 📄 读取 txt 文件内容（默认读取 `input.txt`）
- ⌨️ 模拟人类打字速度自动输入
- ⏳ 3 秒倒计时，方便切换窗口
- 🔄 首次运行自动建立 venv，升级 pip，安装依赖，验证环境，无需手动配置
- 📝 自动生成 `requirements.txt` 管理依赖

## 使用方法

```bash
python autoinput.py 你的文件.txt
```

也可以不带参数，运行后手动输入文件路径（留空则自动读取 `input.txt`）：

```bash
python autoinput.py
# 提示时拖入文件或输入路径，直接按 Enter 读取 input.txt
```

## 运行流程

1. 检测/建立虚拟环境（自动）
2. 生成 `requirements.txt`（如不存在）
3. 升级 pip 至最新版本（新 venv 时）
4. 从 `requirements.txt` 安装所有依赖
5. 验证依赖是否可用
6. 读取指定 txt 文件（未指定则读取 `input.txt`）
7. 3 秒倒计时 → 点击目标输入框
8. 自动逐字输入内容

## 系统要求

- Python 3.6+
- 首次运行需联网（安装依赖）

## 注意事项

- 输入过程中请勿移动鼠标或操作键盘
- 如果输入被中断，重新运行即可
- 虚拟环境会创建在脚本同目录的 `venv/` 下
