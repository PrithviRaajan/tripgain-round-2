import requests
from bs4 import BeautifulSoup
import os
from cerebras.cloud.sdk import Cerebras

client = Cerebras(api_key=os.environ.get("CEREBRAS_API_KEY"))

def call_llm(content: str) -> str:
    stream = client.chat.completions.create(
        messages=[
            {"role": "system", "content": "You are an analytical summarizer"},
            {"role": "user", "content": content}
        ],
        model="llama-3.3-70b",
        stream=True,
        max_completion_tokens=2048,
        temperature=0.2,
        top_p=1
    )
    output = ""
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            output += chunk.choices[0].delta.content
    return output.strip()

urls = [
    "https://en.wikipedia.org/wiki/Artificial_intelligence",
    "https://www.bbc.com/news/technology",
    "https://edition.cnn.com/business"
]

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/121.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
}

file_path = 'summary_output.txt'
with open(file_path, 'w') as f:
    pass  
for url in urls:
    print(f"\n🌐 Fetching: {url}")
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"⚠️ Skipping {url} (status: {response.status_code})")
            continue
    except Exception as e:
        print(f"⚠️ Error fetching {url}: {e}")
        continue

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "noscript"]):
        tag.extract()

    text = " ".join(soup.stripped_strings)
    clean_text = text[:20000]

    prompt = f"""
You are an analytical summarizer. Read the following webpage content and produce:
1. A concise summary in 3–5 bullet points.
2. One single-line analytical insight that interprets the trend or theme in the content.

Webpage content:
{clean_text}

Respond ONLY in the following exact format:
Summary:
• <point 1>
• <point 2>
• <point 3>
• <point 4>
• <point 5>
Insight:
<single-line insight>
"""

    print("🧠 Generating summary via Cerebras...")
    result_text = call_llm(prompt)

    print(result_text)
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(f"\n\n--- Summary for {url} ---\n")
        f.write(result_text)
        f.write("\n")

    print(f"✅ Output for {url} saved to summary_output.txt")
