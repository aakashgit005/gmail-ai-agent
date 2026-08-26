from google import genai

client = genai.Client()

response = client.models.generate_content(
  model="gemini-3.7-flash",
    contents="Explain what Gmail is in one simple sentence."
)

print("Gemini response:")
print(response.text)