import requests
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

r = requests.post('http://localhost:8000/diabetes-rag/invoke', 
                  json={'input': {'question': '¿Qué es la metformina?'}})

answer = r.json()['output']['answer']
print(answer)
