import os
import re

files = ["index.html", "registry.html", "dispatch.html", "maintenance.html"]

target_links = {
    "dashboard": "index.html",
    "directions_car": "registry.html",
    "person": "registry.html",
    "route": "dispatch.html",
    "build": "maintenance.html",
    "payments": "maintenance.html"
}

for fname in files:
    try:
        with open(fname, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # We look for <a href="#"> or similar and check the next few lines for the icon name
        for i, line in enumerate(lines):
            if '<a ' in line and 'href="#"' in line:
                # check next two lines for icon
                icon_line = lines[i+1] if i+1 < len(lines) else ""
                icon_match = re.search(r'>([^<]+)</span>', icon_line)
                if icon_match:
                    icon_name = icon_match.group(1).strip()
                    if icon_name in target_links:
                        lines[i] = line.replace('href="#"', f'href="{target_links[icon_name]}"')
        
        with open(fname, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"Updated {fname}")
    except Exception as e:
        print(f"Error processing {fname}: {e}")
