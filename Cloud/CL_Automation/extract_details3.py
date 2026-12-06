with open('grade_report3.html', 'r', encoding='utf-8') as f:
    text = f.read()

from bs4 import BeautifulSoup
soup = BeautifulSoup(text, 'html.parser')
for table in soup.find_all('table'):
    for tr in table.find_all('tr'):
        row = [td.get_text().strip() for td in tr.find_all(['td', 'th'])]
        if any(row):
            print(row)
