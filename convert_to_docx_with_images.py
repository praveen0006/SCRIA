#!/usr/bin/env python3
"""Convert SCRIA_Final_Report.md to SCRIA_Final_Report.docx WITH IMAGES"""

import re
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def read_markdown(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def get_image_path(relative_path):
    """Convert relative image path to absolute path"""
    # Handle ./images/filename format
    if relative_path.startswith('./'):
        abs_path = os.path.join(os.getcwd(), relative_path)
    else:
        abs_path = os.path.join(os.getcwd(), relative_path)
    
    # Normalize path
    abs_path = os.path.normpath(abs_path)
    return abs_path if os.path.exists(abs_path) else None

def add_markdown_to_docx(doc, content):
    """Parse markdown content and add to Word document"""
    
    lines = content.split('\n')
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Skip empty lines
        if not line.strip():
            i += 1
            continue
        
        # Handle images: ![alt text](./images/filename.png)
        if line.strip().startswith('!['):
            match = re.match(r'!\[([^\]]*)\]\(([^\)]+)\)', line.strip())
            if match:
                alt_text = match.group(1)
                image_path = match.group(2)
                
                abs_path = get_image_path(image_path)
                if abs_path and os.path.exists(abs_path):
                    print(f"📸 Embedding image: {image_path}")
                    try:
                        p = doc.add_paragraph()
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        run = p.add_run()
                        run.add_picture(abs_path, width=Inches(6.0))
                        
                        # Add caption
                        caption = doc.add_paragraph(f"*{alt_text}*")
                        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        for run in caption.runs:
                            run.italic = True
                            run.font.size = Pt(10)
                    except Exception as e:
                        print(f"❌ Error embedding image {image_path}: {e}")
                        doc.add_paragraph(f"[Image: {alt_text}]")
                else:
                    print(f"⚠️  Image not found: {image_path}")
                    doc.add_paragraph(f"[Image: {alt_text}]")
            
            i += 1
            continue
        
        # Handle headings
        if line.startswith('# '):
            heading_text = line[2:].strip()
            p = doc.add_heading(heading_text, level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            i += 1
        elif line.startswith('## '):
            heading_text = line[3:].strip()
            doc.add_heading(heading_text, level=2)
            i += 1
        elif line.startswith('### '):
            heading_text = line[4:].strip()
            doc.add_heading(heading_text, level=3)
            i += 1
        elif line.startswith('#### '):
            heading_text = line[5:].strip()
            doc.add_heading(heading_text, level=4)
            i += 1
        
        # Handle code blocks (triple backticks)
        elif line.strip().startswith('```'):
            code_lines = []
            i += 1
            language = line[3:].strip()
            
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            
            if code_lines:
                # Add code block with formatting
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.5)
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(6)
                
                # Add a frame/box effect with formatting
                pPr = p._element.get_or_add_pPr()
                shd = pPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}shd')
                if shd is None:
                    from docx.oxml import OxmlElement
                    shd = OxmlElement('w:shd')
                    shd.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}fill', 'F0F0F0')
                    pPr.append(shd)
                
                for code_line in code_lines:
                    run = p.add_run(code_line + '\n')
                    run.font.name = 'Courier New'
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor(0, 0, 0)
            
            i += 1  # Skip closing ```
        
        # Handle unordered lists
        elif line.startswith('- ') or line.startswith('* '):
            list_text = line[2:].strip()
            doc.add_paragraph(list_text, style='List Bullet')
            i += 1
        
        # Handle ordered lists
        elif re.match(r'^\d+\.\s', line):
            list_text = re.sub(r'^\d+\.\s', '', line).strip()
            doc.add_paragraph(list_text, style='List Number')
            i += 1
        
        # Handle horizontal rules
        elif re.match(r'^-{3,}$', line.strip()) or re.match(r'^\*{3,}$', line.strip()):
            doc.add_paragraph()
            i += 1
        
        # Handle tables (markdown tables)
        elif '|' in line and i + 1 < len(lines) and '|' in lines[i + 1]:
            table_lines = [line]
            i += 1
            
            # Collect table rows
            while i < len(lines) and '|' in lines[i]:
                table_lines.append(lines[i])
                i += 1
            
            # Parse table
            if len(table_lines) >= 3:
                header_cells = [cell.strip() for cell in table_lines[0].split('|')[1:-1]]
                rows = []
                
                # Skip separator line (second line in markdown table)
                for table_line in table_lines[2:]:
                    cells = [cell.strip() for cell in table_line.split('|')[1:-1]]
                    if cells and any(cells):  # Only add non-empty rows
                        rows.append(cells)
                
                if header_cells and rows:
                    table = doc.add_table(rows=len(rows) + 1, cols=len(header_cells))
                    table.style = 'Light Grid Accent 1'
                    
                    # Add headers
                    header_cells_obj = table.rows[0].cells
                    for idx, header in enumerate(header_cells):
                        header_cells_obj[idx].text = header
                        for paragraph in header_cells_obj[idx].paragraphs:
                            for run in paragraph.runs:
                                run.bold = True
                                run.font.size = Pt(11)
                    
                    # Add rows
                    for row_idx, row in enumerate(rows):
                        row_cells = table.rows[row_idx + 1].cells
                        for col_idx, cell_text in enumerate(row):
                            if col_idx < len(row_cells):
                                row_cells[col_idx].text = cell_text
        
        # Handle regular paragraphs
        elif line.strip():
            text = line
            
            # Clean up markdown syntax
            text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)      # Strip ** but keep text
            text = re.sub(r'__([^_]+)__', r'\1', text)          # Strip __
            text = re.sub(r'\*([^*]+)\*', r'\1', text)          # Strip *
            text = re.sub(r'_([^_]+)_', r'\1', text)            # Strip _
            text = re.sub(r'`([^`]+)`', r'\1', text)            # Strip `
            text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # Strip links but keep text
            
            if text.strip():
                p = doc.add_paragraph(text)
            
            i += 1
        else:
            i += 1

def convert_markdown_to_docx(md_file, docx_file):
    """Main conversion function"""
    print(f"📖 Reading markdown from: {md_file}")
    
    if not os.path.exists(md_file):
        print(f"❌ File not found: {md_file}")
        return
    
    md_content = read_markdown(md_file)
    
    print("📝 Creating Word document with images...")
    doc = Document()
    
    # Set document properties
    doc.core_properties.title = "SCRIA: Supply Chain Risk Intelligence Agent"
    doc.core_properties.author = "Agentic AI Systems"
    doc.core_properties.subject = "Supply Chain Risk Intelligence"
    
    # Add content
    add_markdown_to_docx(doc, md_content)
    
    # Save to temporary file first
    temp_file = docx_file + ".tmp"
    doc.save(temp_file)
    
    # Remove old file if it exists and move temp to final location
    if os.path.exists(docx_file):
        try:
            os.replace(temp_file, docx_file)  # This will overwrite
        except Exception as e:
            print(f"⚠️  Could not replace file: {e}")
            import time
            time.sleep(1)
            try:
                os.remove(docx_file)
                os.rename(temp_file, docx_file)
            except Exception as e2:
                print(f"⚠️  Fallback failed: {e2}")
    else:
        os.rename(temp_file, docx_file)
    
    # Get file size
    if os.path.exists(docx_file):
        file_size = os.path.getsize(docx_file) / 1024
        print(f"✅ Successfully converted to: {docx_file}")
        print(f"📊 File size: {file_size:.2f} KB")

if __name__ == "__main__":
    md_file = "SCRIA_Final_Report.md"
    docx_file = "SCRIA_Final_Report.docx"
    
    try:
        convert_markdown_to_docx(md_file, docx_file)
        print("\n✨ Conversion complete with embedded images!")
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        import traceback
        traceback.print_exc()
