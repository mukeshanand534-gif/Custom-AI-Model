import ollama

print("Sending request to Ollama...")

try:
  response = ollama.chat(
      model="qwen3:4b", messages=[{"role": "user", "content": "hello"}]
  )
  print("SUCCESS!")
  print("Response type:", type(response))
  print("Message object:", response.message)
  print("Raw Content:", repr(response.message.content))

except Exception as e:
  print("ERROR:", e)