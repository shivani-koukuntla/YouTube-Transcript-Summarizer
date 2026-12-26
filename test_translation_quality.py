from app.transcript_processor import YouTubeTranscriptProcessor

processor = YouTubeTranscriptProcessor()

italian_text = """
Ciao, sono Katy. E tu?
Piacere!
Come ti chiami?
Mi chiamo Marco.
Dove abiti?
Abito a Roma.
"""

result = processor.translate_text(
    italian_text,
    source="it",
    target="en"
)

print("Italian:")
print(italian_text)

print("\nEnglish:")
print(result)