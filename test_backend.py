import urllib.request
import json
import http.cookiejar

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def api(label, url, data=None, method=None):
    try:
        headers = {'Content-Type': 'application/json', 'User-Agent': 'MediPredict/1.0'}
        m = method or ('POST' if data is not None else 'GET')
        req = urllib.request.Request(url, method=m,
              data=json.dumps(data).encode() if data is not None else None, headers=headers)
        resp = opener.open(req, timeout=10)
        body = json.loads(resp.read().decode())
        print(f'[PASS {resp.status}] {label}')
        print(f'  -> {json.dumps(body)[:300]}')
        return body
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f'[FAIL {e.code}] {label}')
        try:
            print(f'  -> {json.loads(body)}')
        except:
            print(f'  -> {body[:150]}')
    except Exception as ex:
        print(f'[ERROR] {label}: {ex}')

print('=' * 55)
print('  MEDIPREDICT AI - BACKEND FULL API TEST')
print('=' * 55)

print('\n--- STEP 1: Login ---')
r = api('POST /api/auth/login',
    'http://localhost:5000/api/auth/login',
    data={'email': 'balarambalu640@gmail.com', 'password': 'MediPredict@123'})

print('\n--- STEP 2: Get Current User (authenticated) ---')
api('GET /api/auth/user', 'http://localhost:5000/api/auth/user')

print('\n--- STEP 3: Prediction History ---')
hist = api('GET /api/predictions/history', 'http://localhost:5000/api/predictions/history')

print('\n--- STEP 4: Run AI Prediction ---')
pred = api('POST /api/predictions/predict',
    'http://localhost:5000/api/predictions/predict',
    data={
        'patient_name': 'Test Patient',
        'age': 52,
        'gender': 'Male',
        'blood_pressure': 148,
        'cholesterol': 255,
        'glucose': 135,
        'bmi': 30.2,
        'tumor_size': 1.8,
        'bilirubin': 1.1,
        'alkaline_phosphatase': 105,
        'blood_urea': 38,
        'serum_creatinine': 1.2,
        'symptoms': ['chest_pain', 'fatigue', 'dizziness', 'excessive_thirst']
    })

if pred and isinstance(pred, dict) and 'id' in pred:
    pred_id = pred['id']
    print('\n--- STEP 5: Fetch Single Prediction Result ---')
    api('GET /api/predictions/history/' + pred_id,
        'http://localhost:5000/api/predictions/history/' + pred_id)

print('\n--- STEP 6: Logout ---')
api('GET /api/auth/logout', 'http://localhost:5000/api/auth/logout', method='GET')

print('\n--- STEP 7: Confirm Unauthenticated After Logout ---')
api('GET /api/auth/user (should be 401)', 'http://localhost:5000/api/auth/user')

print('\n' + '=' * 55)
print('  ALL BACKEND TESTS COMPLETED')
print('=' * 55)
