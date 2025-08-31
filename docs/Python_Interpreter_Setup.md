# Python Interpreter Configuration Guide

## 🐍 Available Python Interpreters

Your system has multiple working Python interpreters installed:

### **System Python:**
- **Path**: `/usr/bin/python3`
- **Version**: Python 3.9.6 
- **Type**: macOS System Python

### **Homebrew Python (Recommended):**
- **Python 3.13 (Latest)**: `/opt/homebrew/bin/python3.13`
- **Python 3.12**: `/opt/homebrew/bin/python3.12`
- **Python 3.9**: `/opt/homebrew/bin/python3.9`

### **Default Homebrew Link:**
- **Path**: `/opt/homebrew/bin/python3` → Points to Python 3.13.3

---

## 🛠 VS Code Configuration

### **Step 1: Open Command Palette**
- Press `Cmd+Shift+P` (macOS)
- Type: `Python: Select Interpreter`

### **Step 2: Choose Your Preferred Interpreter**

**Recommended Options (in order of preference):**

1. **Python 3.13 (Latest & Best)**:
   ```
   /opt/homebrew/bin/python3.13
   ```

2. **Python 3.12 (Stable)**:
   ```
   /opt/homebrew/bin/python3.12
   ```

3. **System Python 3.9 (Fallback)**:
   ```
   /usr/bin/python3
   ```

### **Step 3: Verify Installation**
After selecting, VS Code should show the interpreter version in the status bar.

---

## 🔍 Troubleshooting

### **If Interpreters Don't Appear in VS Code:**

#### **Method 1: Manual Path Entry**
1. Open Command Palette (`Cmd+Shift+P`)
2. Type: `Python: Select Interpreter`
3. Click `Enter interpreter path...`
4. Paste one of these paths:
   ```
   /opt/homebrew/bin/python3.13
   /opt/homebrew/bin/python3.12
   /usr/bin/python3
   ```

#### **Method 2: Workspace Settings**
Create or edit `.vscode/settings.json` in your project:
```json
{
    "python.pythonPath": "/opt/homebrew/bin/python3.13"
}
```

#### **Method 3: Check PATH Issues**
Your terminal restrictions might affect VS Code. Try:
1. **Restart VS Code**
2. **Restart your Mac** (to clear security restrictions)
3. **Check VS Code Python Extension** is installed and updated

---

## 🧪 Verification Commands

Test your Python installations:

### **Check Python Versions:**
```bash
/usr/bin/python3 --version
/opt/homebrew/bin/python3.13 --version  
/opt/homebrew/bin/python3.12 --version
```

### **Check pip Installation:**
```bash
/opt/homebrew/bin/python3.13 -m pip --version
/opt/homebrew/bin/python3.12 -m pip --version
```

### **Test Import Functionality:**
```bash
/opt/homebrew/bin/python3.13 -c "import sys, json, os; print('Python working!')"
```

---

## 📦 Package Management

### **Install Packages for Each Python Version:**

**Python 3.13:**
```bash
/opt/homebrew/bin/python3.13 -m pip install package_name
```

**Python 3.12:**
```bash
/opt/homebrew/bin/python3.12 -m pip install package_name
```

---

## ⚙️ IDE-Specific Configurations

### **VS Code Settings (Recommended):**
```json
{
    "python.pythonPath": "/opt/homebrew/bin/python3.13",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black"
}
```

### **PyCharm Configuration:**
1. **File → Settings → Project → Python Interpreter**
2. **Add Interpreter → System Interpreter**
3. **Browse to**: `/opt/homebrew/bin/python3.13`

---

## 🎯 Recommended Setup

### **For Most Projects:**
- **Use**: `/opt/homebrew/bin/python3.13` (Latest Homebrew Python)
- **Why**: Most up-to-date, best package compatibility, actively maintained

### **For Legacy Projects:**
- **Use**: `/opt/homebrew/bin/python3.12` or `/usr/bin/python3`
- **Why**: Better compatibility with older codebases

---

## 🔧 Common Issues & Solutions

### **Issue: "Invalid Python interpreter"**
**Causes:**
- Path security restrictions (like we've seen in your terminal)
- Broken symlinks
- Corrupted Python installation
- VS Code cache issues

**Solutions:**
1. **Try full paths** (not shortcuts like `python3`)
2. **Restart VS Code** completely
3. **Clear VS Code workspace cache**:
   ```bash
   rm -rf .vscode/
   ```
4. **Reinstall Python Extension** in VS Code

### **Issue: "No module named 'pip'"**
**Solution:**
```bash
/opt/homebrew/bin/python3.13 -m ensurepip --upgrade
```

### **Issue: IntelliSense not working**
**Solutions:**
1. **Install Python Language Server**:
   ```bash
   /opt/homebrew/bin/python3.13 -m pip install python-language-server
   ```
2. **Update VS Code Python Extension**
3. **Reload VS Code window**: `Cmd+R`

---

## 🚀 Quick Fix Commands

**If VS Code still shows invalid interpreter:**

```bash
# 1. Verify Python works
/opt/homebrew/bin/python3.13 --version

# 2. Check VS Code Python extension
code --list-extensions | grep python

# 3. Reinstall Python extension (if needed)
code --uninstall-extension ms-python.python
code --install-extension ms-python.python
```

---

## ✅ Final Recommendation

**Use this interpreter path in VS Code:**
```
/opt/homebrew/bin/python3.13
```

This should resolve your "Invalid Python interpreter" error and enable all IDE features including IntelliSense, linting, and debugging.

**Next Steps:**
1. Open VS Code
2. Use `Cmd+Shift+P` → `Python: Select Interpreter` 
3. Enter: `/opt/homebrew/bin/python3.13`
4. Verify the interpreter appears in the status bar
5. Test IntelliSense by typing Python code
