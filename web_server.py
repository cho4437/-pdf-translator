"""
Flask web server for PDF Translation Agent
Provides Chrome-accessible web interface for PDF translation
"""

from flask import Flask, render_template, request, send_file, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from pathlib import Path
import threading
import json
from datetime import datetime
from loguru import logger
from src.orchestrator import TranslationAgentOrchestrator
from src.utils import validate_pdf
from config.settings import settings


# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = Path("uploads")
OUTPUT_FOLDER = Path("output")
ALLOWED_EXTENSIONS = {'pdf'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

UPLOAD_FOLDER.mkdir(exist_ok=True)
OUTPUT_FOLDER.mkdir(exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Translation jobs tracking
translation_jobs = {}


def allowed_file(filename):
    """Check if file has allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve main page."""
    return render_template('index.html')


@app.route('/api/config')
def get_config():
    """Get system configuration."""
    return jsonify({
        "model": settings.TRANSLATION_MODEL,
        "max_pages": settings.PDF_MAX_PAGES,
        "temperature": settings.TRANSLATION_TEMPERATURE,
        "output_formats": ["txt", "pdf"]
    })


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle PDF upload and start translation."""
    try:
        # Check if file present
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "Only PDF files allowed"}), 400
        
        # Get output format
        output_format = request.form.get('format', 'txt')
        if output_format not in ['txt', 'pdf']:
            return jsonify({"error": "Invalid output format"}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
        safe_filename = timestamp + filename
        filepath = app.config['UPLOAD_FOLDER'] / safe_filename
        
        file.save(filepath)
        logger.info(f"File uploaded: {safe_filename}")
        
        # Validate PDF
        if not validate_pdf(str(filepath)):
            return jsonify({"error": "Invalid or corrupted PDF file"}), 400
        
        # Create job ID
        job_id = Path(safe_filename).stem
        
        # Store job info
        translation_jobs[job_id] = {
            "status": "processing",
            "filename": filename,
            "safe_filename": safe_filename,
            "output_format": output_format,
            "created_at": datetime.now().isoformat(),
            "progress": 0,
            "error": None,
            "output_file": None
        }
        
        # Start translation in background thread
        thread = threading.Thread(
            target=_translate_pdf,
            args=(job_id, str(filepath), output_format)
        )
        thread.daemon = True
        thread.start()
        
        logger.info(f"Translation started for job: {job_id}")
        
        return jsonify({
            "job_id": job_id,
            "filename": filename,
            "status": "processing"
        }), 202
        
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return jsonify({"error": str(e)}), 500


def _translate_pdf(job_id: str, filepath: str, output_format: str):
    """Background translation worker."""
    try:
        logger.info(f"Starting translation: {job_id}")
        
        orchestrator = TranslationAgentOrchestrator(output_dir=str(OUTPUT_FOLDER))
        result = orchestrator.run(filepath, output_format=output_format)
        
        if result['success']:
            # Extract output filename
            output_file = Path(result['output_file'])
            
            translation_jobs[job_id].update({
                "status": "completed",
                "output_file": output_file.name,
                "progress": 100,
                "stats": result['stats'],
                "completed_at": datetime.now().isoformat()
            })
            logger.info(f"Translation completed: {job_id}")
        else:
            translation_jobs[job_id].update({
                "status": "failed",
                "error": result.get('error', 'Unknown error'),
                "progress": 0
            })
            logger.error(f"Translation failed: {job_id} - {result.get('error')}")
            
    except Exception as e:
        logger.error(f"Translation error for {job_id}: {e}")
        translation_jobs[job_id].update({
            "status": "failed",
            "error": str(e),
            "progress": 0
        })


@app.route('/api/status/<job_id>')
def get_status(job_id):
    """Get translation job status."""
    if job_id not in translation_jobs:
        return jsonify({"error": "Job not found"}), 404
    
    job = translation_jobs[job_id]
    return jsonify(job)


@app.route('/api/download/<job_id>')
def download_file(job_id):
    """Download translated file."""
    if job_id not in translation_jobs:
        return jsonify({"error": "Job not found"}), 404
    
    job = translation_jobs[job_id]
    
    if job['status'] != 'completed':
        return jsonify({"error": "Translation not completed"}), 400
    
    output_file = OUTPUT_FOLDER / job['output_file']
    
    if not output_file.exists():
        return jsonify({"error": "Output file not found"}), 404
    
    logger.info(f"Downloading: {job['output_file']}")
    return send_file(
        output_file,
        as_attachment=True,
        download_name=job['output_file'],
        mimetype='application/octet-stream'
    )


@app.route('/api/health')
def health():
    """Health check endpoint."""
    has_api_key = bool(settings.ANTHROPIC_API_KEY)
    return jsonify({
        "status": "ok",
        "api_configured": has_api_key,
        "model": settings.TRANSLATION_MODEL
    })


@app.errorhandler(413)
def too_large(e):
    """Handle file too large error."""
    return jsonify({"error": f"File too large. Max size: 100MB"}), 413


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {e}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    import sys
    
    # Allow port override via command line: python web_server.py 8000
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    
    logger.info("Starting PDF Translation Agent Web Interface")
    logger.info(f"Access at: http://localhost:{port}")
    logger.info(f"Using model: {settings.TRANSLATION_MODEL}")
    
    app.run(
        host='127.0.0.1',
        port=port,
        debug=False,
        threaded=True
    )
