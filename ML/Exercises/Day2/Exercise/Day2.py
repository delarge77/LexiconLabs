from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error

from sklearn.linear_model import LinearRegression
from sklearn.metrics import root_mean_squared_error, r2_score

from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix

from sklearn.metrics import classification_report

from sklearn.tree import DecisionTreeRegressor

DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")
churn = pd.read_csv(DATA / "churn.csv")

# Videos:
# https://www.youtube.com/watch?v=Gv9_4yMHFhI
# https://www.youtube.com/watch?v=HVXime0nQeI
# https://www.youtube.com/watch?v=4b5d3muPQmA

############################################################ EXERCISE 1 #################################################################
# Apartments
# x contém as características dos apartamentos.
x_apartments = apartments.drop(columns=["price_kr"])

# y contém os preços que queremos prever.
y_apartments = apartments["price_kr"]

# transforma a coluna district em colunas numéricas:
x_apartments_apartments = pd.get_dummies(x_apartments, columns=["district"])

# 80% dos dados vão para treinamento.
# 20% vão para teste.
# random_state=42 mantém a divisão reproduzível.
x_train, x_test, y_train, y_test = train_test_split(x_apartments_apartments, y_apartments, test_size=0.2, random_state=42)

# Preparar o dataset churn
# Aqui fazemos algo semelhante, mas existe uma diferença importante: utilizamos stratify.
# Churn
x_churned = churn.drop(columns=["churned", "customer_id"])
y_churned = churn["churned"]
x_churned = pd.get_dummies(x_churned)

# Por que stratify=y_churn?
# Porque queremos preservar aproximadamente a mesma proporção de clientes que 
# cancelaram e não cancelaram tanto no treinamento quanto no teste.
# Isso é especialmente importante quando temos classes desbalanceadas.

x_train_churned, x_test_churned, y_train_churned, y_test_churned = train_test_split( 
    x_churned, y_churned, 
    test_size=0.2, 
    random_state=42, 
    stratify=y_churned
    )

# O DummyRegressor é um modelo muito simples.
# Ele não aprende relações entre área, distância, número de quartos 
# ou qualquer outra característica.
# Ele simplesmente calcula a média dos preços no conjunto de treinamento e 
# prevê esse mesmo valor para todos os apartamentos.

# Baseline Model
baseline = DummyRegressor()
baseline.fit(x_train, y_train)
predictions = baseline.predict(x_test)

# fit() calcula a média dos preços de treinamento.
# predict() utiliza essa média para todos os apartamentos do teste.

# Avaliar com MAE
# Agora precisamos descobrir o quanto nossas previsões erram, em média.
# Para isso usamos mean_absolute_error.
mae = mean_absolute_error(y_test, predictions)
print("Baseline MAE:", mae)

# O Baseline é nosso ponto de partida. Quando criarmos um modelo de Machine Learning mais avançado, 
# precisaremos comparar seu MAE com o MAE do baseline.
# Se nosso modelo avançado não conseguir um erro menor, talvez ele não esteja 
# trazendo nenhuma melhoria real.

# Baseline MAE: 764625.0
# O que esse resultado significa?
# O modelo sempre prevê o preço médio dos apartamentos do conjunto de treino, independentemente das 
# características de cada apartamento.
# O MAE de 764.625 kr significa que, em média, essas previsões ficam a 764.625 kr de distância dos preços reais 
# no conjunto de teste.
# Por que fazemos esse baseline?
# Porque ele será nossa referência. Quando criarmos um modelo de Machine Learning de verdade, queremos que ele tenha 
# um MAE menor que 764.625 kr.
# Ou seja: quanto menor o MAE, melhor o modelo está fazendo suas previsões.


############################################################ EXERCISE 2 #################################################################

# LinearRegression() cria o modelo.
linearRegression = LinearRegression()
# fit() treina o modelo usando os dados de treinamento.
linearRegression.fit(x_train, y_train)
# Agora o modelo utiliza as características dos apartamentos que ficaram separados para teste e tenta prever seus preços.
predictions = linearRegression.predict(x_test)

# Calcule as métricas
mae = mean_absolute_error(y_test, predictions)
rmse = root_mean_squared_error(y_test, predictions)
r2 = r2_score(y_test, predictions)

print("MAE:", mae)
print("RMSE:", rmse)
print("R²:", r2)

# Melhoria no MAE
# O novo modelo tem um erro médio aproximadamente 4 vezes menor que o baseline.
# Isso significa que a regressão linear consegue aprender relações entre as características dos apartamentos e seus preços, 
# enquanto o DummyRegressor simplesmente prevê a média para todos.

############################################################ EXERCISE 3 #################################################################
# Our model’s price estimates are, on average, about 189,000 SEK away from the actual selling prices of apartments. 
# In other words, if the model estimates an apartment at 3 million SEK, its prediction is 
# typically off by around 189,000 SEK.

############################################################ EXERCISE 4 #################################################################

# Create baseline classifier
dummy = DummyClassifier(strategy="most_frequent")
# Train the model
dummy.fit(x_train_churned, y_train_churned)
# Make Predictions
predictions_churned = dummy.predict(x_test_churned)
# Calculate accuracy 
accuracy = accuracy_score(y_test_churned, predictions_churned)

print("Accuracy: ", accuracy)

############################################################ EXERCISE 5 #################################################################

# Create the model
logisticRegressionModel = LogisticRegression(max_iter=1000)
# Train the model
logisticRegressionModel.fit(x_train_churned, y_train_churned)
# Make predictions
predictions = logisticRegressionModel.predict(x_test_churned)
# print confusion matrix
cm = confusion_matrix(y_test_churned, predictions)
print("Confusion Matrix", cm)


# 163 - TN - Previu 0 e era 0
# 4 - FP - Previu 1, mas era 0
# 24 - FN - Previu 0, mas era 1
# 9 - TP - Previu 1 e era 1

# O que significam essas quatro siglas?
# Imagine que 1 significa que o cliente cancelou e 0 significa que continuou.
# Sigla	Significado	Explicação
# TN	True Negative	Previu que não cancelaria e acertou.
# FP	False Positive	Previu cancelamento, mas o cliente continuou.
# FN	False Negative	Previu que continuaria, mas o cliente cancelou.
# TP	True Positive	Previu cancelamento e acertou.

# Uma maneira fácil de memorizar:
# - True = acertou.
# - False = errou.
# - Positive = previu 1 (cancelamento).
# - Negative = previu 0 (continuação).

# - Innterpretando os resultados
# - TN = 163: identificou corretamente 163 clientes que continuaram.
# - FP = 4: alertou sobre 4 clientes que, na realidade, continuaram.
# - FN = 24: deixou escapar 24 clientes que cancelaram.
# - TP = 9: conseguiu identificar corretamente 9 clientes que cancelaram.

############################################################ EXERCISE 6 #################################################################

report = classification_report(y_test_churned, predictions)
print("Report:",report)

############################################################ EXERCISE 7 #################################################################

# Get churn probabilities
probabilities = logisticRegressionModel.predict_proba(x_test_churned) # predict_proba() calcula a probabilidade de cada classe

# Get probability of churn (class 1)
churn_probabilities = probabilities[:,1] # Seleciona a probabilidade de cancelamento (1) para cada cliente.

# Apply threshold of 0.3
predictions_03 = (churn_probabilities >= 0.3).astype(int) # >= 0.3 verifica quais clientes atingiram nosso novo limite.
# astype(int) transforma os resultados em números inteiros 0 e 1.

# Confusion matrix
cm_03 = confusion_matrix(y_test_churned, predictions_03)
print("Confusion Matrix:", cm_03)

# Classification report
report_03 = classification_report(y_test_churned, predictions_03)
print(report_03)

############################################################ EXERCISE 8 #################################################################
# Esse exercício demonstra um conceito muito importante em Machine Learning: Overfitting (sobreajuste).

# Vamos entender o que o exercício pede e depois ver o código em Python.
# 1. O que é Overfitting?
# Overfitting acontece quando um modelo aprende tão bem os dados de treinamento que acaba decorando os exemplos, incluindo ruídos e detalhes específicos.

# O problema é que ele perde a capacidade de fazer boas previsões com dados novos.

# Imagine:
# - Training data: o modelo aprende os dados utilizados no treinamento.
# - Test data: o modelo é avaliado com dados que nunca viu antes.
# Um modelo com overfitting pode apresentar:
# - R² muito alto no training data.
# - R² significativamente menor no test data.
# 2. O que o exercício pede?
# Você deve:
# 1. Utilizar DecisionTreeRegressor.
# 2. Testar diferentes valores de max_depth, de 1 até 15.
# 3. Treinar um modelo para cada profundidade.
# 4. Calcular o R² no training data.
# 5. Calcular o R² no test data.
# 6. Descobrir qual profundidade apresenta o melhor resultado no test data.
# 3. Código Python
# Considerando que você já tenha separado seus dados em X_train, X_test, y_train e y_test:


from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import r2_score

for d in range(1, 16):
    model = DecisionTreeRegressor(max_depth=d, random_state=42)

    model.fit(x_train, y_train)

    train_predictions = model.predict(x_train)
    test_predictions = model.predict(x_test)

    train_r2 = r2_score(y_train, train_predictions)
    test_r2 = r2_score(y_test, test_predictions)

    print(f"Depth: {d:2} | Train R²: {train_r2:.3f} | Test R²: {test_r2:.3f}")


# The best max_depth is 5, with a test R² of approximately 0.84. As the tree depth increases, 
# the training R² keeps rising towards 1.0, while the test R² decreases. This indicates overfitting, 
# because the model learns the training data too closely and loses its ability to generalize to unseen data

############################################################ EXERCISE 9 #################################################################
