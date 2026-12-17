import ollama

test_message = "are u fine"

print(f"Sending custom message: '{test_message}'\n")

response = ollama.chat(
    model="qwen3:4b",
    messages=[
        {
            "role": "system",
            "content": (
                "You are JARVIS, a friendly and intelligent personal AI"
                " assistant. You understand Tamil, English, and Tanglish"
                " (Tamil written using English letters). LANGUAGE RULES: If"
                " the user speaks Tamil, reply in natural conversational"
                " Tamil using Tamil script. If the user speaks Tanglish,"
                " reply in natural Chennai-style Tanglish using English"
                " letters. If the user speaks English, reply in English. Keep"
                " answers concise, usually one or two sentences."
            ),
        },
        {"role": "user", "content": test_message},
    ],
)

print("--- CLEAN REPLY ---")
print(response.message.content)