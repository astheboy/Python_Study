# import numpy as np
# import matplotlib.pyplot as plt
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity
# import pandas as pd

# # 두 문장
# text1 = "I love machine learning"
# text2 = "Machine learning is great"

# # TF-IDF 벡터화
# vectorizer = TfidfVectorizer()
# tfidf_matrix = vectorizer.fit_transform([text1, text2])

# # 코사인 유사도 계산
# cos_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]

# # TF-IDF 벡터를 배열로 변환
# vec1 = tfidf_matrix[0].toarray()[0]
# vec2 = tfidf_matrix[1].toarray()[0]

# # 시각화 데이터를 위한 데이터프레임 생성
# df = pd.DataFrame([vec1, vec2], index=['Text 1', 'Text 2'], columns=vectorizer.get_feature_names_out())

# # 시각화
# ax = df.plot(kind='bar', figsize=(12, 8), rot=0)
# plt.title(f'TF-IDF Vectors of Texts\nCosine Similarity: {cos_sim:.4f}')
# plt.xlabel('Features')
# plt.ylabel('TF-IDF Score')
# plt.legend(loc='upper right')
# plt.show()

from sklearn.feature_extraction.text import TfidfVectorizer

# 문서 정의
documents = [
    "I love machine learning",
    "Machine learning is great",
    "I love learning"
]

# TF-IDF 벡터화
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(documents)

# TF-IDF 결과를 배열로 변환
tfidf_array = tfidf_matrix.toarray()

# 단어 이름 가져오기
words = vectorizer.get_feature_names_out()

# 데이터프레임으로 변환하여 보기 좋게 출력
import pandas as pd
df = pd.DataFrame(tfidf_array, columns=words)
print(df)