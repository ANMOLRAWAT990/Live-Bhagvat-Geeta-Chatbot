import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

CSV_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Bhagwad_Gita.csv'))

class DataLoader:
    def __init__(self):
        print(f"Loading dataset from {CSV_PATH}...")
        self.df = pd.read_csv(CSV_PATH)
        
        # We will use the English meaning for searching
        self.df['search_text'] = self.df['EngMeaning'].fillna('') + ' ' + self.df['WordMeaning'].fillna('')
        
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = self.vectorizer.fit_transform(self.df['search_text'])
        print("Dataset loaded and vectorized.")

    def search_verses(self, query: str, top_k: int = 3):
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Get top k indices
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            row = self.df.iloc[idx]
            results.append({
                'chapter': int(row['Chapter']),
                'verse': int(row['Verse']),
                'shloka': str(row['Shloka']),
                'eng_meaning': str(row['EngMeaning']),
                'score': float(similarities[idx])
            })
            
        return results

data_loader = DataLoader()

if __name__ == "__main__":
    print(data_loader.search_verses("duty without attachment"))
