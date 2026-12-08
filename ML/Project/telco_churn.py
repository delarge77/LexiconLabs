# 1. Understand the Task
## Business Problem
# The goal of this project is to predict which telecom customers are likely to leave the company (churn). 
# The company wants to identify customers at risk of leaving so it can take action, such as offering discounts or improving its services, 
# to retain them.
## Target Variable (y)

# The target variable is `Churn`.
# - `Yes`: The customer left the company.
# - `No`: The customer stayed with the company.

# The features (X) will contain customer information such as contract type, tenure, services and monthly charges.

## Machine Learning Problem Type
# This is a **Binary Classification** problem because the model predicts one of two possible categories: Yes or No.

## Consequences of Prediction Errors
# There are two possible types of mistakes:

# - **False Negative:** The model predicts that a customer will stay (No), but the customer actually leaves (Yes). The company misses 
# an opportunity to retain that customer.
# - **False Positive:** The model predicts that a customer will leave (Yes), but the customer actually stays (No). The company may 
# spend money on unnecessary discounts or retention offers.

# A False Negative is potentially more costly because the company loses a customer it could have tried to retain. However, False Positives 
# also have financial consequences due to unnecessary retention offers.