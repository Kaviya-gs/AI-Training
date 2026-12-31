
from sklearn.metrics import precision_score, recall_score

# Relevance of 20 retrieved customer complaints
# 1 = Relevant, 0 = Irrelevant

actual_relevance = [
    1, 0, 1, 0, 0,
    1, 0, 0, 0, 0,
    1, 0, 0, 1, 0,
    0, 0, 0, 0, 1
]

# Total relevant complaints in the entire database
total_relevant_complaints = 50

# Count relevant complaints among retrieved 20
relevant_retrieved = sum(actual_relevance)

# Calculate Precision
precision = relevant_retrieved / len(actual_relevance)

# Calculate Recall
recall = relevant_retrieved / total_relevant_complaints

print("Total Retrieved Complaints:", len(actual_relevance))
print("Relevant Complaints:", relevant_retrieved)
print("Irrelevant Complaints:", len(actual_relevance) - relevant_retrieved)

print("\nPrecision:", round(precision, 2))
print("Recall:", round(recall, 2))

print("\nPrecision Percentage:", round(precision * 100, 2), "%")
print("Recall Percentage:", round(recall * 100, 2), "%")
