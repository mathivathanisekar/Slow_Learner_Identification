import pandas as pd
from sklearn.linear_model import LogisticRegression

def train_model():
    data = pd.DataFrame({
        'attendance': [90,85,40,30],
        'marks': [80,75,35,20],
        'assignments': [85,80,30,25],
        'result': [0,0,1,1]
    })

    X = data[['attendance','marks','assignments']]
    y = data['result']

    model = LogisticRegression()
    model.fit(X, y)

    return model