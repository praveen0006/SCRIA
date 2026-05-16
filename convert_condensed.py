#!/usr/bin/env python3
"""Convert condensed markdown to Word with embedded images."""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re
import os

def convert_markdown_to_docx(md_file, docx_file):
    """Convert markdown file to Word with embedded images."""
    
    # Read markdown
    with open(md_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    doc = Document()
    i = 0
    
    while i < len(lines):
        line = lines[i].rstrip('\n')
        
        # Headers
        if line.startswith('# '):
            doc.add_heading(line[2:].strip(), 0)
        elif line.startswith('## '):
            doc.add_heading(line[3:].strip(), 1)
        elif line.startswith('### '):
            doc.add_heading(line[4:].strip(), 2)
        elif line.startswith('#### '):
            doc.add_heading(line[5:].strip(), 3)
        
        # Images
        elif '![' in line and '](' in line:
            match = re.search(r'!\[(.*?)\]\((.*?)\)', line)
            if match:
                alt_text, img_path = match.groups()
                img_path = img_path.strip()
                
                # Try multiple path variations
                possible_paths = [img_path, f"./{img_path}", f"./images/{img_path}"]
                img_found = False
                
                for attempt_path in possible_paths:
                    if os.path.exists(attempt_path):
                        try:
                            doc.add_picture(attempt_path, width=Inches(5.5))
                            last_para = doc.paragraphs[-1]
                            last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            
                            # Add caption
                            caption = doc.add_paragraph()
                            caption_run = caption.add_run(alt_text)
                            caption_run.italic = True
                            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            img_found = True
                            print(f"📸 Embedding image: {attempt_path}")
                            break
                        except Exception as e:
                            pass
                
                if not img_found:
                    doc.add_paragraph(f'[Image: {alt_text}]')
                    print(f"⚠️  Image not found: {img_path}")
        
        # Bullet lists
        elif line.startswith('- '):
            doc.add_paragraph(line[2:].strip(), style='List Bullet')
        
        # Code blocks
        elif line.strip().startswith('```'):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i].rstrip('\n'))
                i += 1
            
            code_text = '\n'.join(code_lines)
            code_para = doc.add_paragraph(code_text, style='Normal')
            code_para.style = 'Normal'
            for run in code_para.runs:
                run.font.name = 'Courier New'
                run.font.size = Pt(9)
        
        # Tables
        elif line.strip().startswith('|'):
            # Collect table rows
            table_rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                row = lines[i].strip()
                cells = [x.strip() for x in row.split('|')[1:-1]]
                if cells and not all('---' in c for c in cells) and not all(c.replace('-', '').strip() == '' for c in cells):
                    table_rows.append(cells)
                i += 1
            
            if table_rows:
                # Create table
                table = doc.add_table(rows=len(table_rows), cols=len(table_rows[0]))
                table.style = 'Light Grid Accent 1'
                
                for row_idx, row_cells in enumerate(table_rows):
                    for col_idx, cell_text in enumerate(row_cells):
                        table.rows[row_idx].cells[col_idx].text = cell_text.replace('**', '').replace('*', '')
            
            i -= 1  # Adjust for the while loop increment
        
        # Regular text
        elif line.strip() and not line.startswith('#') and not line.startswith('-'):
            # Process markdown formatting
            text = line.strip()
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
            text = re.sub(r'\*(.*?)\*', r'\1', text)  # Italic
            
            if text:
                para = doc.add_paragraph(text)
        
        i += 1
    
    # Save document
    doc.save(docx_file)
    file_size = os.path.getsize(docx_file)
    file_size_kb = file_size / 1024
    print(f"✅ Condensed document created: {docx_file}")
    print(f"📊 File size: {file_size_kb:.2f} KB")
    print(f"✨ Conversion complete with targeted content reduction!")

if __name__ == "__main__":
    convert_markdown_to_docx('SCRIA_Final_Report_Condensed.md', 'SCRIA_Final_Report_Condensed.docx')
