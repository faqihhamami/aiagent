import psutil
import time
import os
import requests
import pandas as pd
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"

FOLDER = "aiagent"
os.makedirs(FOLDER, exist_ok=True)

def ask_llm(context_rows):
    prompt = f"""
Berikut data penggunaan CPU (%) dan RAM (%) dalam beberapa menit terakhir:
{context_rows}

Berikan insight singkat (1 kalimat):
- apakah ada lonjakan?
- apakah stabil?
- apakah perlu perhatian?

Jawab singkat saja.
"""
    try:
        res = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            }
        )
        return res.json()["response"].strip()
    except:
        return "LLM error"

def get_system_stats():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    return cpu, ram

while True:
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    file_path = os.path.join(FOLDER, f"{date_str}.csv")

    cpu, ram = get_system_stats()

    # load previous data (kalau ada)
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
    else:
        df = pd.DataFrame(columns=["time", "cpu", "ram", "insight"])

    # ambil 5 baris terakhir buat context AI
    recent = df.tail(5)[["time", "cpu", "ram"]].to_string(index=False)

    insight = ask_llm(recent)

    new_row = {
        "time": time_str,
        "cpu": cpu,
        "ram": ram,
        "insight": insight
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(file_path, index=False)

    print(f"[{time_str}] CPU: {cpu}% | RAM: {ram}%")
    print("Insight:", insight)
    print("-" * 50)

    time.sleep(60)