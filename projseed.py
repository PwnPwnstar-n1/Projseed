
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
projseed: 从树形目录文本快速生成项目结构

功能:
- init      初始化示例模板库
- validate  校验树结构文本
- preview   预览将创建的目录和文件
- generate  实际创建目录和文件

特点:
- 零依赖
- 单文件
- 跨平台
- 默认不覆盖已有文件
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

APP_NAME = "projseed"
DEFAULT_TEMPLATE_DIR = Path.home() / f".{APP_NAME}" / "templates"

TREE_BRANCH_MARKERS = ("├── ", "└── ")
INDENT_UNIT = 4

class ProjSeedError(Exception):
    pass

@dataclass
class Node:
    depth: int
    name: str
    is_dir: bool
    source_line: str

def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

def normalize_root_name(name: str) -> str:
    return name.rstrip("/\\").strip()

def is_probably_root_line(line: str) -> bool:
    raw = line.strip()
    if not raw:
        return False
    return not any(marker in raw for marker in TREE_BRANCH_MARKERS)

def parse_tree_line(line: str) -> Optional[Node]:
    raw = line.rstrip("\n")
    if not raw.strip():
        return None

    stripped = raw.strip()

    # 根节点
    if is_probably_root_line(raw):
        return Node(
            depth=0,
            name=stripped,
            is_dir=stripped.endswith(("/", "\\")),
            source_line=raw,
        )

    marker_pos = -1
    marker_len = 0
    for marker in TREE_BRANCH_MARKERS:
        pos = raw.find(marker)
        if pos != -1:
            marker_pos = pos
            marker_len = len(marker)
            break

    if marker_pos == -1:
        raise ProjSeedError(f"无法解析行: {raw}")

    prefix = raw[:marker_pos]
    name = raw[marker_pos + marker_len :].strip()

    if not name:
        raise ProjSeedError(f"空名称行: {raw}")

    # prefix 常见模式:
    # "│   " * n
    # "    " * n
    # 所以按 4 字符一层处理
    if len(prefix) % INDENT_UNIT != 0:
        raise ProjSeedError(
            f"缩进不合法(应为 {INDENT_UNIT} 字符倍数): {raw}"
        )

    depth = len(prefix) // INDENT_UNIT + 1
    return Node(
        depth=depth,
        name=name,
        is_dir=name.endswith(("/", "\\")),
        source_line=raw,
    )

def parse_tree_text(tree_text: str) -> Tuple[str, List[Tuple[Path, bool]]]:
    lines = [line for line in tree_text.splitlines() if line.strip()]
    if not lines:
        raise ProjSeedError("输入为空")

    nodes: List[Node] = []
    for line in lines:
        node = parse_tree_line(line)
        if node:
            nodes.append(node)

    if not nodes:
        raise ProjSeedError("未解析到任何节点")

    root = nodes[0]
    if root.depth != 0:
        raise ProjSeedError("第一行必须是根目录，例如: my_project/")

    if not root.is_dir:
        # 容错：根没有 / 也允许，当作目录
        root = Node(
            depth=0,
            name=root.name + "/",
            is_dir=True,
            source_line=root.source_line,
        )

    root_name = normalize_root_name(root.name)
    if not root_name:
        raise ProjSeedError("根目录名称不能为空")

    stack: List[Tuple[int, Path]] = [(0, Path(root_name))]
    items: List[Tuple[Path, bool]] = []

    for node in nodes[1:]:
        while stack and stack[-1][0] >= node.depth:
            stack.pop()

        if not stack:
            raise ProjSeedError(f"无法确定父目录: {node.source_line}")

        parent_path = stack[-1][1]
        current_path = parent_path / node.name.rstrip("/\\")
        items.append((current_path, node.is_dir))

        if node.is_dir:
            stack.append((node.depth, current_path))

    return root_name, items

def validate_no_unsafe_paths(root_name: str, items: List[Tuple[Path, bool]]) -> None:
    risky = []

    def check_path(p: Path):
        parts = p.parts
        if p.is_absolute():
            risky.append(str(p))
        if ".." in parts:
            risky.append(str(p))

    check_path(Path(root_name))
    for p, _ in items:
        check_path(p)

    if risky:
        joined = "\n".join(f"  - {x}" for x in risky)
        raise ProjSeedError(f"检测到不安全路径:\n{joined}")

def build_markdown_content(file_path: Path) -> str:
    title = file_path.stem.strip() or "Untitled"
    return f"# {title}\n\n"

def ensure_text_file(path: Path, content: str, force: bool = False) -> str:
    if path.exists() and not force:
        return "skip"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return "write"

def touch_file(path: Path, force: bool = False) -> str:
    if path.exists() and not force:
        return "skip"
    path.parent.mkdir(parents=True, exist_ok=True)
    if force and path.exists():
        # 不清空内容，仅更新时间戳更安全
        os.utime(path, None)
    else:
        path.touch(exist_ok=True)
    return "touch"

def create_structure(
    root_name: str,
    items: List[Tuple[Path, bool]],
    output_dir: Path,
    dry_run: bool = False,
    force: bool = False,
    init_md: bool = False,
) -> None:
    validate_no_unsafe_paths(root_name, items)

    root_path = output_dir / root_name
    actions: List[Tuple[str, Path]] = [("mkdir", root_path)]

    for rel_path, is_dir in items:
        abs_path = output_dir / rel_path
        actions.append(("mkdir" if is_dir else "file", abs_path))

    for action, target in actions:
        if dry_run:
            print(f"[DRY-RUN] {action:5} {target}")
            continue

        if action == "mkdir":
            target.mkdir(parents=True, exist_ok=True)
            print(f"[OK]      mkdir {target}")
        else:
            if init_md and target.suffix.lower() == ".md":
                result = ensure_text_file(
                    target,
                    build_markdown_content(target),
                    force=force,
                )
                if result == "skip":
                    print(f"[SKIP]    file  {target}")
                else:
                    print(f"[OK]      file  {target}")
            else:
                result = touch_file(target, force=force)
                if result == "skip":
                    print(f"[SKIP]    file  {target}")
                else:
                    print(f"[OK]      file  {target}")

def read_input_text(input_file: Optional[str], from_clipboard: bool = False) -> str:
    if input_file and from_clipboard:
        raise ProjSeedError("--input 与 --clipboard 不能同时使用")

    if input_file:
        path = Path(input_file)
        if not path.exists():
            raise ProjSeedError(f"输入文件不存在: {path}")
        return path.read_text(encoding="utf-8")

    if from_clipboard:
        return read_clipboard_text()

    if not sys.stdin.isatty():
        return sys.stdin.read()

    print("请粘贴树结构文本，结束后按 Ctrl+D (macOS/Linux) 或 Ctrl+Z 回车 (Windows):")
    return sys.stdin.read()

def read_clipboard_text() -> str:
    """
    尽量零依赖读取剪贴板:
    - Windows: powershell Get-Clipboard
    - macOS: pbpaste
    - Linux: wl-paste / xclip / xsel (若存在)
    """
    import subprocess
    import shutil

    try:
        if sys.platform.startswith("win"):
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
                capture_output=True,
                text=True,
                check=True,
            )
            return result.stdout
        elif sys.platform == "darwin":
            result = subprocess.run(
                ["pbpaste"],
                capture_output=True,
                text=True,
                check=True,
            )
            return result.stdout
        else:
            for cmd in (["wl-paste"], ["xclip", "-selection", "clipboard", "-o"], ["xsel", "--clipboard", "--output"]):
                if shutil.which(cmd[0]):
                    result = subprocess.run(
                        cmd,
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    return result.stdout
    except Exception as e:
        raise ProjSeedError(f"读取剪贴板失败: {e}")

    raise ProjSeedError("当前系统缺少可用剪贴板命令")

def cmd_validate(args) -> int:
    text = read_input_text(args.input, args.clipboard)
    root_name, items = parse_tree_text(text)
    validate_no_unsafe_paths(root_name, items)
    print(f"[OK] 结构有效")
    print(f"Root: {root_name}")
    print(f"Items: {len(items)}")
    return 0

def cmd_preview(args) -> int:
    text = read_input_text(args.input, args.clipboard)
    root_name, items = parse_tree_text(text)
    create_structure(
        root_name=root_name,
        items=items,
        output_dir=Path(args.output),
        dry_run=True,
        force=args.force,
        init_md=args.init_md,
    )
    return 0

def cmd_generate(args) -> int:
    text = read_input_text(args.input, args.clipboard)
    root_name, items = parse_tree_text(text)
    create_structure(
        root_name=root_name,
        items=items,
        output_dir=Path(args.output),
        dry_run=False,
        force=args.force,
        init_md=args.init_md,
    )
    return 0

SAMPLE_TEMPLATE = """ctf_prompts/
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
├── pwn/
│   ├── pwn_initial.md
│   ├── pwn_crash.md
│   ├── pwn_pwntools.md
│   └── pwn_route_compare.md
├── misc/
│   ├── misc_file_triage.md
│   ├── misc_pcap.md
│   └── misc_stego.md
├── osint/
│   └── osint_initial.md
└── utility/
    ├── minimal_validation.md
    ├── debug_error.md
    ├── result_interpret.md
    ├── compare_hypotheses.md
    ├── automation.md
    └── writeup_retro.md
"""

def cmd_init(args) -> int:
    template_dir = Path(args.template_dir or DEFAULT_TEMPLATE_DIR)
    template_dir.mkdir(parents=True, exist_ok=True)

    sample_path = template_dir / "ctf_prompts.tree"
    if sample_path.exists() and not args.force:
        print(f"[SKIP] 模板已存在: {sample_path}")
    else:
        sample_path.write_text(SAMPLE_TEMPLATE, encoding="utf-8", newline="\n")
        print(f"[OK] 已写入模板: {sample_path}")

    print(f"[OK] 模板目录: {template_dir}")
    return 0

def add_common_input_args(parser: argparse.ArgumentParser):
    parser.add_argument(
        "-i", "--input",
        help="树结构文本文件路径"
    )
    parser.add_argument(
        "--clipboard",
        action="store_true",
        help="从系统剪贴板读取树结构文本"
    )

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=APP_NAME,
        description="从树形目录文本快速生成项目结构"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # init
    p_init = subparsers.add_parser("init", help="初始化示例模板库")
    p_init.add_argument(
        "--template-dir",
        help=f"模板目录，默认: {DEFAULT_TEMPLATE_DIR}"
    )
    p_init.add_argument(
        "--force",
        action="store_true",
        help="覆盖已有模板文件"
    )
    p_init.set_defaults(func=cmd_init)

    # validate
    p_validate = subparsers.add_parser("validate", help="校验树结构文本")
    add_common_input_args(p_validate)
    p_validate.set_defaults(func=cmd_validate)

    # preview
    p_preview = subparsers.add_parser("preview", help="预览将创建的结构")
    add_common_input_args(p_preview)
    p_preview.add_argument(
        "-o", "--output",
        default=".",
        help="输出目录，默认当前目录"
    )
    p_preview.add_argument(
        "--force",
        action="store_true",
        help="按覆盖模式预览"
    )
    p_preview.add_argument(
        "--init-md",
        action="store_true",
        help="为 Markdown 文件写默认标题"
    )
    p_preview.set_defaults(func=cmd_preview)

    # generate
    p_generate = subparsers.add_parser("generate", help="实际生成目录和文件")
    add_common_input_args(p_generate)
    p_generate.add_argument(
        "-o", "--output",
        default=".",
        help="输出目录，默认当前目录"
    )
    p_generate.add_argument(
        "--force",
        action="store_true",
        help="允许覆盖 Markdown 初始化写入；普通文件仅更新时间戳"
    )
    p_generate.add_argument(
        "--init-md",
        action="store_true",
        help="为 Markdown 文件写默认标题"
    )
    p_generate.set_defaults(func=cmd_generate)

    return parser

def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except ProjSeedError as e:
        eprint(f"[ERROR] {e}")
        return 1
    except KeyboardInterrupt:
        eprint("\n[ERROR] 已取消")
        return 130

if __name__ == "__main__":
    sys.exit(main())
