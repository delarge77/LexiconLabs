import ollama 
MODEl = "llama3.2"

hello = ollama.chat(model=MODEl, messages=[{"role":"user", "content":"say hello!"}])

import ollama

MODEL = "llama3.2"

# response = ollama.chat(
#     model=MODEL,
#     messages=[
#         {
#             "role": "user",
#             "content": "Explain what a large language model is in two sentences."
#         }
#     ]
# )

# text = response.message.content

# # Print the answer
# print("Answer:", text)

# # Count tokens
# print("Tokens in the prompt:", response.prompt_eval_count)
# print("Tokens in the answer:", response.eval_count)

# # Count words
# word_count = len(text.split())
# print("Words in the answer:", word_count)

# # Calculate tokens per word
# tokens_per_word = response.eval_count / word_count
# print("Tokens per word:", round(tokens_per_word, 2))

def ask(prompt: str, temperature=0.7):
    response = ollama.chat(
    model=MODEL,
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ],
    options={"temperature":temperature}
)
    return response.message.content

# answer = ask("Say hello in portuguese, swedish and english", temperature=0.2)
# print(answer)

# bike_shop_name = ask("Suggest one name for a new bike shop. Answer with the name only.", temperature=1.5)
# print(bike_shop_name)

# teaching = ask("My name is Alex")
# learning = ask("What is my name?")

# print(teaching, learning)

# answer = ask("What is the newest version of Python you know about ? ")
# print(answer)

# answer = ask("What happened in the news yesterday?")
# print(answer)

answer = ask("How many times does the letter r appear in the word strawberry?")
print(answer)