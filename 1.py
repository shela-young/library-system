import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('fivethirtyeight')

salary_ranges = pd.read_csv('Salary_Ranges_by_Job_Classification.csv')
print(salary_ranges.head())
print(salary_ranges.info())
print(salary_ranges.isnull().sum())
print(salary_ranges.describe())

salary_ranges = salary_ranges[['Biweekly High Rate', 'Grade']]
print(salary_ranges['Biweekly High Rate'].describe())

salary_ranges['Biweekly High Rate'] = salary_ranges['Biweekly High Rate'].map(lambda value: value.replace('$',''))
print(salary_ranges.head())

salary_ranges['Biweekly High Rate'] = salary_ranges['Biweekly High Rate'].astype(float)
salary_ranges['Grade'] = salary_ranges['Grade'].astype(str)
print(salary_ranges.info())

plt.figure(figsize=(12,6))
sns.boxplot(x='Grade', y='Biweekly High Rate', data=salary_ranges)
plt.xticks(rotation=90)
plt.title('Salary Distribution by Grade')
plt.tight_layout()
plt.show()