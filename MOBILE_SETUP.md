# 📱 Mobile PDF Spirit Setup Guide
## For GrapheneOS / Android

### 🚀 Quick Setup (5 minutes)

#### 1. Install Termux
- Download from **F-Droid** (recommended for GrapheneOS)
- Or get from **GitHub releases**: https://github.com/termux/termux-app

#### 2. Setup Termux
```bash
# Update packages
pkg update && pkg upgrade

# Install Python
pkg install python

# Install pip packages
pip install PyPDF2

# Setup storage access (IMPORTANT!)
termux-setup-storage
```

#### 3. Install PDF Spirit
```bash
# Create app directory
mkdir -p ~/apps/pdfspirit
cd ~/apps/pdfspirit

# Copy the mobile_pdf_spirit.py file here
# (Transfer via USB, cloud, or copy-paste)

# Make it executable
chmod +x mobile_pdf_spirit.py
```

#### 4. Create Easy Launcher
```bash
# Create a simple launcher script
echo '#!/bin/bash
cd ~/apps/pdfspirit
python mobile_pdf_spirit.py' > ~/bin/pdfspirit

chmod +x ~/bin/pdfspirit
```

### 📱 How to Use

#### Method 1: Interactive Mode
```bash
# Just run it
pdfspirit
```

#### Method 2: Auto Process All PDFs
```bash
# Process all PDFs in Downloads automatically
pdfspirit --auto
```

#### Method 3: Process Specific File
```bash
# Process a specific PDF
pdfspirit --file "/path/to/your/file.pdf"
```

### 📂 File Locations

- **Input**: `/storage/emulated/0/Download/` (Downloads folder)
- **Output**: `/storage/emulated/0/Documents/PDFSpirit/`

### 🔄 Typical Workflow

1. **Download** PDF label to your phone
2. **Open Termux**
3. **Run**: `pdfspirit`
4. **Select** the PDF to process
5. **Find** edited PDF in Documents/PDFSpirit folder
6. **Print** directly from your phone!

### 🛠 Troubleshooting

#### "Downloads folder not found"
```bash
# Make sure storage access is setup
termux-setup-storage

# Check if folder exists
ls ~/storage/shared/Download
```

#### "Permission denied"
```bash
# Fix permissions
chmod +x mobile_pdf_spirit.py
```

#### "PyPDF2 not found"
```bash
# Install PyPDF2
pip install PyPDF2
```

### 🎯 Advanced Usage

#### Create Desktop Shortcut (Termux Widget)
1. Install **Termux:Widget** from F-Droid
2. Create `~/.shortcuts/PDFSpirit.sh`:
```bash
#!/bin/bash
cd ~/apps/pdfspirit
python mobile_pdf_spirit.py --auto
```
3. Add widget to home screen

#### Auto-Process on Download
Create a script that watches Downloads folder:
```bash
#!/bin/bash
# Auto-run when new PDF appears
inotifywait -m ~/storage/shared/Download -e create |
while read path action file; do
    if [[ "$file" == *.pdf ]]; then
        cd ~/apps/pdfspirit
        python mobile_pdf_spirit.py --file "$path$file"
    fi
done
```

### 🔒 Privacy Benefits

- ✅ **Fully offline** - no internet required
- ✅ **Local processing** - files never leave your phone  
- ✅ **No cloud uploads** - complete privacy
- ✅ **Open source** - you can audit the code
- ✅ **GrapheneOS compatible** - respects your privacy choices

### 📋 Features

- **Touch-friendly** interactive menu
- **Batch processing** - handle multiple PDFs
- **Smart file detection** - finds PDFs automatically  
- **Android integration** - works with Downloads folder
- **Lightweight** - minimal resource usage
- **Fast** - processes PDFs in seconds

The PDF Spirit has achieved **true mobile independence**! 📱✨
