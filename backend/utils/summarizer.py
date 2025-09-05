from transformers import pipeline
import openai
import os

# Initialize BART summarizer once
bart_summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# Get OpenAI API key from environment
openai.api_key = os.getenv("OPENAI_API_KEY")

def summarize_with_bart(text: str, max_len=200, min_len=50) -> str:
    summary = bart_summarizer(text, max_length=max_len, min_length=min_len, do_sample=False)
    return summary[0]["summary_text"]

def summarize_with_gpt3(text: str, max_tokens=200) -> str:
    response = openai.Completion.create(
        engine="text-davinci-003",
        prompt=f"Summarize this text:\n{text}",
        max_tokens=max_tokens,
        temperature=0.5
    )
    return response.choices[0].text.strip()

