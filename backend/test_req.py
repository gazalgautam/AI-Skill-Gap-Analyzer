import requests

url = "http://127.0.0.1:5000/api/analyze-resume"
data = {"target_role": "Frontend Developer"}
files = {"file": ("test.txt", "This is a test resume content.")}

try:
    response = requests.post(url, data=data, files=files)
    print(f"Status: {response.status_code}")
    print(response.text)
except Exception as e:
    print(e)
