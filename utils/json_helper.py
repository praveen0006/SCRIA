import json
import re

def extract_balanced_json(text: str, start_char='{', end_char='}'):
    """Extracts first balanced JSON object or list from text."""
    stack = []
    start_index = text.find(start_char)
    if start_index == -1:
        return text
    
    for i in range(start_index, len(text)):
        if text[i] == start_char:
            stack.append(start_char)
        elif text[i] == end_char:
            if stack:
                stack.pop()
                if not stack:
                    return text[start_index:i+1]
    return text[start_index:]

def extract_json_obj(text: str):
    return extract_balanced_json(text, '{', '}')

def extract_json_list(text: str):
    return extract_balanced_json(text, '[', ']')
