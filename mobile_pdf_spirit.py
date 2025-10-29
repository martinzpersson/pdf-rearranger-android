#!/usr/bin/env python3
"""
Mobile PDF Spirit - Standalone Android/GrapheneOS Version
Runs directly on your phone using Termux
"""

import os
import sys
from pathlib import Path
import argparse

try:
    from PyPDF2 import PdfReader, PdfWriter
except ImportError:
    print("Installing PyPDF2...")
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "PyPDF2"], check=True)
    from PyPDF2 import PdfReader, PdfWriter

class MobilePDFSpirit:
    def __init__(self):
        # Use Android-friendly paths
        self.home_dir = Path.home()
        self.storage_dir = self.home_dir / "storage" / "shared"  # Android shared storage
        self.input_dir = self.storage_dir / "Download"  # Downloads folder
        self.output_dir = self.storage_dir / "Documents" / "PDFSpirit"  # Output folder
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"📱 Mobile PDF Spirit")
        print(f"Input folder: {self.input_dir}")
        print(f"Output folder: {self.output_dir}")
        print()
    
    def process_pdf(self, input_path: Path) -> bool:
        """Process a single PDF file with right half cropping"""
        try:
            print(f"Processing: {input_path.name}")
            
            with open(input_path, 'rb') as file:
                reader = PdfReader(file)
                writer = PdfWriter()
                
                if len(reader.pages) == 0:
                    print("  Warning: PDF has no pages")
                    return False
                
                print(f"  Found {len(reader.pages)} page(s)")
                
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
                        print(f"    Error on page {page_num + 1}: {e}")
                        # Fallback: copy original page
                        writer.add_page(reader.pages[page_num])
                
                # Create output filename
                output_name = f"{input_path.stem}_edited.pdf"
                output_path = self.output_dir / output_name
                
                # Save processed PDF
                with open(output_path, 'wb') as output_file:
                    writer.write(output_file)
                
                print(f"  ✅ Saved: {output_path}")
                return True
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
            return False
    
    def list_pdfs(self) -> list:
        """List all PDF files in the input directory"""
        if not self.input_dir.exists():
            print(f"❌ Downloads folder not found: {self.input_dir}")
            print("Make sure Termux has storage access:")
            print("Run: termux-setup-storage")
            return []
        
        pdf_files = list(self.input_dir.glob("*.pdf"))
        return sorted(pdf_files, key=lambda x: x.stat().st_mtime, reverse=True)
    
    def interactive_mode(self):
        """Interactive mode for mobile use"""
        print("🔄 Scanning for PDF files...")
        pdf_files = self.list_pdfs()
        
        if not pdf_files:
            print("📂 No PDF files found in Downloads folder")
            print("💡 Download a PDF to your phone first, then run this again")
            return
        
        print(f"📄 Found {len(pdf_files)} PDF file(s):")
        print()
        
        for i, pdf_file in enumerate(pdf_files, 1):
            size_mb = pdf_file.stat().st_size / (1024 * 1024)
            print(f"{i:2d}. {pdf_file.name} ({size_mb:.1f} MB)")
        
        print(f"{len(pdf_files) + 1:2d}. Process ALL files")
        print(" 0. Exit")
        print()
        
        try:
            choice = input("Select file number: ").strip()
            
            if choice == '0':
                print("👋 Goodbye!")
                return
            
            if choice == str(len(pdf_files) + 1):
                # Process all files
                print(f"🔄 Processing all {len(pdf_files)} files...")
                success_count = 0
                for pdf_file in pdf_files:
                    if self.process_pdf(pdf_file):
                        success_count += 1
                
                print(f"✅ Processed {success_count}/{len(pdf_files)} files successfully")
                
            else:
                # Process single file
                file_index = int(choice) - 1
                if 0 <= file_index < len(pdf_files):
                    selected_file = pdf_files[file_index]
                    self.process_pdf(selected_file)
                else:
                    print("❌ Invalid selection")
        
        except (ValueError, KeyboardInterrupt):
            print("\n👋 Goodbye!")
    
    def auto_mode(self):
        """Automatically process all PDFs"""
        print("🤖 Auto mode: Processing all PDFs...")
        pdf_files = self.list_pdfs()
        
        if not pdf_files:
            print("📂 No PDF files found")
            return
        
        success_count = 0
        for pdf_file in pdf_files:
            if self.process_pdf(pdf_file):
                success_count += 1
        
        print(f"✅ Auto-processed {success_count}/{len(pdf_files)} files")

def main():
    """Main function with command line support"""
    parser = argparse.ArgumentParser(description="Mobile PDF Spirit - Crop postal labels on your phone")
    parser.add_argument("--auto", action="store_true", help="Automatically process all PDFs")
    parser.add_argument("--file", type=str, help="Process specific file")
    
    args = parser.parse_args()
    
    spirit = MobilePDFSpirit()
    
    if args.auto:
        spirit.auto_mode()
    elif args.file:
        file_path = Path(args.file)
        if file_path.exists():
            spirit.process_pdf(file_path)
        else:
            print(f"❌ File not found: {file_path}")
    else:
        spirit.interactive_mode()

if __name__ == "__main__":
    main()
