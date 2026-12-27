# GuitarTab AI

**开源的音频/MIDI 转吉他谱工具，支持多语言界面。**

GuitarTab AI 可以把吉他录音或 MIDI 文件转换成易读的 ASCII 吉他谱和结构化 JSON。它是一个透明、可由社区共同改进的方案，用来替代封闭、需要付费或加入粉丝群才能取得谱子的服务。

> **请尊重创作者和版权。** 只能处理你拥有、已获得授权，或依法可以转写的音频。本项目不会绕过付费墙、粉丝群门槛、DRM、登录限制或其他访问控制。自动生成的谱子只是辅助参考，不能替代原作品、授权或正式出版的乐谱。

[English](README.md) · [繁體中文](README.zh-TW.md)

## 功能

- 标准、Drop D、降半音、Drop C、DADGAD、Open G 等调弦。
- 音频输入（Spotify Basic Pitch）和 MIDI 输入。
- 输出 `.tab.txt` 文本谱与 `.tab.json` 结构化数据。
- 命令行界面和内置 Tkinter 图形界面。
- English、繁體中文、简体中文、日本語界面。
- 内置 demo，无需下载模型即可测试。
- 转写、MIDI 读取、指法分配、渲染和国际化模块分离。

## 快速开始

建议使用 Python 3.10–3.12 安装音频转写依赖。

```bash
git clone https://github.com/bux74192-lang/guitartab-ai.git
cd guitartab-ai

python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -e ".[transcribe,dev]"
```

只使用 MIDI 转谱和测试时：

```bash
pip install -e ".[dev]"
```

运行示例：

```bash
guitartab-ai --demo --lang zh-CN
```

转换文件：

```bash
guitartab-ai my_guitar_cover.mp3 --lang zh-CN --tuning standard
guitartab-ai my_song.mid --tuning drop-d
guitartab-ai-gui
```

## 限制

Basic Pitch 最适合清晰、以单一吉他为主的录音。和弦、失真、鼓、人声、混响和多乐器可能造成多检或漏检。当前版本尚未实现小节量化、Guitar Pro/MusicXML 导出，以及滑音、推弦、捶弦等技巧的完整标记。

## 贡献

欢迎提交 Issue、Pull Request、翻译和测试录音。新增语言请复制 `src/guitartab_ai/locales/en.json`，翻译后在 `src/guitartab_ai/i18n.py` 的 `SUPPORTED_LANGUAGES` 中注册。

## 许可证

[MIT License](LICENSE)
