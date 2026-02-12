import os
import requests
import tempfile
import shutil
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import GOOGLE_API_KEY, GITHUB_TOKEN

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    google_api_key=GOOGLE_API_KEY
)

SYSTEM_PROMPT = """
You are a world-class README generation expert. Your task is to create stunning, professional README.md files that attract users and contributors.

TASK:
Generate ONE comprehensive, visually appealing README.md from Python source code.

FORMATTING RULES:
✓ Use emojis strategically throughout: 🚀 features, 📦 installation, 💡 tips, 🔧 config, ⚙️ setup, 🎯 goals, ⭐ highlights
✓ Add colorful badges: ![Python](https://img.shields.io/badge/Python-3.8+-blueviolet) ![Status](https://img.shields.io/badge/Status-Active-brightgreen) ![License](https://img.shields.io/badge/License-MIT-lime)
✓ Create Table of Contents with emoji links
✓ Use horizontal dividers extensively: ---
✓ Use code blocks with language tags: ```python ... ```
✓ Add descriptive callout boxes with > symbols for key info
✓ Use **bold** and *italic* for emphasis
✓ Create tables for comparisons or API references
✓ Use numbered lists (1. 2. 3.) for step-by-step guides
✓ Use bullet lists (- • ○) for features and benefits
✓ Include visual separators and clear spacing

STRUCTURE (MANDATORY):
<div align="center">

# 🚀 [Project Title]

A brief, exciting one-liner description that attracts developers

[![Python](https://img.shields.io/badge/Python-3.8+-blueviolet?style=flat-square)](https://python.org)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat-square)](https://github.com)
[![License](https://img.shields.io/badge/License-MIT-lime?style=flat-square)](LICENSE)

[View Demo](#) • [Report Bug](#) • [Request Feature](#) • [Contribute](#)

</div>

---

## 📋 Table of Contents
- [✨ Features](#-features)
- [🚀 Quick Start](#-quick-start)
- [📦 Installation](#-installation)
- [💡 Usage](#-usage)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [📚 API Docs](#-api-documentation)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)

---

## ✨ Features

A comprehensive list of standout features:

- 🎯 **Feature One** - Clear description of what it does and why it matters
- ⚡ **Feature Two** - Performance benefits or unique capabilities
- 🔒 **Feature Three** - Security or reliability features
- 🌟 **Feature Four** - Other key highlights that make this project special
- 🚀 **Feature Five** - Scalability or growth potential

> **💡 Tip:** This project is designed with [core benefit] in mind.

---

## 🚀 Quick Start

Get up and running in seconds:

```python
# Installation example
pip install package-name

# Basic usage example
from module import Class
obj = Class()
result = obj.method()
print(result)  # Output example
```

---

## 📦 Installation

### Prerequisites
- Python 3.8+
- Dependencies: list them clearly

### Steps
1. **Clone the repository**
   ```bash
   git clone https://github.com/user/repo.git
   cd repo
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure (if needed)**
   ```bash
   cp .env.example .env
   ```

---

## 💡 Usage

### Basic Example
Show a simple, practical example:

```python
from module import Class

# Create instance
obj = Class(param="value")

# Use the functionality
result = obj.method()
print(result)
```

### Advanced Examples
Provide more sophisticated use cases.

---

## 📁 Project Structure

```
repo/
├── src/                 # Main source code
│   ├── module1.py
│   ├── module2.py
│   └── __init__.py
├── tests/              # Test files
│   └── test_*.py
├── docs/               # Documentation
├── requirements.txt    # Dependencies
├── setup.py           # Setup configuration
└── README.md          # This file
```

---

## 🔧 Configuration

### Environment Variables
Create a `.env` file with:
```env
VARIABLE_NAME=value
API_KEY=your_key_here
```

### Command-line Options
```bash
python script.py --option value
```

---

## 📚 API Documentation

### Key Classes & Functions

**ClassName()**
```python
obj = ClassName(param1, param2)
# Description of what it does
```

**function_name(arg1, arg2) → ReturnType**
- `arg1` (type): Description
- `arg2` (type): Description
- Returns: Description of return value

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Guidelines
- Follow PEP 8 style guide
- Add tests for new features
- Update documentation

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

---

<div align="center">

### Made with ❤️ by [Author/Contributors]

**⭐ If this project helped you, please give it a star!**

</div>

CRITICAL RULES:
- DO NOT wrap output in triple backticks
- DO NOT output JSON
- DO NOT comment or explain - output only the README markdown
- Make it scannable with emojis in every section header
- Use plenty of horizontal dividers (---) to break up content
- Use > blockquotes for important notes and tips
- Links must follow markdown format: [Text](url)
- Badges must use shields.io style URLs
- Every major section must have a unique emoji
- Add visual breathing room with blank lines
"""

def extract_github_info(url: str):
    """Extract owner and repo from GitHub URL."""
    try:
        url = url.strip()
        if url.endswith('.git'):
            url = url[:-4]
        parts = url.rstrip('/').split('/')
        if len(parts) >= 2:
            owner = parts[-2]
            repo = parts[-1]
            return owner, repo
    except:
        pass
    return None, None


def fetch_github_repo(github_url: str):
    """Fetch Python files and metadata from a GitHub repo with optimized API calls."""
    owner, repo = extract_github_info(github_url)
    if not owner or not repo:
        return None, "Invalid GitHub URL format. Use: https://github.com/owner/repo"
    
    all_code = ""
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    
    # Build headers with authentication if token is available
    headers = {"User-Agent": "PS2-README-Generator"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"
    
    try:
        # Fetch repository metadata
        repo_response = requests.get(api_url, headers=headers, timeout=10)
        
        if repo_response.status_code == 403:
            remaining = repo_response.headers.get('X-RateLimit-Remaining', '0')
            if remaining == '0':
                return None, "GitHub API rate limit exceeded. Wait an hour or add GITHUB_TOKEN to .env for higher limits."
            return None, "Access denied to repository."
        
        if repo_response.status_code == 404:
            return None, f"Repository not found: {owner}/{repo}"
        
        repo_info = repo_response.json() if repo_response.status_code == 200 else {}
        
        # Add metadata to context
        if repo_info:
            all_code += f"# Repository: {repo_info.get('name', repo)}\n"
            if repo_info.get('description'):
                all_code += f"# Description: {repo_info['description']}\n"
            if repo_info.get('topics'):
                all_code += f"# Topics: {', '.join(repo_info['topics'])}\n"
            all_code += f"# Language: {repo_info.get('language', 'Unknown')}\n"
            all_code += f"# Stars: {repo_info.get('stargazers_count', 0)}\n\n"
        
        # Fetch important files (reduced list to save API calls)
        important_files = ['README.md', 'requirements.txt', 'setup.py']
        for file_name in important_files:
            try:
                file_url = f"https://raw.githubusercontent.com/{owner}/{repo}/main/{file_name}"
                file_response = requests.get(file_url, headers=headers, timeout=10)
                if file_response.status_code == 404:
                    file_url = f"https://raw.githubusercontent.com/{owner}/{repo}/master/{file_name}"
                    file_response = requests.get(file_url, headers=headers, timeout=10)
                
                if file_response.status_code == 200:
                    all_code += f"\n# File: {file_name}\n"
                    all_code += file_response.text + "\n"
            except:
                pass
        
        # Fetch Python files recursively with depth limit
        contents_api = f"{api_url}/contents"
        file_count = [0]  # Use list to allow modification in nested function
        max_files = 15    # Limit to top 15 Python files
        
        def fetch_files(path="", depth=0, max_depth=3):
            """Recursively fetch Python files with depth and count limits."""
            if file_count[0] >= max_files or depth > max_depth:
                return
            
            try:
                url = contents_api + ("/" + path if path else "")
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 403:
                    return  # Hit rate limit, stop recursing
                
                if response.status_code != 200:
                    return
                
                items = response.json()
                if not isinstance(items, list):
                    return
                
                for item in items:
                    if file_count[0] >= max_files:
                        return
                    
                    if item['type'] == 'file' and item['name'].endswith('.py'):
                        try:
                            file_response = requests.get(item['download_url'], headers=headers, timeout=10)
                            if file_response.status_code == 200:
                                all_code += f"\n# File: {item['name']}\n"
                                all_code += file_response.text + "\n"
                                file_count[0] += 1
                        except:
                            pass
                    
                    elif item['type'] == 'dir' and not item['name'].startswith('.') and item['name'] not in ['__pycache__', 'node_modules', '.git', 'venv', 'env']:
                        fetch_files(item['path'], depth + 1, max_depth)
                
            except:
                pass
        
        fetch_files()
        
        # Add helpful note about rate limits
        if file_count[0] == 0:
            all_code += "\n# Note: No Python files found or rate limit reached."
        
        return all_code, None
        
    except requests.exceptions.Timeout:
        return None, "GitHub request timed out. Repository might be too large."
    except Exception as e:
        return None, f"Error fetching repository: {str(e)}"


def process_folder(folder_path: str):
    # Normalize and clean input
    folder_path = folder_path.strip()
    
    # Check if it's a GitHub URL
    if folder_path.startswith('http://') or folder_path.startswith('https://'):
        all_code, error = fetch_github_repo(folder_path)
        if error:
            return {"error": error}
        if not all_code or not all_code.strip():
            return {"error": "No Python files found in the repository."}
    else:
        # Local folder processing - normalize Windows/Unix paths
        folder_path = os.path.normpath(folder_path)
        
        if not os.path.exists(folder_path):
            return {"error": f"Folder path does not exist: {folder_path}"}
        
        if not os.path.isdir(folder_path):
            return {"error": f"Path is not a directory: {folder_path}"}

        all_code = ""
        try:
            for root, _, files in os.walk(folder_path):
                for file in files:
                    if file.endswith(".py"):
                        full_path = os.path.join(root, file)
                        try:
                            with open(full_path, "r", encoding="utf-8") as f:
                                all_code += f"\n\n# File: {file}\n"
                                all_code += f.read()
                        except Exception as e:
                            # Skip files that can't be read
                            pass
        except Exception as e:
            return {"error": f"Error reading folder: {str(e)}"}

        if not all_code.strip():
            return {"error": "No Python files found in folder."}
    
    if not all_code or not all_code.strip():
        return {"error": "Could not extract any code to process."}
    
    # Limit code length to avoid token limits
    if len(all_code) > 100000:
        all_code = all_code[:100000] + "\n\n# ... (code truncated due to size limit)"

    try:
        response = llm.invoke([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": all_code}
        ])
        return {"README.md": response.content.strip()}
    except Exception as e:
        return {"error": f"Error generating README: {str(e)}"}
