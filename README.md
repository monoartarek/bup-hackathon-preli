##Heading file
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import 
     MinMaxScaler, StandardScaler

from sklearn.preprocessing
          import LabelEncoder
import seaborn as sns

##Dataset Load
df = pd.read_csv('titanic.csv')
df
# # First 5 rows
df.head()
## Last 5 rows
df.tail()
## Number of rows and columns           
df.shape
##Dataset information 
df.info()
# Statistical summary         
df.describe()  
# Column names      
df.columns   
##Handling missing values
print(df.isnull().sum())     
Step 1: ##mean imputation
df['Age'] = df['Age'].fillna(df['Age'].mean())  
df.info()   
Step 2: ## Handling duplicates 
—-Check duplicate rows—-
print(df.duplicated().sum())   
—-Remove duplicates:------
df.drop_duplicates(inplace=True) 
—--Delete a Column—--
df = df.drop('Cabin', axis=1)
Step 3: ##Handling outliers  
plt.boxplot(df['Age'])
plt.title('Outliers')
plt.show()
##Remove outliers using the IQR method:
Q1 = df['Age'].quantile(0.25)
Q3 = df['Age'].quantile(0.75)

IQR = Q3 - Q1

lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR

df = df[(df['Age'] >= lower) & (df['Age'] <= upper)]
##show it:
plt.boxplot(df['Age'])
plt.title('Outliers')
plt.show()
Step 5: ##Data standardization
scaler = StandardScaler()

df[['Age', 'Fare']] = scaler.fit_transform(
     df[['Age', 'Fare']])
df
Step 6:## Encoding categorical variables
##Label Encoding 
le = LabelEncoder()

df['Embarked'] = le.fit_transform(df['Embarked'])
df
##One-Hot Encoding:
df = pd.get_dummies(df, columns=['Embarked'])
print(df)
##Exploratory Data Analysis (EDA)
##Histogram
plt.hist(df['Age'], bins=5)
plt.xlabel('Age')
plt.ylabel('Frequency')
plt.title('Age Distribution')
plt.show()
##Scatter Plot
plt.scatter(df['Age'], df['Fare'])
plt.xlabel('Age')
plt.ylabel('Fare')
plt.title('Age vs Fare')
plt.show()
##Box Plot
plt.boxplot(df['Age'])
plt.ylabel('Age')
plt.title('Box Plot')
plt.show()
##Correlation Analysis
corr = df[['Age', 'Fare']].corr()
print(corr)
##Visualize the correlation:
import seaborn as sns
sns.heatmap(corr, annot=True, cmap='coolwarm')
plt.title('Correlation Heatmap')
plt.show()
##Feature Selection
   #X = df[['Age', 'Fare']]
   #print(X.head())
##Select a target variable:
   # y = df['Fare']
##Store cleaned data as CSV
df.to_csv('cleaned_data.csv', index=False)
df
—------------------------------------------
##Linear Regression
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
#load data
df = pd.read_csv('cleaned_data.csv')
#show 5 row
df.head()
#null value check 
print(df.isnull().sum())
##Select input and output variables
X = df[['Age']]
y = df['Fare']
##Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
##Train the model
model = LinearRegression()
model.fit(X_train, y_train)
##Make predictions
y_pred = model.predict(X_test)
##Predict a new value
new_prediction = model.predict([[   20   ]])
print(new_prediction)
##performance check 
print("MSE:", mean_squared_error(y_test, y_pred))

print("RMSE:", mean_squared_error(y_test, y_pred)**0.5)

print("R2 Score:", r2_score(y_test, y_pred))
##comparison of Actual and Predicted data
results = pd.DataFrame({
    "Actual": np.array(y_test).ravel(),
    "Predicted": y_pred.ravel()
})

results
##Logistic Regression 
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

from sklearn.metrics import confusion_matrix
from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
##load data 
df = pd.read_csv('cleaned_data.csv')
##Select input and output
X = df[['Pclass']]
y = df['Survived']
##Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)
##Train the model
model = LogisticRegression()
model.fit(X_train, y_train)
##Make predictions
y_pred = model.predict(X_test)
##New Value
new_prediction = model.predict([[    5   ]])
print(new_prediction)
##Evaluate the model
print("Accuracy:", accuracy_score(y_test, y_pred))

print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("Precision:", precision_score(y_test, y_pred, 
                                                  zero_division=0))

print("Recall:", recall_score(y_test, y_pred, 
                                             zero_division=0))

print("F1 Score:", f1_score(y_test, y_pred,
                                              zero_division=0))

##previous year baki 
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression, 
                                                      Ridge, Lasso
from sklearn.metrics import mean_absolute_error, 
                              mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
##load
df = pd.read_csv('clean_data.csv')
df.head()
—-----
X = df[['Pclass']]
y = df[['Survived']]
—-------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
—----------
X_train.shape
—------------
linear_model = LinearRegression()

linear_model.fit(X_train, y_train)
—---------------------------
linear_pred = linear_model.predict(X_test)
—---------------------------------
ridge_model = Ridge(alpha=1.0)

ridge_model.fit(X_train, y_train)

ridge_pred = ridge_model.predict(X_test)
—--------------------------------
lasso_model = Lasso(alpha=0.1)

lasso_model.fit(X_train, y_train)

lasso_pred = lasso_model.predict(X_test)
—----------------------------------
print("Linear Regression Evaluation")

print("MAE:", mean_absolute_error(y_test, linear_pred))

print("MSE:", mean_squared_error(y_test, linear_pred))

print("RMSE:", np.sqrt(mean_squared_error(y_test, linear_pred)))

print("R2 Score:", r2_score(y_test, linear_pred))
—-----------------------------
print("Ridge Regression Evaluation")

print("MAE:", mean_absolute_error(y_test, ridge_pred))

print("MSE:", mean_squared_error(y_test, ridge_pred))

print("RMSE:", np.sqrt(mean_squared_error(y_test, ridge_pred)))

print("R2 Score:", r2_score(y_test, ridge_pred))
—----------------------------
print("Lasso Regression Evaluation")

print("MAE:", mean_absolute_error(y_test, lasso_pred))

print("MSE:", mean_squared_error(y_test, lasso_pred))

print("RMSE:", np.sqrt(mean_squared_error(y_test, lasso_pred)))

print("R2 Score:", r2_score(y_test, lasso_pred))
—---------------------------
new_prediction = linear_model.predict([[4]])
print(new_prediction)
—-----------------------------
results = pd.DataFrame({
    "Actual": np.array(y_test).ravel(),
    "Predicted": linear_pred.ravel()
})

results
—---------------------------
models = {
    "Linear Regression": linear_pred,
    "Ridge Regression": ridge_pred,
    "Lasso Regression": lasso_pred
}

results = []

for name, prediction in models.items():

    mae = mean_absolute_error(y_test, prediction)
    mse = mean_squared_error(y_test, prediction)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, prediction)

    results.append([name, mae, mse, rmse, r2])

comparison = pd.DataFrame(
    results,
    columns=["Model", "MAE", "MSE", "RMSE", "R2 Score"]
)

comparison
—--------------------------------------
best_model_name = comparison.loc[
    comparison["RMSE"].idxmin(), "Model"
]

print("Best Model:", best_model_name)
—-----------------------------------------------














