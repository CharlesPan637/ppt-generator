# 🪟 Setting Up on Windows 11 with WSL

## Complete Guide to Run the AI Agent on Your Local Machine

This guide will help you transfer and run the PPT Generator on your Windows 11 laptop with WSL.

---

## 📋 Prerequisites Check

Before starting, ensure you have:
- ✅ Windows 11 with WSL installed
- ✅ Ubuntu (or another Linux distro) running in WSL
- ✅ OpenAI API key (get from https://platform.openai.com/api-keys)
- ✅ Your Word document ready

---

## 🚀 Method 1: Download as ZIP (Easiest for Beginners)

### Step 1: Create Archive on Remote Server

On the **remote server** (where you are now):

```bash
cd /root
tar -czf ppt-generator.tar.gz ppt-generator/
ls -lh ppt-generator.tar.gz  # Check file size
```

### Step 2: Download to Your Windows Machine

**Option A: Using SCP (if you have SSH access)**
```bash
# On your Windows machine, open PowerShell or WSL terminal
scp your-username@your-server-ip:/root/ppt-generator.tar.gz ~/Downloads/
```

**Option B: Using SFTP Client (User-Friendly)**
1. Download WinSCP (free): https://winscp.net/
2. Connect to your server
3. Navigate to `/root/`
4. Download `ppt-generator.tar.gz` to your Downloads folder

**Option C: Using VS Code Remote (if you use VS Code)**
1. Install "Remote - SSH" extension in VS Code
2. Connect to your server
3. Right-click `ppt-generator` folder → Download

### Step 3: Extract in WSL

Open WSL terminal in Windows and run:

```bash
# Navigate to where you downloaded the file
cd /mnt/c/Users/YourUsername/Downloads/  # Adjust to your username

# Extract the archive
tar -xzf ppt-generator.tar.gz

# Move to a better location (optional but recommended)
mv ppt-generator ~/
cd ~/ppt-generator

# Verify files are there
ls -la
```

---

## 🚀 Method 2: Using Git (Recommended for Developers)

### Step 1: Initialize Git on Remote Server

On the **remote server**:

```bash
cd /root/ppt-generator

# Initialize git if not already done
git init

# Create .gitignore to exclude unnecessary files
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.pyc
.venv/
venv/
*.egg-info/
.pytest_cache/

# Environment
.env
*.log

# Data (uploaded files - don't commit user data)
backend/data/uploads/*
backend/data/outputs/*
backend/data/temp/*
!backend/data/uploads/.gitkeep
!backend/data/outputs/.gitkeep
!backend/data/temp/.gitkeep

# Frontend
frontend/node_modules/
frontend/dist/
frontend/.env

# IDE
.vscode/
.idea/
*.swp
.DS_Store
EOF

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit - AI PowerPoint Generator"
```

### Step 2: Push to GitHub (Private Repository)

On the **remote server**:

```bash
# If you don't have GitHub CLI, use the website method below
# Otherwise:
gh repo create ppt-generator --private --source=. --remote=origin --push
```

**OR using GitHub website:**

1. Go to https://github.com/new
2. Create a new **PRIVATE** repository named `ppt-generator`
3. Don't initialize with README (you already have files)
4. Follow the "push an existing repository" commands shown:

```bash
git remote add origin https://github.com/YOUR_USERNAME/ppt-generator.git
git branch -M main
git push -u origin main
```

### Step 3: Clone on Your Windows Machine

Open WSL terminal on your **Windows machine**:

```bash
# Navigate to where you want the project
cd ~

# Clone your repository
git clone https://github.com/YOUR_USERNAME/ppt-generator.git

# Enter the directory
cd ppt-generator

# Verify files
ls -la
```

---

## ⚙️ Setting Up on Your Windows/WSL Machine

### Step 1: Install Python (if not installed)

```bash
# Check Python version
python3 --version

# If not installed or version < 3.12:
sudo apt update
sudo apt install python3.12 python3.12-venv python3-pip -y
```

### Step 2: Install Node.js (if not installed)

```bash
# Check Node version
node --version

# If not installed or version < 18:
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Verify
node --version  # Should be v20.x
npm --version   # Should be 10.x
```

### Step 3: Install uv (Python package manager)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH (add this line to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.local/bin:$PATH"

# Reload shell
source ~/.bashrc  # or source ~/.zshrc

# Verify
uv --version
```

### Step 4: Set Up Backend

```bash
cd ~/ppt-generator/backend

# Create virtual environment
uv venv

# Activate it
source .venv/bin/activate

# Install dependencies
uv pip install -r requirements.txt

# Create .env file with your API key
cat > .env << 'EOF'
# Your OpenAI API Key (REQUIRED - replace with your actual key)
OPENAI_API_KEY=sk-proj-your-actual-key-here

# Model Configuration
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_MODEL_FAST=gpt-3.5-turbo

# Upload Configuration
MAX_UPLOAD_SIZE_MB=10
MAX_SLIDES_PER_PRESENTATION=50

# Server Configuration
BACKEND_PORT=8000
FRONTEND_URL=http://localhost:5173
EOF

# IMPORTANT: Edit the .env file to add your real API key
nano .env
# Replace "sk-proj-your-actual-key-here" with your actual OpenAI API key
# Save: Ctrl+O, Enter, Ctrl+X
```

### Step 5: Set Up Frontend

Open a **new terminal** (keep backend terminal open):

```bash
cd ~/ppt-generator/frontend

# Install dependencies
npm install

# Create .env file
cat > .env << 'EOF'
VITE_API_URL=http://localhost:8000
EOF
```

---

## 🎯 Running the Application

### Terminal 1: Start Backend

```bash
cd ~/ppt-generator/backend
source .venv/bin/activate
python app.py
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Terminal 2: Start Frontend

```bash
cd ~/ppt-generator/frontend
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

### Access the Application

Open your browser (on Windows) and go to:
```
http://localhost:5173
```

🎉 You should see the AI PowerPoint Generator interface!

---

## 📄 Using Your Word Document

### Option 1: Direct Upload Through Web Interface

1. Open http://localhost:5173 in browser
2. Click "Select File"
3. Navigate to your Word document (you can access Windows files from WSL)
4. Select your document and upload
5. Watch the AI process it!

### Option 2: Copy Document to WSL

If your document is on Windows at `C:\Users\YourName\Documents\report.docx`:

```bash
# From WSL, copy it to a convenient location
cp /mnt/c/Users/YourName/Documents/report.docx ~/ppt-generator/my-document.docx

# Then upload through web interface
```

### Option 3: Test with Sample Document

The project includes a sample document:

```bash
ls ~/ppt-generator/sample_document.docx
```

Use this to test first before using your own document!

---

## 🔧 Accessing Windows Files from WSL

Your Windows drives are mounted under `/mnt/`:

```bash
# C: drive
ls /mnt/c/Users/YourName/Documents/

# D: drive (if you have one)
ls /mnt/d/

# Copy a file from Windows to WSL
cp /mnt/c/Users/YourName/Documents/my-file.docx ~/
```

---

## 🌐 Accessing from Windows Browser

### Option 1: Use localhost (Easiest)
```
http://localhost:5173
```
This works because WSL2 automatically forwards ports to Windows.

### Option 2: Use WSL IP (if localhost doesn't work)

Find WSL IP:
```bash
ip addr show eth0 | grep "inet " | awk '{print $2}' | cut -d/ -f1
```

Example output: `172.18.240.10`

Then access:
```
http://172.18.240.10:5173
```

---

## 🐛 Troubleshooting

### Issue 1: "Port 8000 already in use"

```bash
# Find what's using the port
lsof -ti:8000

# Kill it
lsof -ti:8000 | xargs kill -9

# Restart backend
cd ~/ppt-generator/backend
source .venv/bin/activate
python app.py
```

### Issue 2: "Cannot connect to backend"

Check if backend is running:
```bash
curl http://localhost:8000/api/health
```

Should return:
```json
{"status":"healthy","version":"1.0.0","timestamp":"..."}
```

If not, check backend logs:
```bash
# In the backend terminal, you'll see error messages
```

### Issue 3: "Module not found" errors

```bash
cd ~/ppt-generator/backend
source .venv/bin/activate
uv pip install -r requirements.txt
```

### Issue 4: Frontend won't start

```bash
cd ~/ppt-generator/frontend

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Try again
npm run dev
```

### Issue 5: "OPENAI_API_KEY not found"

```bash
# Make sure you edited the .env file
cat ~/ppt-generator/backend/.env

# You should see your actual API key, not the placeholder
# If you see "sk-proj-your-actual-key-here", you need to replace it:
nano ~/ppt-generator/backend/.env
# Edit the key, save with Ctrl+O, Enter, Ctrl+X

# Restart backend
```

### Issue 6: Can't access from Windows browser

**Check Windows Firewall:**
1. Open Windows Security
2. Go to Firewall & network protection
3. Allow an app through firewall
4. Make sure WSL and Node.js are allowed

**Alternative: Use WSL IP address directly**
```bash
# In WSL, get your IP
hostname -I
```
Use that IP: `http://172.x.x.x:5173`

---

## 📱 Using VS Code for Easier Development

### Install VS Code Extensions

1. **Remote - WSL** - Edit files in WSL from VS Code on Windows
2. **Python** - Python language support
3. **ESLint** - JavaScript/TypeScript linting
4. **Tailwind CSS IntelliSense** - Autocomplete for Tailwind

### Open Project in VS Code

```bash
# From WSL terminal
cd ~/ppt-generator
code .
```

This opens VS Code on Windows with your WSL project!

---

## 🔄 Keeping Code Updated

If you make changes on the remote server and want to update locally:

### Using Git:
```bash
# On remote server - commit and push changes
git add .
git commit -m "Description of changes"
git push

# On local machine - pull updates
cd ~/ppt-generator
git pull
```

### Using SCP (manual file copy):
```bash
# Copy specific file from server
scp user@server:/root/ppt-generator/backend/app.py ~/ppt-generator/backend/app.py
```

---

## 💾 Backing Up Your Generated Presentations

Generated PPT files are saved in:
```bash
~/ppt-generator/backend/data/outputs/
```

Copy them to Windows:
```bash
# Copy to Windows Downloads folder
cp ~/ppt-generator/backend/data/outputs/*.pptx /mnt/c/Users/YourName/Downloads/
```

---

## 🎓 Quick Start Checklist

- [ ] Transfer code to local machine (Method 1 or 2)
- [ ] Install Python 3.12+ in WSL
- [ ] Install Node.js 18+ in WSL
- [ ] Install uv package manager
- [ ] Set up backend (venv + dependencies)
- [ ] Set up frontend (npm install)
- [ ] Add OpenAI API key to backend/.env
- [ ] Start backend (Terminal 1)
- [ ] Start frontend (Terminal 2)
- [ ] Open http://localhost:5173 in Windows browser
- [ ] Upload your Word document
- [ ] Generate presentation!

---

## 🌟 Pro Tips

### 1. Create Desktop Shortcuts (Windows)

Create a batch file `start-ppt-generator.bat`:
```batch
@echo off
wsl -d Ubuntu -e bash -c "cd ~/ppt-generator/backend && source .venv/bin/activate && python app.py" &
wsl -d Ubuntu -e bash -c "cd ~/ppt-generator/frontend && npm run dev" &
start http://localhost:5173
```

Double-click this file to start everything!

### 2. Access Files from Windows Explorer

In Windows Explorer address bar, type:
```
\\wsl$\Ubuntu\home\YourUsername\ppt-generator
```

You can now drag-and-drop files directly!

### 3. Create Alias for Quick Start

Add to `~/.bashrc`:
```bash
alias ppt-start='cd ~/ppt-generator/backend && source .venv/bin/activate && python app.py &; cd ~/ppt-generator/frontend && npm run dev'
```

Then just type: `ppt-start`

### 4. View Logs in Real-Time

```bash
# Backend logs
tail -f /tmp/backend.log

# Or run backend without background mode to see logs directly
cd ~/ppt-generator/backend
source .venv/bin/activate
python app.py
```

---

## 📚 Additional Resources

- **WSL Documentation**: https://docs.microsoft.com/en-us/windows/wsl/
- **WSL File Access**: https://docs.microsoft.com/en-us/windows/wsl/filesystems
- **OpenAI API**: https://platform.openai.com/docs

---

## ✅ Verification Steps

After setup, verify everything works:

```bash
# 1. Check backend health
curl http://localhost:8000/api/health

# 2. Check frontend is accessible
curl http://localhost:5173

# 3. List sample document
ls ~/ppt-generator/sample_document.docx

# 4. Try uploading via API (optional)
curl -X POST http://localhost:8000/api/documents/upload \
  -F "file=@/root/ppt-generator/sample_document.docx"
```

All should return successful responses!

---

## 🎉 Success!

You now have the AI PowerPoint Generator running locally on your Windows 11 machine!

**Next Steps:**
1. Upload your Word document
2. Review the AI analysis
3. Discuss and refine the plan
4. Generate your presentation
5. Download and use it!

**Questions?**
- Check the LEARNING_GUIDE.md for understanding the code
- Check troubleshooting section above
- Review the logs for error messages

Happy generating! 🚀
