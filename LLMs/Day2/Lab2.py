from pathlib import Path
import ollama
MODEL = "llama3.2"
DATA = Path(__file__).parent 



def ask(prompt, system=None, temperature=0.7):
    """Send one prompt to the model and return the answer as text."""

    messages = []

    if system:
        messages.append({"role": "system", "content": system})

    messages.append({"role": "user", "content": prompt})

    response = ollama.chat(
        model=MODEL,
        messages=messages,
        options={"temperature": temperature}
    )

    return response.message.content


# Exercise 1
# r = ask("Write about bikes")

# r = ask(
#     "Write exactly 3 short and useful cycling tips "
#     "for beginners. Use a numbered list. "
#     "Each tip should be one sentence."
# )

# print(r)

# Exercise 2

# r = ask("Can I rent a bike for my 10-year-old?")
# print(r)
# r = ask("Can I rent a bike for my 10-year-old?", system="You are a friendly support agent for Brightline Bikes, a bike rental shop. Answer in at most 2 sentences.")
# print(r)

# Exercise 3
# Give the model the facts. Read brightline/rental_prices.txt into a string. Put it in the prompt
# between ### markers, and ask how much an e-bike costs for 3 days. Check the answer yourself
# with the price list.
# Expected: The right answer is 3 × 35 = 105 euro, minus 15 % = 89.25 euro. Small models often
# forget the discount: check every number.

rental_prices = (DATA / "brightline" / "rental_prices.txt").read_text()
# r = ask(
#     f"""Here is the rental price list:
# ###
# {rental_prices}
# ###

# How much does an e-bike cost for 3 days?"""
# )

# print(r)

# Exercise 4
# Output format. With the same price list, ask for: a) the four bike types as a bullet list, b) a
# Markdown table with bike type and price per day, c) only the cheapest bike type, one word.
# Expected: A bullet list, a table and one word: 'Kids' (kids bike, 8 euro).

# r = ask(
#     f"""Here is the rental price list:

# ###
# {rental_prices}
# ###

# Please provide three separate outputs:

# a) List the four bike types as a bullet list.

# b) Create a Markdown table with two columns:
# bike type and price per day.

# c) Write only the cheapest bike type.
# Use exactly one word."""
# )

# print(r)



