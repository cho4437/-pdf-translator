# 🌐 Access PDF Translator via Chrome

## ⚡ 3 Steps to Chrome Access

### Step 1: Install Web Dependencies

```bash
cd pdf_translator
pip install flask flask-cors
```

### Step 2: Start Web Server

**macOS/Linux:**
```bash
chmod +x start_web.sh
./start_web.sh
```

**Windows:**
```bash
start_web.bat
```

You'll see:
```
✓ Setup complete!

Starting web server...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📖 Web Interface: http://localhost:5000

Press Ctrl+C to stop
```

### Step 3: Open Chrome

1. Open Chrome (or any browser)
2. Go to: **http://localhost:5000**
3. You'll see the PDF Translator interface!

---

## ✨ What You Get

```
┌─────────────────────────────────────────┐
│         PDF Research Paper Translator    │
│                                         │
│  📑 Click to upload PDF or drag & drop  │
│     Maximum file size: 100MB            │
│                                         │
│  Output Format:                         │
│  ◉ Text (.txt)  ○ PDF (.pdf)           │
│                                         │
│  [Translate to Korean]                  │
│                                         │
│  🔄 Processing: 45%                     │
│  ████████░░░░░░░░░░░                   │
│                                         │
│  ✅ Translation completed successfully! │
│  [⬇️ Download Translation]              │
└─────────────────────────────────────────┘
```

---

## 🎯 Usage

1. **Upload** - Click the box or drag & drop a PDF
2. **Choose format** - Text or PDF output
3. **Translate** - Click button
4. **Monitor** - Real-time progress bar
5. **Download** - When complete!

---

## 🔧 Features

✅ Drag & drop upload  
✅ Real-time progress tracking  
✅ Choose output format (TXT or PDF)  
✅ Shows translation statistics  
✅ Download when complete  
✅ Error handling  
✅ Responsive design (works on mobile too!)  

---

## 📍 Access Points

- **Local only (default):** http://localhost:5000
- **From same network:** http://your-machine-ip:5000
- **Local machine aliases:** http://127.0.0.1:5000

---

## ⚙️ Configuration Before Starting

Make sure your `.env` is set up:

```bash
# Copy template
cp .env.example .env

# Edit .env and add your API key
ANTHROPIC_API_KEY=sk-ant-v0-your-actual-key
```

Without this, the server will warn you but still start.

---

## 🛑 Stop Server

Press **Ctrl+C** in terminal to stop:
```
^C
Shutting down web server...
```

---

## 📊 Background Process

The web server handles:
- ✓ PDF upload validation
- ✓ Background translation (doesn't freeze UI)
- ✓ Real-time progress updates
- ✓ File download management
- ✓ Automatic cleanup

---

## 🐛 Quick Fixes

| Issue | Solution |
|-------|----------|
| "Cannot reach localhost" | Make sure web server is running |
| "File too large" | Max 100MB, split if needed |
| "API key error" | Add key to `.env` file |
| "Translation stuck" | Normal for large papers (5-15 min) |

---

## 🎓 Learning Path

1. **First time?** - Try the simple web interface
2. **Need automation?** - Use REST API endpoints
3. **Want CLI?** - Still available: `python cli.py translate ...`
4. **Need Python SDK?** - Import from `src.orchestrator`

---

## 📚 Full Documentation

- **[WEB_INTERFACE.md](WEB_INTERFACE.md)** - Complete web interface guide
- **[README.md](README.md)** - Full feature reference
- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute setup
- **[API_REFERENCE.md](API_REFERENCE.md)** - Technical docs

---

**That's it! Open Chrome and translate your first PDF in seconds! 🚀**
