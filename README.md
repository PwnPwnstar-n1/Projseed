[English Version](./README_EN.md)
# projseed

---

一个零依赖、单文件、跨平台的命令行工具，用于根据树形目录文本一键生成项目结构。

它特别适合以下场景：

- 通过 AI / ChatGPT 生成了项目目录结构后，想快速落地
- 经常创建包含大量文件和子目录的项目骨架
- 想避免手动一个个创建目录和文件
- 希望有一个部署简单、即拿即用的脚手架工具

---

## 特性

- 零第三方依赖
- 单文件即可运行
- 跨平台支持：Windows / macOS / Linux
- 支持从树形目录文本生成目录和文件
- 支持预览生成结果
- 支持结构校验
- 默认不覆盖已有文件，更安全
- 支持为 Markdown 文件自动写入标题
- 支持从文件、标准输入、剪贴板读取结构文本
- 适合个人项目、笔记库、模板项目、CTF 提示词库等场景

---

## 适用场景

例如你有这样一段目录结构：

```text
ctf_prompts/
├── 00_prefix_strict.md
├── 01_general_controller.md
├── web/
│   ├── web_initial.md
│   ├── web_source_audit.md
│   ├── web_js_api.md
│   ├── web_token.md
│   └── web_logic.md
├── reverse/
│   ├── rev_initial.md
│   ├── rev_pseudocode_to_python.md
│   ├── rev_asm.md
│   ├── rev_debug_plan.md
│   └── rev_symbolic.md
└── utility/
    ├── minimal_validation.md
    └── automation.md
```

使用 `projseed` 后，你可以一键创建完整结构，而不需要手动逐个新建文件。

---

## 安装 / 部署

### 方式一：直接运行（推荐）

项目为单文件工具，无需安装依赖。

```bash
python projseed.py --help
```

只要你的环境中安装了 Python 3.9+，即可直接使用。

---

### 方式二：Linux / macOS 作为命令使用

给脚本增加执行权限：

```bash
chmod +x projseed.py
```

直接运行：

```bash
./projseed.py --help
```

如果想全局使用：

```bash
mkdir -p ~/.local/bin
cp projseed.py ~/.local/bin/projseed
chmod +x ~/.local/bin/projseed
```

然后确保 `~/.local/bin` 在 `PATH` 中，即可直接执行：

```bash
projseed --help
```

---

### 方式三：Windows 下使用

直接执行：

```powershell
python projseed.py --help
```

如果你希望像普通命令一样使用，可以创建一个 `projseed.bat`：

```bat
@echo off
python D:\your_path\projseed.py %*
```

之后即可执行：

```powershell
projseed generate -i structure.txt
```

---

## 命令总览

```bash
python projseed.py init
python projseed.py validate -i structure.txt
python projseed.py preview -i structure.txt
python projseed.py generate -i structure.txt
```

支持的子命令：

- `init`：初始化示例模板库
- `validate`：校验树结构文本是否合法
- `preview`：预览将要创建的目录和文件
- `generate`：实际创建目录和文件

---

## 快速开始

### 1. 准备目录结构文本

创建一个 `structure.txt` 文件，例如：

```text
my_project/
├── README.md
├── src/
│   ├── main.py
│   └── utils.py
├── docs/
│   └── intro.md
└── tests/
    └── test_main.py
```

---

### 2. 校验结构

```bash
python projseed.py validate -i structure.txt
```

---

### 3. 预览生成结果

```bash
python projseed.py preview -i structure.txt
```

---

### 4. 生成项目结构

```bash
python projseed.py generate -i structure.txt
```

生成后目录结构如下：

```text
my_project/
├── README.md
├── src/
│   ├── main.py
│   └── utils.py
├── docs/
│   └── intro.md
└── tests/
    └── test_main.py
```

---

## 从剪贴板直接生成

如果你已经复制了树形结构文本，可以直接从剪贴板读取：

```bash
python projseed.py generate --clipboard
```

也可以先预览：

```bash
python projseed.py preview --clipboard
```

---

## 指定输出目录

默认会在当前目录生成结构，也可以指定输出位置：

```bash
python projseed.py generate -i structure.txt -o ./projects
```

例如上面的命令会在 `./projects` 下生成项目目录。

---

## 为 Markdown 自动写入标题

如果你希望在创建 `.md` 文件时自动写入一级标题，可以加上：

```bash
python projseed.py generate -i structure.txt --init-md
```

例如：

- `intro.md` 会自动写入：

```md
# intro
```

- `web_initial.md` 会自动写入：

```md
# web_initial
```

---

## 初始化示例模板库

执行：

```bash
python projseed.py init
```

默认会在用户目录下创建模板目录，并写入一个示例模板，例如：

```text
~/.projseed/templates/ctf_prompts.tree
```

也可以指定模板目录：

```bash
python projseed.py init --template-dir ./templates
```

---

## 命令说明

### `init`

初始化示例模板库。

```bash
python projseed.py init
```

可选参数：

- `--template-dir`：指定模板目录
- `--force`：覆盖已有模板文件

---

### `validate`

校验树结构文本是否可解析。

```bash
python projseed.py validate -i structure.txt
```

可选输入方式：

- `-i, --input`：从文件读取
- `--clipboard`：从系统剪贴板读取
- 标准输入：直接粘贴内容

---

### `preview`

预览即将创建的目录和文件，不实际写入磁盘。

```bash
python projseed.py preview -i structure.txt
```

常用参数：

- `-o, --output`：指定输出目录
- `--force`：按覆盖模式预览
- `--init-md`：预览 Markdown 初始化行为

---

### `generate`

根据结构文本实际创建目录和文件。

```bash
python projseed.py generate -i structure.txt
```

常用参数：

- `-o, --output`：指定输出目录
- `--force`：允许覆盖 Markdown 初始化写入；普通文件仅更新时间戳
- `--init-md`：为 Markdown 文件自动写入标题

---

## 输入格式要求

`projseed` 使用标准树形目录文本，推荐使用类似 `tree` 命令输出的格式，例如：

```text
project/
├── README.md
├── src/
│   ├── app.py
│   └── config.py
└── docs/
    └── usage.md
```

注意：

- 第一行必须是根目录
- 子项应使用 `├──` / `└──`
- 缩进应保持规范
- 目录建议以 `/` 结尾
- 文件不需要 `/`

---

## 安全设计

为了降低误操作风险，工具采用以下默认策略：

- 默认不覆盖已有文件
- 自动校验结构合法性
- 拒绝危险路径，例如：
  - 绝对路径
  - 包含 `..` 的路径穿越
- 支持先 `preview` 再 `generate`

推荐使用流程：

```bash
python projseed.py validate -i structure.txt
python projseed.py preview -i structure.txt
python projseed.py generate -i structure.txt
```

---

## 示例：CTF Prompt 目录一键生成

```text
ctf_prompts/
├── 00_prefix_strict.md
├── 01_general_controller.md
├── web/
│   ├── web_initial.md
│   ├── web_source_audit.md
│   ├── web_js_api.md
│   ├── web_token.md
│   └── web_logic.md
├── reverse/
│   ├── rev_initial.md
│   ├── rev_pseudocode_to_python.md
│   ├── rev_asm.md
│   ├── rev_debug_plan.md
│   └── rev_symbolic.md
├── crypto/
│   ├── crypto_initial.md
│   ├── crypto_rsa.md
│   ├── crypto_xor_encoding.md
│   └── crypto_math_model.md
└── utility/
    ├── minimal_validation.md
    ├── debug_error.md
    └── automation.md
```

执行：

```bash
python projseed.py generate -i ctf_prompts.tree --init-md
```

即可快速生成完整结构。

---

## 常见问题

### 1. 需要安装第三方依赖吗？

不需要。  
`projseed` 基于 Python 标准库实现。

---

### 2. 支持哪些系统？

支持：

- Windows
- macOS
- Linux

只要有 Python 3.9+ 即可运行。

---

### 3. 已有文件会被覆盖吗？

默认不会。

如果使用 `--force`：

- Markdown 文件在初始化时可能会被重写
- 普通文件只更新时间戳，不清空原内容

建议先使用 `preview` 确认。

---

### 4. 可以直接从 ChatGPT 输出的目录树生成吗？

可以。  
只要格式是标准树结构文本，就可以：

- 保存为文件后生成
- 直接粘贴到标准输入
- 复制后通过 `--clipboard` 读取

---

### 5. 目录一定要以 `/` 结尾吗？

建议是。  
这样解析更明确，也更不容易出错。

---

## 未来规划

- 支持通过模板名称直接生成
- 支持列出本地模板
- 支持变量替换
- 支持更多文件初始化模板
- 支持打包为可安装命令

---

## License

MIT

---

## 贡献

欢迎提交 Issue 和 PR 来改进这个工具。

如果你有以下需求，也欢迎讨论：

- 模板管理
- 文件内容模板化
- 更完整的脚手架能力
- 批量生成不同项目类型结构

---

