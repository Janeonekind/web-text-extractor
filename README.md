# web-text-extractor

从公开网页或 X/Twitter 公开推文/文章中提取正文，输出干净的 Markdown。

## 功能
- 普通网页正文提取（基于 trafilatura）
- X/Twitter 推文/文章提取（基于 api.fxtwitter.com）
- 输出 Markdown，方便翻译、总结、做笔记

## 安装
在命令行运行：
    pip install -r requirements.txt

## 用法
在命令行运行：
    python extract.py "https://x.com/thedankoe/status/2010751592346030461"
    python extract.py "https://example.com/article" > article.md

## 限制
- 仅处理公开可访问内容
- 不绕过登录墙、付费墙、验证码

## License
MIT
## Windows 一键使用

1. 安装 Python 3.9+（https://www.python.org/downloads/ ，务必勾选 Add python.exe to PATH）
2. 下载本仓库，双击 run.bat
3. 粘贴网址回车，首次运行会自动安装依赖
4. 也可以命令行运行：python extract.py "https://example.com"
