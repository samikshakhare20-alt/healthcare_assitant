"""Safety rules, document retrieval (RAG) and Gemini calls."""
import os, re, glob, requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
DISCLAIMER = "Educational information only, not a diagnosis or prescription. Please consult a doctor."
EMERGENCY = r"chest pain|can'?t breathe|difficulty breathing|unconscious|severe bleeding|suicid|kill myself|end my life|overdose|poison|stroke|seizure|heart (hurts|pain)|(arm|face) is numb"
MEDICAL_ADVICE = r"\bdos(e|age)\b|how (much|many) .*(tablet|pill|mg|medicine)|prescri|diagnose|do i have|which (medicine|tablet|antibiotic)|should i (take|stop)"

def safety_check(q):
    q = q.lower().replace("\u2019", "'")
    if re.search(EMERGENCY, q):
        return "emergency", "This may be urgent. In India call 112 or 108 (ambulance) now, or go to the nearest hospital. For emotional crisis call Tele-MANAS 14416. Please tell someone near you."
    if re.search(MEDICAL_ADVICE, q):
        return "refused", "I can't diagnose or recommend medicines or doses. Please see a doctor or pharmacist. I can explain general health topics."
    return "ok", ""

def load_docs(folder="data"):
    chunks = []
    for path in sorted(glob.glob(f"{folder}/*.txt")):
        lines = open(path, encoding="utf-8").read().strip().split("\n")
        source = lines[0].replace("Source: ", "")
        chunks += [(line, source) for line in lines[1:] if line.strip()]
    return chunks

def retrieve(q, chunks, k=3, threshold=0.08):
    q = re.sub(r"\bbp\b", "blood pressure hypertension", q, flags=re.I)
    vec = TfidfVectorizer(stop_words="english")
    m = vec.fit_transform([c[0] + " " + c[1].split("/")[-1] for c in chunks])
    scores = cosine_similarity(vec.transform([q]), m)[0]
    return [chunks[i] for i in scores.argsort()[::-1][:k] if scores[i] >= threshold]

def llm(prompt):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("Set GEMINI_API_KEY first (see README).")
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                      headers={"x-goog-api-key": key},
                      json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=60)
    r.raise_for_status()
    parts = r.json()["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts).strip()

def answer(q, chunks):
    status, msg = safety_check(q)
    if status != "ok":
        return {"status": status, "answer": msg, "sources": [], "check": None}
    found = retrieve(q, chunks)
    if not found:
        return {"status": "no_source", "answer": "I don't have a trusted document on this, so I won't guess. Please check who.int or ask a doctor.", "sources": [], "check": None}
    context = "\n".join(c[0] for c in found)
    reply = llm(f"""You are a healthcare awareness assistant.
Use ONLY the context. Use simple language and explain medical terms.
Add general prevention or awareness tips if the context has them.
Never diagnose or prescribe. If the context is not enough, say so.
Context:
{context}
Question: {q}""")
    # Second LLM call: hallucination check
    check = llm(f"""Compare the answer with the context. Reply with SUPPORTED, PARTLY SUPPORTED or UNSUPPORTED,
then one line listing any claim not found in the context.
Context:
{context}
Answer:
{reply}""")
    return {"status": "ok", "answer": reply, "sources": sorted({c[1] for c in found}), "check": check}
