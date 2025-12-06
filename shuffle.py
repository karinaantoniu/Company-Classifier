import pandas as pd

if __name__=='__main__':
	df = pd.read_csv('ml_insurance_challenge.csv')
	rows = df.sample(n=100, random_state=42)
	outputFile = 'testing.csv'
	rows.to_csv(outputFile, index=False)
