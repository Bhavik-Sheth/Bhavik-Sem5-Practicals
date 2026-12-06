import sqlite3, os, shutil, tempfile

base = r'C:\Users\Bhavik Sheth\AppData\Local\Google\Chrome\User Data'
for prof in ['Profile 2', 'Profile 4', 'Profile 5']:
    hist = os.path.join(base, prof, 'History')
    if os.path.exists(hist):
        tmp = tempfile.mktemp()
        try:
            shutil.copy2(hist, tmp)
            con = sqlite3.connect(tmp)
            cur = con.cursor()
            cur.execute("SELECT url, title FROM urls WHERE url LIKE '%instructure.com%' ORDER BY last_visit_time DESC LIMIT 2")
            print(prof, cur.fetchall())
            con.close()
            os.remove(tmp)
        except Exception as e:
            print(prof, e)
