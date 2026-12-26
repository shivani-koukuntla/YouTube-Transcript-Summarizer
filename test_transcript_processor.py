from app.transcript_processor import YouTubeTranscriptProcessor

VIDEO_URL = "https://www.youtube.com/watch?v=ieyLUxtwch4"

processor = YouTubeTranscriptProcessor()

result = processor.process_video(
    VIDEO_URL,
    target_lang="en"
)

print("\n========== RESULT ==========")
print("Original language:", result["original_language"])
print("Detected language:", result["detected_language"])
print("Translation performed:", result["translation_performed"])

print("\nOriginal transcript:")
print(result["text"][:500])

print("\nEnglish translation:")
print(result["translated_text"][:500])