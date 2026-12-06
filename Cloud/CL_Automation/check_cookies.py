import sqlite3, os, shutil, tempfile

for prof in ['Profile 2', 'Default', 'Profile 4']:
    cookie_file = rf'C:\Users\Bhavik Sheth\AppData\Local\Google\Chrome\User Data\{prof}\Network\Cookies'
    if os.path.exists(cookie_file):
        tmp = tempfile.mktemp()
        try:
            shutil.copy2(cookie_file, tmp)
            con = sqlite3.connect(tmp)
            cur = con.cursor()
            cur.execute("SELECT host_key, name, path, is_secure, expires_utc FROM cookies WHERE host_key LIKE '%instructure.com%'")
            rows = cur.fetchall()
            print(f"=== {prof}: {len(rows)} cookies found ===")
            for r in rows:
                print(r[0], r[1])
            con.close()
            os.remove(tmp)
        except Exception as e:
            print(prof, e)
