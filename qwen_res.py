import re
import ollama


def ask_ai(prompt):
  response = ollama.chat(
      model='qwen3:4b',
      messages=[
          {
              'role': 'system',
              'content': (
                  'You are a direct assistant. Answer immediately and'
                  ' concisely.'
              ),
          },
          {'role': 'user', 'content': prompt},
      ],
  )

  raw_output = response['message']['content']

  # This strips out the <think>...</think> block automatically
  clean_output = re.sub(
      r'<think>.*?</think>', '', raw_output, flags=re.DOTALL
  ).strip()
  return clean_output


# Example usage in your main script:
if __name__ == '__main__':
  reply = ask_ai('hello')
  print(reply)