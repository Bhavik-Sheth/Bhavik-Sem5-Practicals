import urllib.request, json

url = 'https://labs.vocareum.com/util/vcprojapi.php?t=get_student_test_report&asnid=5579579&userid=5240598&reviewerid=5240598&tide=0'
cookies = 'voctestcookie=1;' # let us check with cookies if needed, or send GET/POST
req = urllib.request.Request(url, data=b'', method='POST')
try:
    with urllib.request.urlopen(req) as resp:
        print(resp.read().decode('utf-8'))
except Exception as e:
    print('Error:', e)
