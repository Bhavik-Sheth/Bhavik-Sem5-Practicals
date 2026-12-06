with open('grade_report.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
scripts = re.findall(r'<script.*?</script>', text, re.DOTALL)
for s in scripts:
    if 'grade' in s or 'score' in s or 'feedback' in s or 'json' in s:
        print(s[:500])
