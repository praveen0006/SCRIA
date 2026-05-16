#!/usr/bin/env python3
"""Create visual assets for SCRIA: architecture diagram and output examples"""

import json
from PIL import Image, ImageDraw, ImageFont
import io

def create_architecture_diagram():
    """Create a visual system architecture diagram"""
    # Create a large canvas
    width, height = 1400, 900
    img = Image.new('RGB', (width, height), color='#0f172a')  # Dark navy background
    draw = ImageDraw.Draw(img)
    
    # Try to use a better font, fall back to default
    try:
        title_font = ImageFont.truetype("arial.ttf", 28)
        heading_font = ImageFont.truetype("arial.ttf", 18)
        text_font = ImageFont.truetype("arial.ttf", 14)
    except:
        title_font = ImageFont.load_default()
        heading_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
    
    # Colors
    light_gray = '#e2e8f0'
    blue = '#38bdf8'
    green = '#10b981'
    purple = '#a78bfa'
    red = '#fa5b5b'
    dark_bg = '#1e293b'
    
    # Title
    draw.text((50, 20), "SCRIA System Architecture", fill=blue, font=title_font)
    
    # Layer 1: Frontend (Top)
    draw.rectangle([(100, 70), (1300, 130)], outline=blue, width=3, fill=dark_bg)
    draw.text((500, 85), "Frontend Layer - HTML5/CSS3 Glassmorphism Dashboard", fill=light_gray, font=heading_font)
    
    # Arrow down
    draw.line([(700, 130), (700, 160)], fill=blue, width=2)
    draw.polygon([(700, 160), (690, 145), (710, 145)], fill=blue)
    
    # Layer 2: API Gateway
    draw.rectangle([(100, 160), (1300, 220)], outline=green, width=3, fill=dark_bg)
    draw.text((300, 175), "FastAPI Server (Port 8000)", fill=light_gray, font=heading_font)
    draw.text((900, 175), "POST /process  |  GET /history", fill=green, font=text_font)
    
    # Arrow down
    draw.line([(700, 220), (700, 250)], fill=green, width=2)
    draw.polygon([(700, 250), (690, 235), (710, 235)], fill=green)
    
    # Layer 3: LangGraph Orchestrator (split into 5 nodes)
    draw.rectangle([(50, 250), (1350, 550)], outline=blue, width=2, fill='#112240')
    draw.text((600, 260), "LangGraph Orchestration Pipeline", fill=blue, font=heading_font)
    
    # Node positions
    node_width = 220
    node_height = 80
    node_y = 310
    spacing = 40
    start_x = 80
    
    nodes = [
        ("Planner", blue),
        ("Retrieval", blue),
        ("Event Understanding", blue),
        ("Risk Assessment", red),
        ("Recommendation", blue)
    ]
    
    current_x = start_x
    node_positions = []
    
    for i, (node_name, color) in enumerate(nodes):
        # Draw node
        draw.rectangle([(current_x, node_y), (current_x + node_width, node_y + node_height)], 
                      outline=color, width=2, fill=dark_bg)
        draw.text((current_x + 20, node_y + 15), node_name, fill=light_gray, font=text_font)
        
        node_positions.append((current_x + node_width // 2, node_y + node_height // 2))
        
        # Draw arrow to next node (except last)
        if i < len(nodes) - 1:
            next_x = current_x + node_width
            draw.line([(next_x, node_y + node_height // 2), 
                      (next_x + spacing, node_y + node_height // 2)], fill=color, width=2)
            draw.polygon([(next_x + spacing, node_y + node_height // 2), 
                         (next_x + spacing - 8, node_y + node_height // 2 - 5),
                         (next_x + spacing - 8, node_y + node_height // 2 + 5)], fill=color)
        
        current_x += node_width + spacing
    
    # Memory connections (arrows from nodes to data layer)
    draw.line([(300, 550), (300, 600)], fill=green, width=1)
    draw.line([(700, 550), (700, 600)], fill=green, width=1)
    
    # Layer 4: Memory & Data
    draw.rectangle([(50, 600), (1350, 750)], outline=green, width=2, fill='#051b15')
    draw.text((550, 610), "Memory & Knowledge Layer", fill=green, font=heading_font)
    
    # FAISS DB
    draw.rectangle([(100, 660), (320, 730)], outline=green, width=2, fill=dark_bg)
    draw.text((110, 675), "⚡ FAISS Vector DB", fill=green, font=text_font)
    draw.text((110, 700), "all-MiniLM-L6-v2", fill=light_gray, font=text_font)
    
    # SQLite
    draw.rectangle([(400, 660), (620, 730)], outline=green, width=2, fill=dark_bg)
    draw.text((410, 675), "📋 SQLite Memory", fill=green, font=text_font)
    draw.text((410, 700), "historical_disruptions", fill=light_gray, font=text_font)
    
    # Internal Logistics
    draw.rectangle([(700, 660), (920, 730)], outline=green, width=2, fill=dark_bg)
    draw.text((710, 675), "📄 Internal Logistics", fill=green, font=text_font)
    draw.text((710, 700), "5 supply entities", fill=light_gray, font=text_font)
    
    # Layer 5: LLM Strategy
    draw.rectangle([(50, 770), (1350, 880)], outline=purple, width=2, fill='#2e1065')
    draw.text((500, 780), "Dual LLM Intelligence Strategy", fill=purple, font=heading_font)
    
    # Cloud LLM
    draw.rectangle([(150, 810), (550, 870)], outline=green, width=2, fill=dark_bg)
    draw.text((170, 820), "☁️ PRIMARY: OpenRouter", fill=green, font=text_font)
    draw.text((170, 845), "6.33s latency | Tier-1 Reasoning", fill=light_gray, font=text_font)
    
    # Arrow between LLMs
    draw.line([(550, 840), (650, 840)], fill=purple, width=2)
    draw.text((580, 825), "FALLBACK", fill=purple, font=text_font)
    
    # Local LLM
    draw.rectangle([(650, 810), (1050, 870)], outline=purple, width=2, fill=dark_bg)
    draw.text((670, 820), "🔒 FALLBACK: Ollama/Mistral", fill=purple, font=text_font)
    draw.text((670, 845), "11.17s latency | 100% Offline", fill=light_gray, font=text_font)
    
    img.save('system_architecture.png')
    print("✅ Created: system_architecture.png")
    return 'system_architecture.png'

def create_json_output_screenshot():
    """Create a visual representation of JSON output"""
    width, height = 1200, 1000
    img = Image.new('RGB', (width, height), color='#0f172a')
    draw = ImageDraw.Draw(img)
    
    try:
        title_font = ImageFont.truetype("arial.ttf", 22)
        code_font = ImageFont.truetype("courier.ttf", 12)
    except:
        title_font = ImageFont.load_default()
        code_font = ImageFont.load_default()
    
    # Title
    draw.text((50, 20), "SCRIA System Output - JSON Response", fill='#38bdf8', font=title_font)
    
    # Code box
    draw.rectangle([(40, 70), (1160, 990)], outline='#38bdf8', width=2, fill='#0f172a')
    
    # Sample JSON output
    code_lines = [
        '{',
        '  "plan": [',
        '    "Fetch latest global events related to Taiwan",',
        '    "Filter events for supply chain relevance",',
        '    "Map events to logistics nodes",',
        '    "Estimate disruption probability",',
        '    "Recommend mitigation"',
        '  ],',
        '  "raw_data": [',
        '    "[HISTORICAL DATA] Entity: SKU-A123, Taiwan Semiconductors...",',
        '    "[LIVE INTELLIGENCE] Maritime: Port congestion detected...",',
        '    "[LIVE INTELLIGENCE] Weather: Typhoon warning issued..."',
        '  ],',
        '  "structured_events": [',
        '    {',
        '      "location": "Kaohsiung Port",',
        '      "event_type": "Weather",',
        '      "severity": "High",',
        '      "affected_routes": ["Hsinchu -> Kaohsiung -> Long Beach"]',
        '    }',
        '  ],',
        '  "risk_reports": [',
        '    {',
        '      "risk_score": 0.75,',
        '      "impact": "Port closures may delay shipments by 3-5 days.",',
        '      "affected_entities": ["SKU-A123 (semiconductors)"]',
        '    }',
        '  ],',
        '  "recommendations": [',
        '    {',
        '      "action": "Alternative Port Routing",',
        '      "description": "Redirect shipments via Busan port..."',
        '    }',
        '  ],',
        '  "intelligence_origin": "Online Intelligence (OpenRouter)",',
        '  "completed_tasks": [',
        '    "plan_created", "data_retrieved", "events_structured",',
        '    "risk_assessed", "recommendations_generated"',
        '  ]',
        '}'
    ]
    
    y = 100
    for line in code_lines:
        # Color code syntax
        if '{' in line or '}' in line or '[' in line or ']' in line:
            color = '#fa5b5b'
        elif ':' in line:
            color = '#38bdf8'
        elif 'HISTORICAL' in line or 'LIVE' in line:
            color = '#10b981'
        else:
            color = '#e2e8f0'
        
        draw.text((60, y), line, fill=color, font=code_font)
        y += 22
    
    img.save('json_output_example.png')
    print("✅ Created: json_output_example.png")
    return 'json_output_example.png'

def create_workflow_diagram():
    """Create a visual workflow diagram"""
    width, height = 1200, 400
    img = Image.new('RGB', (width, height), color='#0f172a')
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default()
    
    # Title
    draw.text((450, 20), "SCRIA Workflow Pipeline", fill='#38bdf8', font=font)
    
    # Workflow boxes
    boxes = [
        ("User Query", "#334155"),
        ("Planner", "#38bdf8"),
        ("Retrieval\n+ RAG", "#38bdf8"),
        ("Event\nUnderstanding", "#38bdf8"),
        ("Risk\nAssessment", "#fa5b5b"),
        ("Recommendation", "#38bdf8"),
        ("Output JSON", "#10b981")
    ]
    
    box_width = 140
    box_height = 80
    box_y = 100
    spacing = 30
    start_x = 30
    
    for i, (box_name, color) in enumerate(boxes):
        current_x = start_x + i * (box_width + spacing)
        
        # Draw box
        draw.rectangle([(current_x, box_y), (current_x + box_width, box_y + box_height)],
                      outline=color, width=2, fill='#1e293b')
        
        # Draw text (split by newline if exists)
        text_lines = box_name.split('\n')
        text_y = box_y + (box_height - len(text_lines) * 15) // 2
        for line in text_lines:
            text_bbox = draw.textbbox((0, 0), line, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_x = current_x + (box_width - text_width) // 2
            draw.text((text_x, text_y), line, fill=color, font=font)
            text_y += 20
        
        # Draw arrow to next box
        if i < len(boxes) - 1:
            arrow_x1 = current_x + box_width
            arrow_x2 = start_x + (i + 1) * (box_width + spacing)
            arrow_y = box_y + box_height // 2
            draw.line([(arrow_x1, arrow_y), (arrow_x2, arrow_y)], fill=color, width=2)
            draw.polygon([(arrow_x2, arrow_y), (arrow_x2 - 10, arrow_y - 5), (arrow_x2 - 10, arrow_y + 5)], 
                        fill=color)
    
    img.save('workflow_pipeline.png')
    print("✅ Created: workflow_pipeline.png")
    return 'workflow_pipeline.png'

if __name__ == "__main__":
    print("🎨 Creating visual assets for SCRIA documentation...\n")
    create_architecture_diagram()
    create_json_output_screenshot()
    create_workflow_diagram()
    print("\n✨ All visual assets created successfully!")
