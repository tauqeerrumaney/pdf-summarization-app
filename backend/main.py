from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import PyPDF2
from transformers import BartTokenizer, pipeline
import openai
import os
import io

app = FastAPI()

# CORS middleware for cross-origin requests
origins = ["http://localhost:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize summarizer
tokenizer = BartTokenizer.from_pretrained("facebook/bart-large-cnn")
bart_summarizer = pipeline(
    "summarization",
    model="facebook/bart-large-cnn",
    tokenizer=tokenizer
)

openai.api_key = os.getenv("OPENAI_API_KEY")

def extract_pdf_text(pdf_bytes: bytes) -> str:
    pdf_stream = io.BytesIO(pdf_bytes)
    reader = PyPDF2.PdfReader(pdf_stream)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.strip()

def translate_to_english(text: str) -> str:
    """
    Translates input text to English using OpenAI's GPT API.
    """
    prompt = f"Translate the following text to English:\n\n{text}"
    try:
        response = openai.Completion.create(
            engine="text-davinci-003",
            prompt=prompt,
            max_tokens=2048,
            temperature=0.3
        )
        translated = response.choices[0].text.strip()
        return translated
    except Exception as e:
        print(f"Translation error: {e}")
        return text  # Fallback: use the original text if translation fails

def chunk_text_by_sentences(text: str, max_tokens: int = 800):
    import re
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    chunks = []
    current_chunk = []
    current_tokens = 0
    for sentence in sentences:
        sentence_tokens = len(tokenizer.encode(sentence, add_special_tokens=False))
        if current_tokens + sentence_tokens > max_tokens and current_chunk:
            chunk_text = '. '.join(current_chunk) + '.'
            chunks.append(chunk_text)
            current_chunk = [sentence]
            current_tokens = sentence_tokens
        else:
            current_chunk.append(sentence)
            current_tokens += sentence_tokens
    if current_chunk:
        chunk_text = '. '.join(current_chunk) + '.'
        chunks.append(chunk_text)
    return chunks

def summarize_with_bart(text: str) -> str:
    # Translate to English
    english_text = translate_to_english(text)
    token_count = len(tokenizer.encode(english_text, add_special_tokens=True))
    if token_count <= 800:
        try:
            result = bart_summarizer(english_text, max_length=200, min_length=30, do_sample=False)
            return result[0]['summary_text']
        except Exception:
            pass
    chunks = chunk_text_by_sentences(english_text, max_tokens=800)
    if not chunks:
        return "Unable to process the document."
    summaries = []
    for chunk in chunks:
        try:
            chunk_tokens = len(tokenizer.encode(chunk, add_special_tokens=True))
            if chunk_tokens > 1000:
                sub_chunks = chunk_text_by_sentences(chunk, max_tokens=800)
                for sub_chunk in sub_chunks:
                    result = bart_summarizer(sub_chunk, max_length=150, min_length=20, do_sample=False)
                    summaries.append(result['summary_text'])
            else:
                result = bart_summarizer(chunk, max_length=150, min_length=20, do_sample=False)
                summaries.append(result['summary_text'])
        except Exception as e:
            summaries.append(f"[Summary unavailable for section]")
    combined_summary = " ".join(summaries)
    combined_tokens = len(tokenizer.encode(combined_summary, add_special_tokens=True))
    if combined_tokens > 800:
        try:
            final_result = bart_summarizer(
                combined_summary,
                max_length=300,
                min_length=50,
                do_sample=False
            )
            return final_result['summary_text']
        except Exception:
            return combined_summary[:2000] + "..." if len(combined_summary) > 2000 else combined_summary
    return combined_summary

def summarize_with_gpt3(text: str) -> str:
    english_text = translate_to_english(text)
    try:
        response = openai.Completion.create(
            engine="text-davinci-003",
            prompt=f"Please summarize the following text:\n\n{english_text}",
            max_tokens=300,
            temperature=0.3
        )
        return response.choices.text.strip()
    except Exception as e:
        return f"Error with GPT-3 summarization: {str(e)}"

@app.post("/summarize/")
async def summarize_pdf(file: UploadFile = File(...), model: str = Form("bart")):
    try:
        if not file.filename.lower().endswith('.pdf'):
            return JSONResponse(content={"error": "Please upload a PDF file"}, status_code=400)
        contents = await file.read()
        text = extract_pdf_text(contents)
        if not text or len(text.strip()) < 10:
            return JSONResponse(content={"error": "No meaningful text found in PDF"}, status_code=400)
        if len(text) > 50000:
            text = text[:50000] + "..."
        if model.lower() == "bart":
            summary = summarize_with_bart(text)
        elif model.lower() == "gpt3":
            summary = summarize_with_gpt3(text)
        else:
            return JSONResponse(content={"error": "Invalid model selected. Choose 'bart' or 'gpt3'"}, status_code=400)
        return JSONResponse(content={
            "summary": summary,
            "original_length": len(text),
            "model_used": model.lower()
        })
    except Exception as e:
        return JSONResponse(content={"error": f"Processing error: {str(e)}"}, status_code=500)

@app.get("/")
def root():
    return {"message": "PDF Summarization API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "models": ["bart", "gpt3"]}
