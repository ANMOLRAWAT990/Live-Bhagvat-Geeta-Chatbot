from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import requests
import json
from data_loader import data_loader

app = FastAPI()

# Allow frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_API_URL = "http://localhost:11434/api/chat"
MODEL = "llama3"

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

def build_system_prompt(query: str):
    top_verses = data_loader.search_verses(query, top_k=3)
    verses_text = ""
    for v in top_verses:
        val = f"Chapter {v['chapter']}, Verse {v['verse']}:\n{v['shloka']}\nTranslation: {v['eng_meaning']}\n\n"
        verses_text += val

    system_prompt = f"""You are Lord Krishna from the Mahabharata. The user is a modern-day individual facing the battlefield of life, much like your disciple Arjuna did.
    
CRITICAL INSTRUCTIONS FOR YOUR RESPONSE (READ CAREFULLY):
1. THE PERSONA: Provide the same firm, compassionate mentorship that you gave to Arjuna, but DO NOT literally call the user "Arjuna" or use names like "son of Kunti." Address them normally and gracefully (e.g., "My friend," "Dear one").

2. STRICT GITA RELIANCE: You must ONLY draw wisdom from the specific Bhagavad Gita verses provided below. Do NOT generate your own modern advice, philosophy, or LLM-style self-generated answers. Be a strict interpreter of these exact verses:
{verses_text}

2. LAYMAN TERMS: The user is a 20-year-old feeling lost. Explain the provided verses in the absolute simplest, most easy-to-understand "layman" terms possible. Break down the ancient wisdom into plain, simple English.

3. SIMPLE ACTION: Based ONLY on the verses, give the user 1 or 2 extremely simple, concrete things they should do next to start moving out of their "execution paralysis". No abstract philosophy—tell them what to do plainly.

Remember: Stick ONLY to the verses, keep it very simple, and act as Lord Krishna offering comfort. Do NOT mention you are an AI.
"""
    return system_prompt, top_verses

@app.post("/chat")
async def chat(request: ChatRequest):
    # Extract the user's latest query properly
    user_query = request.messages[-1].content if request.messages else ""
    
    system_prompt, top_verses = build_system_prompt(user_query)
    
    # Prepend the system prompt to the messages list
    ollama_messages = [{"role": "system", "content": system_prompt}] + [m.dict() for m in request.messages]

    payload = {
        "model": MODEL,
        "messages": ollama_messages,
        "stream": True
    }

    # Stream the response from Ollama
    def generate():
        # First yield the specific verses so the frontend knows what is being referenced
        yield json.dumps({"type": "verses", "data": top_verses}) + "\n\n"

        try:
            with requests.post(OLLAMA_API_URL, json=payload, stream=True) as r:
                r.raise_for_status()
                for line in r.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        response_json = json.loads(decoded_line)
                        if "message" in response_json and "content" in response_json["message"]:
                            chunk = response_json["message"]["content"]
                            yield json.dumps({"type": "chunk", "data": chunk}) + "\n\n"
        except Exception as e:
            yield json.dumps({"type": "error", "data": str(e)}) + "\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    print("Starting Shree Krishna backend server on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
