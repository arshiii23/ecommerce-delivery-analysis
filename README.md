# E-commerce Delivery and Customer Satisfaction Analysis

How are late deliveries linked to review scores? An analysis of the Olist Brazilian e-commerce dataset (2016 to 2018) using SQL, Python and Power BI.

## Dashboard
<img width="1120" height="738" alt="image" src="https://github.com/user-attachments/assets/61f0327c-77c9-4359-afa5-91bef6e2cf85" />

## Key Findings
- 6.77% of 96,470 delivered orders arrived after the estimated date
- Late orders averaged 2.27 stars, compared with 4.29 for on-time orders
- 62.36% of late orders scored 2 or lower, compared with 9.23% of on-time orders
- Among states with at least 500 delivered orders, Maranhão (MA) had the highest late rate at 17.43%, followed by Ceará (CE) at 13.76% and Bahia (BA) at 12.16%
- Rio de Janeiro (RJ) had a late rate of 12.11%, nearly 1.8 times the overall rate

| Delivery | Orders | Average score | Scored 2 or lower |
|---|---|---|---|
| On time | 89,443 | 4.29 | 9.23% |
| 1-3 days late | 1,852 | 3.29 | 32.18% |
| 4-7 days late | 1,748 | 2.11 | 67.56% |
| 8+ days late | 2,781 | 1.70 | 79.18% |

## Statistical Test
A Mann-Whitney U test compared review scores for 6,381 late and 89,443 on-time orders. The difference was statistically significant (p < 0.001), with a large effect (rank-biserial correlation of -0.638).

## Recommendation
Check delivery estimates and courier performance in high-delay states such as MA, CE, BA and RJ, and notify customers early when an order is likely to be late. These actions have not been tested.

## Limitations
- Shows an association, not proof that delays cause low scores
- Orders without reviews are left out of score comparisons
- The data is historical and may not reflect current performance

## Tools
Python, SQL (SQLite), Pandas, SciPy, Power BI

## Project Files
- `main.py`: builds the SQLite database
- `analysis.py`: ranks states by late delivery rate
- `queries.sql`: the main SQL analysis queries
- `export.py`: prepares data for the dashboard and test
- `stats.py`: runs the statistical test

## How to Run
1. Download the [dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and put the CSV files in a `data` folder
2. `pip install pandas scipy`
3. `python main.py`
4. `python analysis.py`
5. `python export.py`
6. `python stats.py`

## Next Steps
- Predict late deliveries using information known at the time of order
- Build a Streamlit app for the results

## Data Credit
Olist, shared on Kaggle under CC BY-NC-SA 4.0.

## Author
**Arsheen Shaikh**
