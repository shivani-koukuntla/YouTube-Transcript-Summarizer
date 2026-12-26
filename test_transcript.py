
from youtube_transcript_api import YouTubeTranscriptApi

VIDEO_ID = "ieyLUxtwch4"

api = YouTubeTranscriptApi()

try:
    print("Fetching available transcripts...")

    transcript_list = api.list(VIDEO_ID)

    print("Finding Italian transcript...")

    italian = transcript_list.find_transcript(["it"])

    print("Fetching ORIGINAL Italian transcript...")

    result = italian.fetch()

    italian_text = " ".join(segment.text for segment in result)

    print("\nSUCCESS!")
    print("Language:", italian.language)
    print("Characters:", len(italian_text))
    print("\nFirst 500 characters:")
    print(italian_text[:500])

except Exception as e:
    print("\nFAILED")
    print("Error:", type(e).__name__)
    print(str(e))
