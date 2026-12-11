# Predict which customers should a call-center call for greater assertiveness in a sale
[![Python 3](https://img.shields.io/badge/Python-3.11%2B-gray.svg)](https://www.python.org/downloads/)
![License](https://img.shields.io/badge/Code%20License-MIT-gray.svg)

<img src="references/call_center.png" align="right" height=auto width=50%/>


## Describe Project
Job challenge for a Data Scientist at [Keyrus](https://keyrus.com/worldwide/home).

## Objectives
The objective is to predict which customers a call center should contact to close a sale.
The model ranks customers by their probability of buying, so the call center can call from the top of the list down to its capacity.

## Data Source
In this repository: [data](data/)
- `data/raw/callcenter_marketing.csv`: raw dataset (41,188 customers, about 11% bought)
- `data/callcenter_descricao.txt`: column descriptions
- `data/cleansing/callcenter_marketing_clean.csv`: output of notebook 1
- `data/processed/callcenter_marketing_features.csv`: output of notebook 2

**Note:** the column `duracao` (call length) is only known after the call, so it is target leakage. It is used for analysis only and is never a model feature.

## Algorithms
All models are classifiers inside one sklearn `Pipeline` (imputation, one-hot encoding, `log1p`, scaling), evaluated with stratified 5-fold cross-validation:
- Dummy classifier (baseline: calling at random)
- Logistic Regression
- Random Forest
- Histogram Gradient Boosting

Metrics: ROC AUC, average precision, precision@10% and lift@10% (how many times better than random calls if only the top 10% of customers are called).

## Project Structure
```
data/            raw, cleansed and processed datasets
notebooks/       1: cleansing, 2: statistics and feature analysis, 3: modeling and evaluation
src/callcenter/  data cleaning, preprocessing, models and evaluation (used by notebook 3)
tests/           pytest suite
reports/images/  saved figures
```

## Quickstart
1. [Data Analysis and Data Cleansing](notebooks/1-data_exploration-data_cleansing.ipynb)
2. [Data Exploration and Feature Engineering](notebooks/2-data_exploration-stats_feature-eng.ipynb)
3. [Modeling and Evaluation](notebooks/3-modeling_evaluation.ipynb)

Run the notebooks in this order: notebook 2 reads the output of notebook 1.

Compare the models from the command line:
```
python -m callcenter.train
```

Run the tests:
```
pytest
```

## Requirements
This project is tested with Python 3.11+ (developed on 3.13).

I recommend using Python [venv](https://github.com/brunocampos01/becoming-a-expert-python#virtual-environment).

#### Install Libraries
```
pip install --require-hashes -r requirements.txt
pip install --no-deps -e .
```

To update the pinned versions, edit `requirements.in` and run:
```
uv pip compile --universal --generate-hashes --python-version 3.11 requirements.in -o requirements.txt
```


---

<p  align="left">
	<br/>
	<a href="mailto:brunocampos01@gmail.com" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/email.png" width="30">
	</a>
	<a href="https://stackoverflow.com/users/8329698/bruno-campos" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/stackoverflow.png" width="30">
	</a>
	<a href="https://www.linkedin.com/in/brunocampos01" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/linkedin.png" width="30">
	</a>
	<a href="https://github.com/brunocampos01" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/github.png" width="30"></a>
	<a href="https://medium.com/@brunocampos01" target="_blank"><img src="https://github.com/brunocampos01/brunocampos01/blob/main/images/medium.png" width="30">
	</a>
    <a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/"><img alt="Creative Commons License" style="border-width:0" src="https://i.creativecommons.org/l/by-sa/4.0/88x31.png",  align="right" />
    </a>
    <br/>
</p>
