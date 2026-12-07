# ---------- 1. Sample data (JSON) + validation (Pydantic) ----------
import json
import numpy as np
import pandas as pd
from pydantic import BaseModel, Field

# Rules for every rating row: wrong data raises an error
class Rating(BaseModel):
    user_id: int
    product: str
    rating: float = Field(ge=1, le=5)          # rating must be between 1 and 5

# Rules for every recommendation row
class Recommendation(BaseModel):
    product: str
    recommended_product: str
    score: float
    rank: int

raw_json = '''
[
 {"user_id": 1, "product": "Laptop",   "rating": 5},
 {"user_id": 1, "product": "Mouse",    "rating": 4},
 {"user_id": 1, "product": "Keyboard", "rating": 4},
 {"user_id": 2, "product": "Laptop",   "rating": 5},
 {"user_id": 2, "product": "Mouse",    "rating": 5},
 {"user_id": 3, "product": "Phone",    "rating": 5},
 {"user_id": 3, "product": "Earbuds",  "rating": 4},
 {"user_id": 3, "product": "Charger",  "rating": 3},
 {"user_id": 4, "product": "Phone",    "rating": 4},
 {"user_id": 4, "product": "Charger",  "rating": 5},
 {"user_id": 5, "product": "Laptop",   "rating": 4},
 {"user_id": 5, "product": "Keyboard", "rating": 5}
]
'''

records = json.loads(raw_json)                         # JSON text -> Python list
ratings = [Rating(**r) for r in records]               # validate each row
data = pd.DataFrame([r.model_dump() for r in ratings]) # validated rows -> table
print(data.head())

# ---------- 2. User-product table ----------
matrix = data.pivot_table(index="user_id", columns="product", values="rating").fillna(0)

# ---------- 3. Cosine similarity between products (NumPy) ----------
M = matrix.T.values                                    # rows = products
norms = np.linalg.norm(M, axis=1, keepdims=True)       # length of each product vector
sim_values = (M @ M.T) / (norms @ norms.T)             # cosine similarity formula

sim = pd.DataFrame(sim_values, index=matrix.columns, columns=matrix.columns)

# ---------- 4. Top 3 recommendations for each product ----------
recs = []
for p in sim.columns:
    top = sim[p].drop(p).sort_values(ascending=False).head(3)
    for rank, (rec, score) in enumerate(top.items(), 1):
        recs.append(Recommendation(
            product=p,
            recommended_product=rec,
            score=round(float(score), 2),
            rank=rank
        ))

result = pd.DataFrame([r.model_dump() for r in recs])
print(result)

# ---------- 5. Save the result as JSON ----------
with open("recommendations.json", "w") as f:
    json.dump([r.model_dump() for r in recs], f, indent=2)
print("\nSaved recommendations.json")

# ---------- 6. Export to Google Sheets ----------
from google.colab import auth
import gspread
from google.auth import default

auth.authenticate_user()                      # a Google sign-in popup appears
creds, _ = default()
gc = gspread.authorize(creds)

try:
    sh = gc.open("Product_Recommendations")
except gspread.SpreadsheetNotFound:
    sh = gc.create("Product_Recommendations")

try:
    ws = sh.worksheet("Recommendations")
    ws.clear()
except gspread.WorksheetNotFound:
    ws = sh.add_worksheet(title="Recommendations", rows=100, cols=10)

ws.update(values=[result.columns.tolist()] + result.astype(object).values.tolist(), range_name="A1")

# Delete the empty default tab
try:
    sh.del_worksheet(sh.worksheet("Sheet1"))
except gspread.WorksheetNotFound:
    pass

# ---------- 7. Make the link public ----------
sh.share(None, perm_type="anyone", role="reader")

# ---------- 8. CSV link for Power BI ----------
gid = ws.id
csv_link = f"https://docs.google.com/spreadsheets/d/{sh.id}/export?format=csv&gid={gid}"

print("\nSheet URL:", sh.url)
print("CSV link :", csv_link)

print(f'''
===== COPY THIS INTO POWER BI =====
let
    Source = Csv.Document(Web.Contents("{csv_link}"), [Delimiter=",", Encoding=65001]),
    Data = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    Data
===================================
''')
