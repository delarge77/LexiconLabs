import ollama 

r = ollama.chat(model="llama3.2", messages=[{"role":"user", "content":"say hello!"}])
print(r.message.content)