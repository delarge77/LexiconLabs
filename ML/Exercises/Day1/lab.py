from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import sklearn

DATA = Path(__file__).parent
df = pd.read_csv(DATA / "apartments.csv")

# 1
print(sklearn.__version__)  
print(pd.__version__)

# 2
print(df.head())
print(df.shape)

# 3
print(df.describe().round(2))

# 4