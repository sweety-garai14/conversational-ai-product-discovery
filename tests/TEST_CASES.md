# Product Discovery Assistant test cases

| ID | Scenario | Expected result |
| --- | --- | --- |
| NLP-01 | Parse “laptop under ₹65,000 with 16GB RAM and 512GB storage for programming” | Extracts laptop, 65000, 16 GB RAM, 512 GB storage, and programming. |
| NLP-02 | Parse `1.5 lakh`, `65k`, and a budget correction | Converts values to rupees. |
| VAL-01 | Submit zero/negative budget, RAM, or storage | Returns validation errors. |
| CONV-01 | Provide category first and budget on the next turn | Preserves category and searches after budget is supplied. |
| CONV-02 | Change budget after an initial search | Clears stale results and applies the new budget. |
| SEARCH-01 | Search by category, budget, RAM, storage, and feature | Returns only products satisfying every supplied constraint. |
| SEARCH-02 | Search without a category | Returns no results. |
| RANK-01 | Rank filtered products semantically | Returns copies sorted by descending similarity with scores. |
| SELECT-01 | Select the first/second product or its exact name | Stores the selected product. |
| SAVE-01 | Ask to save a selected product | Requests explicit yes/no confirmation. |
| SAVE-02 | Confirm or cancel a pending save | Saves on yes; leaves the shortlist unchanged on no. |
| SAVE-03 | Save the same product twice | Rejects the duplicate. |
| SAVE-04 | Save a product without a product ID | Returns a clear error. |

Run the automated cases with:

```bash
python -m unittest discover -s tests -v
```
