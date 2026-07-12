"""
inject_auth.py
Injects the Supabase CDN + supabase-client.js into every HTML page,
and wraps the primary 'add/register' action buttons with requireAuth().
"""

import re

TARGET_FILES = [
    "index.html", "registry.html", "dispatch.html", "maintenance.html",
    "driver.html", "expense.html", "reports.html"
]

# Scripts to inject just before </head>
SUPABASE_SCRIPTS = """
<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>
<script src="supabase-client.js"></script>"""

# Buttons we want to guard; map: (page, partial button text) -> new onclick
AUTH_GUARDS = {
    "driver.html": [
        ("+ Add Driver", "toggleDrawer"),
        ("+ Add Driver", "Add Driver"),
    ],
    "registry.html": [
        ("Add Vehicle", "toggleDrawer"),
        ("Register Vehicle", "toggleDrawer"),
    ],
    "dispatch.html": [
        ("New Trip", "toggleDrawer"),
        ("Dispatch", "toggleDrawer"),
        ("Create Trip", "toggleDrawer"),
    ],
    "maintenance.html": [
        ("Log Expense", "toggleDrawer"),
        ("Add Task", "toggleDrawer"),
        ("Add Record", "toggleDrawer"),
    ],
    "expense.html": [
        ("Add Expense", "toggleDrawer"),
        ("Log Expense", "toggleDrawer"),
        ("New Expense", "toggleDrawer"),
    ],
}

def wrap_onclick(match, fn_call):
    """Wrap an existing onclick or add one."""
    tag = match.group(0)
    # If the tag already references requireAuth, skip
    if 'requireAuth' in tag:
        return tag
    # If tag has onclick, wrap it
    if 'onclick=' in tag:
        def replacer(m):
            inner = m.group(1).strip().strip('"').strip("'")
            return f'onclick="(async()=>{{if(await requireAuth()){{{inner}}}}})()"'
        return re.sub(r'onclick=["\']([^"\']+)["\']', replacer, tag)
    else:
        # Add onclick before the closing >
        return tag.rstrip('>') + f' onclick="(async()=>{{if(await requireAuth()){{  {fn_call}()  }}}})()">'


for fname in TARGET_FILES:
    try:
        with open(fname, encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        print(f"  ⚠ {fname} not found, skipping")
        continue

    # 1. Inject Supabase scripts before </head> if not already present
    if 'supabase-client.js' not in content:
        content = content.replace('</head>', SUPABASE_SCRIPTS + '\n</head>', 1)

    # 2. Update avatar onclick to point to auth.html
    content = content.replace(
        "window.location.href='registration.html'",
        "window.location.href='auth.html'"
    ).replace(
        'window.location.href="registration.html"',
        'window.location.href="auth.html"'
    )

    # 3. Auth-guard specific buttons
    if fname in AUTH_GUARDS:
        for (btn_text, fn_name) in AUTH_GUARDS[fname]:
            # Find <button ...> tags that contain the button text nearby
            # We do a broad search for buttons with that label text
            pattern = re.compile(
                r'(<button\b[^>]*>)'
                + r'(\s*(?:<[^>]+>\s*)*'
                + re.escape(btn_text)
                + r')',
                re.DOTALL
            )
            def make_replacer(fn):
                def replacer(m):
                    tag = m.group(1)
                    rest = m.group(2)
                    if 'requireAuth' in tag:
                        return m.group(0)
                    if 'onclick' in tag:
                        def inner_replacer(om):
                            inner = om.group(1).strip().strip('"').strip("'")
                            return f'onclick="(async()=>{{if(await requireAuth()){{{inner}}}}})()"'
                        new_tag = re.sub(r'onclick=["\']([^"\']+)["\']', inner_replacer, tag)
                    else:
                        new_tag = tag.rstrip('>') + f' onclick="(async()=>{{if(await requireAuth()){{{fn}()}}}})()"> '
                    return new_tag + rest
                return replacer

            content = pattern.sub(make_replacer(fn_name), content)

    with open(fname, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅  {fname} updated")
