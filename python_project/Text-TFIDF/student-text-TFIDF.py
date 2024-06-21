import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import matplotlib.pyplot as plt
import os

# 한글 폰트 설정 (예: 맑은 고딕)
plt.rc('font', family='Malgun Gothic')

# student1.txt 파일 읽어오기
file_name = "student1.txt"
documents = []

# 현재 폴더에서 student1.txt 파일 읽기
with open(file_name, 'r', encoding='utf-8') as file:
    content = file.read().strip()
    if content:  # 내용이 비어 있지 않은 경우에만 추가
        documents.append(content)
    else:
        print(f"Warning: {file_name} is empty or only contains stop words.")

if not documents:
    raise ValueError("No valid documents found. Ensure the text file is not empty and contains valid text.")

# TF-IDF 벡터화 (불용어 제거 비활성화)
vectorizer = TfidfVectorizer(stop_words=None)
tfidf_matrix = vectorizer.fit_transform(documents)

# TF-IDF 결과를 배열로 변환
tfidf_array = tfidf_matrix.toarray()

# 단어 이름 가져오기
words = vectorizer.get_feature_names_out()

# 데이터프레임으로 변환하여 보기 좋게 출력
df = pd.DataFrame(tfidf_array, columns=words, index=['Student 1'])

# 가장 중요한 단어 추출
top_n = 3  # 상위 3개 단어 추출
important_words = {}

for i, row in df.iterrows():
    important_words['Student 1'] = row.nlargest(top_n).index.tolist()

print("\n가장 중요한 단어들:")
for student, words in important_words.items():
    print(f"{student}: {', '.join(words)}")

# 시각화
plt.figure(figsize=(10, 6))

for student, words in important_words.items():
    data = df.loc[student, words]
    data.plot(kind='bar')
    plt.title(f'{student}')
    plt.ylim(0, 1)
    plt.ylabel('TF-IDF Score')

plt.tight_layout()
plt.show()

# 분석 결과 테이블 출력
print("\nTF-IDF Analysis Result:")
print(df)