#!/usr/bin/env python3
"""
PDF Web Spirit - Mobile-Friendly Web Interface
Runs PDFSpirit through a web browser on any device
"""

import os
import sys
from pathlib import Path
from flask import Flask, render_template_string, request, send_file, redirect, url_for, flash
import tempfile
import zipfile
from werkzeug.utils import secure_filename

try:
    from PyPDF2 import PdfReader, PdfWriter
except ImportError:
    print("PyPDF2 not found. Installing...")
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "PyPDF2", "Flask"], check=True)
    from PyPDF2 import PdfReader, PdfWriter

app = Flask(__name__)
app.secret_key = 'pdfspirit_mobile_key'

class PDFWebSpirit:
    def __init__(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.input_dir = self.temp_dir / "input"
        self.output_dir = self.temp_dir / "output"
        self.input_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
    
    def process_pdf(self, pdf_file) -> tuple:
        """Process a single PDF file with right half cropping"""
        try:
            # Save uploaded file
            filename = secure_filename(pdf_file.filename)
            input_path = self.input_dir / filename
            pdf_file.save(str(input_path))
            
            # Process the PDF
            with open(input_path, 'rb') as file:
                reader = PdfReader(file)
                writer = PdfWriter()
                
                if len(reader.pages) == 0:
                    return False, "PDF has no pages"
                
                for page_num in range(len(reader.pages)):
                    try:
                        page = reader.pages[page_num]
                        
                        # Get page dimensions
                        mediabox = page.mediabox
                        width = float(mediabox.width)
                        height = float(mediabox.height)
                        left = float(mediabox.lower_left[0])
                        bottom = float(mediabox.lower_left[1])
                        
                        # Crop to right half
                        middle_x = left + (width / 2)
                        page.mediabox.lower_left = (middle_x, bottom)
                        page.mediabox.upper_right = (left + width, bottom + height)
                        
                        writer.add_page(page)
                        
                    except Exception as e:
                        # Fallback: copy original page
                        writer.add_page(reader.pages[page_num])
                
                # Save processed PDF
                output_filename = f"{Path(filename).stem}_edited.pdf"
                output_path = self.output_dir / output_filename
                
                with open(output_path, 'wb') as output_file:
                    writer.write(output_file)
                
                return True, str(output_path)
                
        except Exception as e:
            return False, f"Error processing PDF: {str(e)}"

# Global PDF processor
pdf_processor = PDFWebSpirit()

# HTML Templates
UPLOAD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>📄 PDF Spirit Mobile</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 500px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(45deg, #4CAF50, #45a049);
            color: white;
            padding: 30px 20px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2em;
            margin-bottom: 10px;
        }
        
        .header p {
            opacity: 0.9;
            font-size: 1.1em;
        }
        
        .content {
            padding: 30px 20px;
        }
        
        .upload-area {
            border: 3px dashed #ddd;
            border-radius: 15px;
            padding: 40px 20px;
            text-align: center;
            margin-bottom: 20px;
            transition: all 0.3s ease;
            cursor: pointer;
        }
        
        .upload-area:hover {
            border-color: #4CAF50;
            background: #f9f9f9;
        }
        
        .upload-area.dragover {
            border-color: #4CAF50;
            background: #e8f5e8;
        }
        
        .upload-icon {
            font-size: 3em;
            margin-bottom: 15px;
            color: #666;
        }
        
        .upload-text {
            font-size: 1.2em;
            color: #666;
            margin-bottom: 10px;
        }
        
        .upload-subtext {
            color: #999;
            font-size: 0.9em;
        }
        
        input[type="file"] {
            display: none;
        }
        
        .btn {
            background: linear-gradient(45deg, #4CAF50, #45a049);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 25px;
            font-size: 1.1em;
            cursor: pointer;
            width: 100%;
            transition: all 0.3s ease;
            margin-top: 20px;
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(76, 175, 80, 0.3);
        }
        
        .btn:disabled {
            background: #ccc;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }
        
        .info {
            background: #e3f2fd;
            border-left: 4px solid #2196F3;
            padding: 15px;
            margin-top: 20px;
            border-radius: 5px;
        }
        
        .info h3 {
            color: #1976D2;
            margin-bottom: 10px;
        }
        
        .info ul {
            color: #424242;
            padding-left: 20px;
        }
        
        .info li {
            margin-bottom: 5px;
        }
        
        .flash-messages {
            margin-bottom: 20px;
        }
        
        .flash {
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 10px;
        }
        
        .flash.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        
        .flash.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        
        @media (max-width: 480px) {
            .container {
                margin: 10px;
                border-radius: 15px;
            }
            
            .header {
                padding: 20px 15px;
            }
            
            .header h1 {
                font-size: 1.5em;
            }
            
            .content {
                padding: 20px 15px;
            }
            
            .upload-area {
                padding: 30px 15px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📄 PDF Spirit Mobile</h1>
            <p>Crop postal labels for printing</p>
        </div>
        
        <div class="content">
            <div class="flash-messages">
                {% with messages = get_flashed_messages(with_categories=true) %}
                    {% if messages %}
                        {% for category, message in messages %}
                            <div class="flash {{ category }}">{{ message }}</div>
                        {% endfor %}
                    {% endif %}
                {% endwith %}
            </div>
            
            <form method="POST" enctype="multipart/form-data" id="uploadForm">
                <div class="upload-area" onclick="document.getElementById('file').click()">
                    <div class="upload-icon">📄</div>
                    <div class="upload-text">Tap to select PDF</div>
                    <div class="upload-subtext">Or drag and drop your PDF file here</div>
                </div>
                
                <input type="file" id="file" name="file" accept=".pdf" required>
                
                <button type="submit" class="btn" id="submitBtn">
                    🔄 Process PDF
                </button>
            </form>
            
            <div class="info">
                <h3>📋 How it works:</h3>
                <ul>
                    <li>Upload your PostNord PDF label</li>
                    <li>PDF Spirit crops the right-side label</li>
                    <li>Download the processed PDF</li>
                    <li>Print the left-positioned label</li>
                </ul>
            </div>
        </div>
    </div>
    
    <script>
        // File upload handling
        const fileInput = document.getElementById('file');
        const uploadArea = document.querySelector('.upload-area');
        const uploadText = document.querySelector('.upload-text');
        const form = document.getElementById('uploadForm');
        const submitBtn = document.getElementById('submitBtn');
        
        fileInput.addEventListener('change', function() {
            if (this.files.length > 0) {
                uploadText.textContent = this.files[0].name;
                uploadArea.style.borderColor = '#4CAF50';
                uploadArea.style.background = '#e8f5e8';
            }
        });
        
        // Drag and drop
        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            this.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            this.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            this.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0 && files[0].type === 'application/pdf') {
                fileInput.files = files;
                uploadText.textContent = files[0].name;
                this.style.borderColor = '#4CAF50';
                this.style.background = '#e8f5e8';
            }
        });
        
        // Form submission
        form.addEventListener('submit', function() {
            submitBtn.disabled = true;
            submitBtn.textContent = '⏳ Processing...';
        });
    </script>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and file.filename.lower().endswith('.pdf'):
            success, result = pdf_processor.process_pdf(file)
            
            if success:
                flash('PDF processed successfully!', 'success')
                return send_file(result, as_attachment=True, 
                               download_name=Path(result).name)
            else:
                flash(f'Error: {result}', 'error')
        else:
            flash('Please upload a PDF file', 'error')
    
    return render_template_string(UPLOAD_TEMPLATE)

def main():
    """Run the PDF Web Spirit"""
    print("=== PDF Web Spirit ===")
    print("Mobile-friendly web interface for PDF label processing")
    print()
    print("Starting server...")
    print("Access from your phone at: http://[your-computer-ip]:5000")
    print("Or locally at: http://localhost:5000")
    print()
    print("Press Ctrl+C to stop")
    
    # Run on all interfaces so mobile can access
    app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == "__main__":
    main()
