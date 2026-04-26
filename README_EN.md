[中文说明](./README.md)
# projseed

A zero-dependency, single-file, cross-platform CLI tool that generates project structures from tree-style text.

It is especially useful when you:

- generate project structures with AI / ChatGPT
- frequently create projects with many folders and files
- want to avoid creating files one by one manually
- need a simple and portable scaffolding tool

---

## Features

- Zero third-party dependencies
- Single-file deployment
- Cross-platform: Windows / macOS / Linux
- Generate directories and files from tree-style text
- Preview before creation
- Validate input structure
- Safe by default: do not overwrite existing files
- Auto-initialize Markdown files with titles
- Read input from file, stdin, or clipboard

---

## Example

Input tree:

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



Generate it with:

```bash
python projseed.py generate -i structure.txt
```

---

## Installation

No extra dependencies are required.

Just make sure you have Python 3.9+ installed:

```bash
python projseed.py --help
```

---

## Quick Start

### 1. Validate input

```bash
python projseed.py validate -i structure.txt
```

### 2. Preview output

```bash
python projseed.py preview -i structure.txt
```

### 3. Generate structure

```bash
python projseed.py generate -i structure.txt
```

### 4. Initialize Markdown files with titles

```bash
python projseed.py generate -i structure.txt --init-md
```

---

## Clipboard Input

If you already copied a tree structure, you can generate it directly from clipboard:

```bash
python projseed.py generate --clipboard
```

Or preview first:

```bash
python projseed.py preview --clipboard
```

---

## Commands

- `init` — initialize a sample template library
- `validate` — validate a tree structure
- `preview` — preview what will be created
- `generate` — create directories and files

---

## Example Template

See:

```text
examples/ctf_prompts.tree
```

You can test it with:

```bash
python projseed.py generate -i examples/ctf_prompts.tree --init-md
```

---

## Safety

`projseed` is designed to be safe by default:

- does not overwrite existing files unless explicitly requested
- rejects unsafe paths such as absolute paths and `..`
- supports preview before actual generation

Recommended workflow:

```bash
python projseed.py validate -i structure.txt
python projseed.py preview -i structure.txt
python projseed.py generate -i structure.txt
```

---

