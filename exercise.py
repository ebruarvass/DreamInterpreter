import requests

api_key="AIzaSyA6fVKD14A_83W7GQjhIyaThMRyUquxSSM"
api_url=f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"

def gemini_soru_sor(soru):
    headers={
        'Content-Type': 'application/json'

    }
    data={
        "contents" : [{
            "parts" : [{"text":soru}]
        }]

    }

    try:
        response = requests.post(api_url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()['candidates'][0]['content']['parts'][0]['text']
    except requests.exceptions.RequestException as e:
        return f"Hata oluştu{e}"


soru=input("istediğini sorabilirsin: ")
yanit=gemini_soru_sor(soru)
print(yanit)