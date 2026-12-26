# repren 中文实用指南（Windows / CJK / 日常批量重构与改名增强版）

> 上游项目：[jlevy/repren](https://github.com/jlevy/repren)（MIT 许可，纯 Python 零第三方依赖）。
> 本分支在保持上游 CLI / JSON / 库 API 完全兼容的基础上，针对 **Windows 日常文件整理、中文/日文/韩文编码文本、多文件安全预览与批处理** 做了全面工程强化。

## 直接上手（无需安装重型依赖）

在仓库根目录（或将该目录加入 `PYTHONPATH` / 执行 `pip install -e .`）后，直接运行：

```powershell
# 查看帮助
python -m repren --help

# 查看内置与自定义预设
python -m repren --list-presets
```

## 常见日常高频场景

### 1. 安全预览 + Diff 差异对比（零磁盘改动）

```powershell
# 先预览会改哪些文件、具体改了哪几行（不生成任何临时文件或空目录）
python -m repren --dry-run --diff --from "旧项目名" --to "新项目名" .\notes
```

### 2. 批量整理/重命名文件（序号、Windows 非法字符清理、仅改文件名）

```powershell
# 仅重命名文件名（不动父目录和盘符），自动加 2 位序号并清理 Windows 非法字符，同时保存回滚清单
python -m repren --renames --names-only --seq --seq-start 1 --seq-pad 2 --sanitize-windows `
  --from "(.*)\.srt" --to "EP{n}_\1.srt" --save-manifest .\undo.json .\subtitles

# 如需一键回滚（即使使用了 --seq 或遇到重名 .1 后缀也能准确恢复）
python -m repren --undo-manifest .\undo.json
```

### 3. 按扩展名 / Glob 过滤 + 自动跳过二进制文件（防止误伤图片/视频）

```powershell
# 混合目录中只处理 .md / .txt / .srt，自动跳过 PNG/MP4/ZIP 等二进制文件
python -m repren --ext md,txt,srt --skip-binary --from "http://" --to "https://" .\workspace

# 使用通配符排除构建目录
python -m repren --glob "*.md" --exclude-glob "node_modules" --from "TODO" --to "DONE" .
```

### 4. 中日韩多编码自动识别与 BOM 控制

```powershell
# 自动识别 UTF-8 / UTF-8-BOM / UTF-16 / GB18030 / Shift-JIS / EUC-KR，按原编码回写
python -m repren --encoding auto --from "旧台词" --to "新台词" .\subs

# 转为带 UTF-8 BOM（方便 Windows 记事本 / Excel 打开 CSV）
python -m repren --encoding auto --bom --from "a" --to "a" .\export.csv
```

### 5. 一键预设与自定义规则持久化

内置预设：`win-safe-names`（清理 Windows 文件名非法字符）、`fullwidth-ascii`（全角数字/字母/空格转半角）、`crlf-to-lf`、`lf-to-crlf`、`trim-trailing`、`collapse-blank-lines`。

```powershell
# 使用内置全角转半角预设（--no-backup 不留 .orig 备份）
python -m repren --preset fullwidth-ascii --no-backup .\notes.md

# 将常用规则保存为个人预设，日后随时复用
python -m repren --save-preset fix-brand --from "AcmeOld" --to "AcmeNew"
python -m repren --preset fix-brand .\docs
```
