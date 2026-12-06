with open('grade_report.html', 'r', encoding='utf-8') as f:
    text = f.read()

from bs4 import BeautifulSoup
soup = BeautifulSoup(text, 'html.parser')
for table in soup.find_all('table'):
    for tr in table.find_all('tr'):
        print([td.get_text().strip() for td in tr.find_all(['td', 'th'])])

print('=== Comments / feedback ===')
for tag in soup.find_all(['pre', 'textarea', 'code', 'p']):
    t = tag.get_text().strip()
    if t and len(t) > 5:
        print(f'{tag.name}: {t}')
