#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests

url = "http://localhost:8000/diabetes-rag/invoke"
payload = {"input": {"question": "¿Qué dice la guía SEMERGEN sobre el tratamiento?"}}

print("Enviando consulta...\n")
response = requests.post(url, json=payload)

if response.status_code == 200:
    data = response.json()
    answer = data.get('output', {}).get('answer', '')
    print("RESPUESTA:")
    print("=" * 80)
    print(answer)
    print("=" * 80)
    if "Fuentes consultadas" in answer or "📚" in answer:
        print("\n✅ Las fuentes SÍ aparecen")
    else:
        print("\n❌ Las fuentes NO aparecen")
else:
    print(f"Error {response.status_code}")
