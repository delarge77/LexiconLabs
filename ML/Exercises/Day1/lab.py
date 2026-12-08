from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

DATA = Path(__file__).parent
df = pd.read_csv(DATA / "apartments.csv")

# 1
# print(sklearn.__version__)  
# print(pd.__version__)

# 2
# print(df.head())
# print(df.shape)

# 3
# print(df.describe().round(2))

# 4
# print(df.groupby('district')['price_kr']
#       .mean().round(2)
#       .sort_values(ascending=False)
#       )

# 5 
# Answer: Labal Y -  price_kr
# Three features (X): area_m2, rooms, district
# Regression - Because we want to predict a continuous numeric value in Swedish crownds

# 6
# For each case, say if it's supervised or unsupervised, and if supervised, regression or classification.
# a) Guess tomorrow's temperature - supervised regression
# b) Sort emails into spam / not spam - supervised classification
# c) Find groups of similar customers, without any labels - unsupervised
# d) Guess how many minutes a delivery will take - supervised regression
# e) Decide if a photo shows a cat or a dog - supervised classification
# f) Find unusual bank transactions without knowing which ones are fraud - unsupervised

############################################# note ############################################
# Uma regra para memorizar
# Supervised Learning
# Temos dados com respostas conhecidas.
# Regression
# Prevê números (preço, temperatura, tempo).
# Classification
# Prevê categorias (spam, não spam, gato, cachorro).
# Unsupervised Learning
# Não temos labels. O modelo procura padrões.
# - Clustering → encontra grupos.
# - Anomaly Detection → encontra comportamentos incomuns.
# Minha dica para a prova: quando encontrar palavras como how many, how much, price, temperature ou minutes, pense primeiro em Regression.
# Quando encontrar which category, yes/no, spam/not spam, pense em Classification.
# E quando encontrar without labels, pense em Unsupervised Learning.


# 7
# plt.scatter(df['area_m2'], df['price_kr'])
# plt.xlabel("Area (m²)")
# plt.ylabel("Price (SEK)")
# plt.title("Apartment Size vs Price")
# plt.show()
# There is a positive relationship between apartment size and price. Bigger apartments generally cost more, 
# but there is a lot of spread in the data. This means that apartment size is not the only factor affecting the price.

# 8
# x = df[["area_m2"]]
# y = df["price_kr"]
# model = LinearRegression()
# model.fit(x, y)
# print(model.coef_)
# print(model.intercept_)

# 9
# new_apartment = pd.DataFrame({
#     "area_m2": [70]
# })
# prediction = model.predict(new_apartment)
# print("Predicted price:", prediction[0], "SEK")

# 10
# new_apartments = pd.DataFrame({
#     "area_m2": [30, 70, 120]
# })

# prediction = model.predict(new_apartments)
# print("Predicted prices:", prediction)
# print(prediction[2] - prediction[1])

# 11
# x = df[["area_m2", "distance_center_km"]]
# y = df["price_kr"]
# model = LinearRegression()
# model.fit(x, y)
# new_apartments = pd.DataFrame({
#     "area_m2": [70, 70],
#     "distance_center_km": [1, 8]
# })
# prediction = model.predict(new_apartments)
# print("Prediction", prediction)

# Calculate the difference
# difference = prediction[0] - prediction[1]
# print("Price difference:", difference, "SEK")




