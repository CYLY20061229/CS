import numpy as np
from math import exp, pi, sqrt

X = np.array([
    [1, 1.8, 5],
    [2, 2.4, 4.8],
    [3, 2, 5.4],
    [4, 1.6, 4.8],
    [5, 2.2, 5],
], dtype=float)
Xc = X - X.mean(axis=0)
for ddof in (0, 1):
    cov = np.cov(X, rowvar=False, ddof=ddof)
    eigenvalues, eigenvectors = np.linalg.eigh(cov)
    order = np.argsort(eigenvalues)[::-1]
    eigenvalues = eigenvalues[order]
    eigenvectors = eigenvectors[:, order]
    print("PCA ddof", ddof)
    print("mean", X.mean(axis=0))
    print("cov\n", cov)
    print("eigenvalues", eigenvalues)
    print("eigenvectors columns\n", eigenvectors)
    print("ratio", eigenvalues / eigenvalues.sum())
    print("row4 projection", Xc[3] @ eigenvectors[:, 0])

S = np.array([[8, 2, 1], [2, 4, 1], [1, 1, 2]], dtype=float)
d = np.array([2, 3, 6], dtype=float) - np.array([5, 2, 8], dtype=float)
mahal_sq = d @ np.linalg.inv(S) @ d
print("S inverse\n", np.linalg.inv(S))
print("difference", d)
print("mahal squared", mahal_sq)
print("mahal", sqrt(mahal_sq))
print("euclidean", np.linalg.norm(d))

weighted = []
for weight, mean, variance in [(0.3, -1, 1), (0.7, 2, 4)]:
    pdf = 1 / sqrt(2 * pi * variance) * exp(-(1 - mean) ** 2 / (2 * variance))
    weighted.append((pdf, weight * pdf))
scores = np.array([item[1] for item in weighted])
print("GMM pdf and weighted scores", weighted)
print("GMM responsibilities", scores / scores.sum())
print("GMM ratio", scores[0] / scores[1])

print("Bagging N=30", 1.5 * (0.1 + 0.9 / 30))
print("Bagging N=120", 1.5 * (0.1 + 0.9 / 120))
