import re

files = [
    "index.html", "registry.html", "dispatch.html", "maintenance.html", 
    "driver.html", "registration.html", "expense.html", "reports.html"
]

target_links = {
    "dashboard": "index.html",
    "directions_car": "registry.html",
    "person": "driver.html",
    "route": "dispatch.html",
    "build": "maintenance.html",
    "payments": "expense.html",
    "analytics": "reports.html",
    "settings": "#"  # Unlinked from User Registration per user request
}

with open("index.html", "r", encoding="utf-8") as f:
    idx_content = f.read()

head_match = re.search(r'<head>(.*?)</head>', idx_content, re.DOTALL)
if head_match:
    head_content = head_match.group(1)
    head_without_title = re.sub(r'<title>.*?</title>', '', head_content, flags=re.DOTALL)
else:
    head_without_title = ""

nav_match = re.search(r'<nav.*?</nav>', idx_content, re.DOTALL)
if nav_match:
    nav_content = nav_match.group(0)
    
    # Remove old active classes
    nav_content_clean = re.sub(
        r'class="[^"]*?(bg-secondary-container|text-on-secondary-container|font-bold|scale-95)[^"]*"', 
        'class="flex items-center gap-3 px-4 py-3 text-on-surface-variant hover:bg-surface-container-high transition-colors rounded-lg text-label-md font-label-md"',
        nav_content
    )
    
    for icon_name, href in target_links.items():
        nav_content_clean = re.sub(
            fr'(<a[^>]*href=)"[^"]*"([^>]*>[^<]*<span[^>]*>{icon_name}</span>)',
            r'\g<1>"' + href + r'"\g<2>',
            nav_content_clean
        )
    
    if '<nav ' in nav_content_clean and 'id="mainSidebar"' not in nav_content_clean:
        nav_content_clean = nav_content_clean.replace('<nav ', '<nav id="mainSidebar" ')
    
    script = """
<script>
document.addEventListener("DOMContentLoaded", () => {
    const currentPath = window.location.pathname.split('/').pop() || 'index.html';
    const links = document.querySelectorAll('#mainSidebar a');
    links.forEach(link => {
        const href = link.getAttribute('href');
        if (href === currentPath || (href === '#' && currentPath === '')) {
            link.className = "flex items-center gap-3 px-4 py-3 bg-secondary-container text-on-secondary-container rounded-lg font-bold scale-95 transition-all duration-150 text-label-md font-label-md";
        }
        if(href === '#') {
            link.onclick = (e) => { e.preventDefault(); alert('This module is under construction.'); };
        }
    });
});
</script>
"""
    nav_content_clean += script

    for fname in files:
        with open(fname, "r", encoding="utf-8") as f:
            content = f.read()
            
        title_match = re.search(r'<title>.*?</title>', content, re.DOTALL)
        title = title_match.group(0) if title_match else "<title>TransitOps</title>"
        
        content = re.sub(r'<head>.*?</head>', f"<head>\n{title}\n{head_without_title}\n</head>", content, flags=re.DOTALL)
        
        if '<nav ' in content:
            if '</script>' in content and '#mainSidebar' in content:
                content = re.sub(r'<nav\s+id="mainSidebar".*?</script>', nav_content_clean, content, flags=re.DOTALL)
            else:
                content = re.sub(r'<nav.*?</nav>', nav_content_clean, content, flags=re.DOTALL)

        # Wrap the avatar with anchor link for registration
        def add_avatar_link(m):
            div_tag = m.group(1)
            inner = m.group(2)
            # Find the href if we already added it so we don't duplicate
            if 'onclick=' in div_tag:
                return m.group(0)
            
            # Use onclick instead of wrapping in <a> to avoid layout breaks on flex items
            div_tag = div_tag.replace('class="', 'onclick="window.location.href=\'registration.html\'" class="', 1)
            return f"{div_tag}{inner}"
            
        content = re.sub(r'(<div\s+class="[^"]*rounded-full[^"]*"[^>]*>)(\s*<img[^>]+src="[^"]+googleusercontent[^"]*"[^>]*>\s*</div>)', add_avatar_link, content)

        with open(fname, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Standardized {fname} with avatar link applied")
