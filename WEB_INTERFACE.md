# Web Interface Guide

## Access via Chrome

The PDF Translation Agent now has a web interface that runs on your local machine and is accessible via Chrome!

### 🚀 Quick Start

#### macOS/Linux:

```bash
cd pdf_translator
chmod +x start_web.sh
./start_web.sh
```

#### Windows:

```bash
cd pdf_translator
start_web.bat
```

Then open your browser and go to: **http://localhost:5000**

---

## 📖 Web Interface Features

### Upload Section
- 📤 Click to upload or drag & drop PDF files
- Max file size: 100MB
- Supports: PDF files only

### Output Format Selection
- **Text (.txt)** - Plain text with formatted sections
- **PDF (.pdf)** - Styled PDF output with original layout

### Translation Process
1. Select a PDF file
2. Choose output format (TXT or PDF)
3. Click "Translate to Korean"
4. Monitor progress in real-time
5. Download completed translation

### Progress Tracking
- Visual progress bar (0-100%)
- Live translation statistics:
  - Blocks parsed
  - Blocks translated
  - Translation errors

### Download
- Download button appears when translation completes
- Automatically named with original filename

---

## 🔧 Backend API

The web server provides REST API endpoints for advanced use:

### API Endpoints

#### GET `/api/health`
Check server status and API configuration.

```bash
curl http://localhost:5000/api/health
```

Response:
```json
{
  "status": "ok",
  "api_configured": true,
  "model": "claude-sonnet-4-20250514"
}
```

#### POST `/api/upload`
Upload PDF and start translation.

```bash
curl -X POST -F "file=@paper.pdf" -F "format=txt" \
  http://localhost:5000/api/upload
```

Response:
```json
{
  "job_id": "20260301_120530_paper",
  "filename": "paper.pdf",
  "status": "processing"
}
```

#### GET `/api/status/<job_id>`
Get translation job status.

```bash
curl http://localhost:5000/api/status/20260301_120530_paper
```

Response:
```json
{
  "status": "processing",
  "progress": 45,
  "blocks_translated": 23,
  "blocks_parsed": 50
}
```

#### GET `/api/download/<job_id>`
Download completed translation.

```bash
curl http://localhost:5000/api/download/20260301_120530_paper \
  -o translated.txt
```

---

## 🎨 Web Interface Details

### Layout
- **Responsive design** - Works on desktop, tablet, mobile
- **Dark gradient background** - Modern purple gradient
- **Clean white card** - Central content area
- **Drag & drop zone** - Visual upload area

### Status Indicators
- 🔄 **Processing** - Translation in progress
- ✅ **Completed** - Translation successful
- ✗ **Error** - Translation failed

### Configuration Display
Shows current configuration:
- Model being used
- Server health status
- API availability

---

## 💾 File Organization

Web uploads and outputs:
```
pdf_translator/
├── uploads/              # Uploaded PDF files (temporary)
├── output/              # Translated files (ready for download)
├── templates/
│   └── index.html      # Web interface
└── web_server.py       # Flask web server
```

---

## 🔒 Security & Performance

### File Handling
- Files validated before processing
- Temporary files cleaned up after translation
- 100MB file size limit

### Performance
- Multi-threaded translation (doesn't block UI)
- Real-time progress updates
- Efficient polling (1-second intervals)

### Resource Management
- Uploads cleaned up automatically
- Job history kept in memory
- Outputs stored for 24 hours

---

## 🐛 Troubleshooting

### "Connection refused"
Make sure the web server is running:
```bash
python web_server.py
```

### "File too large"
Maximum file size is 100MB. Split larger PDFs.

### "API key not configured"
Add to `.env`:
```env
ANTHROPIC_API_KEY=sk-ant-v0-your-key
```

### "Translation timeout"
Large papers (50+ pages) may take 10-15 minutes. The interface updates every second.

### "Download failed"
Try downloading again. If persistent, check the `output/` folder directly.

---

## 🌐 Network Access

### Local Only (Default)
By default, web server only accepts local connections:
- ✓ http://localhost:5000
- ✓ http://127.0.0.1:5000

### Enable Network Access (Optional)
To allow access from other machines:

Edit `web_server.py`:
```python
app.run(
    host='0.0.0.0',  # Allow external connections
    port=5000
)
```

Then access from other machine:
```
http://your-machine-ip:5000
```

**⚠️ Warning:** Only do this on trusted networks!

---

## 📊 Monitoring

### Check Logs
Web server logs are printed to terminal:
```
INFO:     Application startup complete [uvicorn]
INFO:     Started server process [12345]
Translation started for job: 20260301_120530_paper
Translation completed: 20260301_120530_paper
```

### Enable Debug Mode
Edit `web_server.py`:
```python
if __name__ == '__main__':
    app.run(debug=True)  # Enable debug mode
```

---

## Advanced Usage

### JavaScript Integration
```javascript
// Upload and track translation
const formData = new FormData();
formData.append('file', pdfFile);
formData.append('format', 'txt');

fetch('/api/upload', { method: 'POST', body: formData })
  .then(r => r.json())
  .then(data => console.log('Job ID:', data.job_id));
```

### Command-Line Curl
```bash
# Upload and get job ID
JOB_ID=$(curl -X POST -F "file=@paper.pdf" -F "format=txt" \
  http://localhost:5000/api/upload | jq -r '.job_id')

# Wait for completion
while true; do
  STATUS=$(curl http://localhost:5000/api/status/$JOB_ID | jq -r '.status')
  echo "Status: $STATUS"
  [ "$STATUS" = "completed" ] && break
  sleep 2
done

# Download
curl http://localhost:5000/api/download/$JOB_ID -o translated.txt
```

---

## 🔄 Comparison: CLI vs Web

| Feature | CLI | Web |
|---------|-----|-----|
| **Interface** | Terminal | Browser |
| **File upload** | Command argument | Drag & drop |
| **Progress** | Static log | Live bar |
| **Output** | File saved directly | Download button |
| **Automation** | Easy scripting | API integration |
| **Multiple files** | Run separately | Queue parallel |
| **User-friendly** | Technical | Visual |

---

## 📝 Next Steps

1. Start web server: `./start_web.sh` (or `start_web.bat` on Windows)
2. Open browser: http://localhost:5000
3. Upload a PDF and translate!
4. Download your Korean translation
5. Customize glossary in `config/glossary.json`

---

**Web Interface v1.0**  
Generated: March 2026
