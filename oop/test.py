# quick_emoji_fix.py - Run this to fix all emoji issues
with open('main_window.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

with open('main_window.py', 'w', encoding='utf-8') as f:
    for line in lines:
        # Fix strftime with emojis
        if 'strftime("' in line:
            # Look for emojis in the strftime string
            import re
            match = re.search(r'strftime\("([\U0001F300-\U0001F9FF]+)\s+([^"]+)"\)', line)
            if match:
                emoji = match.group(1)
                fmt = match.group(2)
                # Replace with: f"{emoji} {datetime.now().strftime('fmt')}"
                line = line.replace(
                    f'strftime("{emoji} {fmt}")',
                    f'strftime(\'{fmt}\')'
                )
                # Now we need to handle the context (QLabel, setText, etc.)
                if 'QLabel(' in line:
                    line = line.replace(
                        f'QLabel(datetime.now().strftime(\'{fmt}\'))',
                        f'QLabel(f"{emoji} {{datetime.now().strftime(\'{fmt}\')}}")'
                    )
                elif '.setText(' in line:
                    line = line.replace(
                        f'.setText(datetime.now().strftime(\'{fmt}\'))',
                        f'.setText(f"{emoji} {{datetime.now().strftime(\'{fmt}\')}}")'
                    )
        f.write(line)

print("✅ Fixed emoji encoding issues")