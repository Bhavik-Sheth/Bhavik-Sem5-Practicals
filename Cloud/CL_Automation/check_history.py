import sqlite3, os, shutil, tempfile

for name, base in [
    ('Chrome', r'C:\Users\Bhavik Sheth\AppData\Local\Google\Chrome\User Data\Default'),
    ('Brave', r'C:\Users\Bhavik Sheth\AppData\Local\BraveSoftware\Brave-Browser\User Data\Default')
]:
    hist_file = os.path.join(base, 'History')
    if os.path.exists(hist_file):
        tmp = tempfile.mktemp()
        try:
            shutil.copy2(hist_file, tmp)
            con = sqlite3.connect(tmp)
            cur = con.cursor()
            cur.execute("SELECT url, title FROM urls WHERE url LIKE '%instructure.com%' ORDER BY last_visit_time DESC LIMIT 5")
            rows = cur.fetchall()
            print(f'=== {name} ===')
            for r in rows:
                print(r)
            con.close()
            os.remove(tmp)
        except Exception as e:
            print(f'{name} err:', e)
