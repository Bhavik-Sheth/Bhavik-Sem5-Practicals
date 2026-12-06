with open('grade_report.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
print('Full HTML length:', len(text))
lines = [l.strip() for l in text.split('
') if l.strip()]
for l in lines[:100]:
    print(l)
