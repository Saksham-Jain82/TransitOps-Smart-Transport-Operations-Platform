"""
fix_new.py - Safely injects a unified <head>, sidebar nav, and avatar link
into the 3 newly downloaded screens WITHOUT destroying their body content.

Strategy:
  1. Read each fresh file.
  2. Extract the page's <body>...</body>.
  3. Strip the page's own <aside>/<nav> sidebar (the original one from Stitch).
  4. Build a unified <head> + sidebar (sourced from index.html).
  5. Re-assemble: unified_head + unified_sidebar + stripped_body.
"""

import re

# ── source of truth (already working) ────────────────────────────────────────
with open("index.html", encoding="utf-8") as f:
    idx = f.read()

# Pull the standardised Tailwind <head> block (everything inside <head>)
head_inner = re.search(r'<head>(.*?)</head>', idx, re.DOTALL).group(1)
# Drop the title so each page can keep its own
head_inner_no_title = re.sub(r'\s*<title>.*?</title>\s*', '\n', head_inner, flags=re.DOTALL)

# Pull the nav + activation script from index.html
# In the working pages the navblock runs from <nav id="mainSidebar"> ... </script>
navblock = re.search(r'<nav\s+id="mainSidebar".*?</script>', idx, re.DOTALL).group(0)

# ── files to fix ──────────────────────────────────────────────────────────────
TASKS = [
    ("driver_fresh.html",  "driver.html"),
    ("expense_fresh.html", "expense.html"),
    ("reports_fresh.html", "reports.html"),
]

for src, dst in TASKS:
    with open(src, encoding="utf-8") as f:
        raw = f.read()

    # 1. Grab original <title>
    m_title = re.search(r'<title>.*?</title>', raw, re.DOTALL)
    title = m_title.group(0) if m_title else "<title>TransitOps</title>"

    # 2. Grab the whole <body> content (between <body ...> and </body>)
    m_body = re.search(r'<body[^>]*>(.*)</body>', raw, re.DOTALL)
    if not m_body:
        print(f"  ⚠  {src}: no <body> found – skipping")
        continue
    body_inner = m_body.group(1)

    # 3. Strip the original <aside> sidebar block
    body_inner = re.sub(r'<aside\b[^>]*>.*?</aside>', '', body_inner, flags=re.DOTALL)
    # Strip any leftover old <nav> the page may have had
    body_inner = re.sub(r'<nav\b.*?</nav>', '', body_inner, flags=re.DOTALL)

    # 4. Wrap the avatar with a link to registration.html
    #    Target: <div class="...rounded-full..."><img ... googleusercontent ...></div>
    def wrap_avatar(m):
        div_open = m.group(1)
        img_tag  = m.group(2)
        if 'onclick=' in div_open:
            return m.group(0)  # already patched
        div_open = div_open.replace(
            'class="',
            'onclick="window.location.href=\'registration.html\'" class="',
            1
        )
        return f"{div_open}{img_tag}</div>"

    body_inner = re.sub(
        r'(<div\s+class="[^"]*rounded-full[^"]*"[^>]*>)'
        r'(\s*<img[^>]+googleusercontent[^>]*>)\s*</div>',
        wrap_avatar,
        body_inner
    )

    # 5. Reassemble
    #    The sidebar needs to live INSIDE <body> before the <main>/<aside> content.
    html_out = f"""<!DOCTYPE html>
<html class="light" lang="en"><head>
{title}
{head_inner_no_title}
</head>
<body class="bg-background text-on-background font-body-md antialiased">
{navblock}
{body_inner.strip()}
</body></html>"""

    with open(dst, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"✅  {dst} rebuilt successfully")
