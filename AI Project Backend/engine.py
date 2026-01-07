"""
Music Recommendation Engine
Uses Spotify audio features to find similar songs
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
import os
import warnings
warnings.filterwarnings('ignore')

# ========== 1. LOAD DATASET ==========
def load_dataset():
    """Load and prepare the Spotify dataset"""
    try:
        # Try different possible paths
        possible_paths = [
            "data/spotify_songs.csv",
            "spotify_songs.csv",
            "../data/spotify_songs.csv"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                df = pd.read_csv(path)
                print(f"✅ Loaded dataset from: {path}")
                print(f"   Songs: {df.shape[0]}, Features: {df.shape[1]}")
                return df
        
        # If not found, try to find any CSV
        csv_files = [f for f in os.listdir('.') if f.endswith('.csv')]
        if csv_files:
            print(f"⚠️  Using first found CSV: {csv_files[0]}")
            return pd.read_csv(csv_files[0])
        else:
            raise FileNotFoundError("No CSV file found. Place spotify_songs.csv in data/ folder")
            
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        # Create a dummy dataset for testing
        print("⚠️  Creating dummy dataset for testing...")
        return pd.DataFrame({
            'track_name': ['Shape of You', 'Blinding Lights', 'Dance Monkey', 'Memories', 'Bad Guy'],
            'track_artist': ['Ed Sheeran', 'The Weeknd', 'Tones and I', 'Maroon 5', 'Billie Eilish'],
            'danceability': [0.8, 0.7, 0.9, 0.6, 0.7],
            'energy': [0.7, 0.8, 0.6, 0.5, 0.6],
            'valence': [0.8, 0.5, 0.9, 0.4, 0.3],
            'tempo': [120, 110, 130, 100, 95],
            'acousticness': [0.1, 0.2, 0.3, 0.4, 0.5]
        })

# Load the dataset
df = load_dataset()

# ========== 2. PREPARE FEATURES ==========
features = ["danceability", "energy", "valence", "tempo", "acousticness"]

missing_features = [f for f in features if f not in df.columns]
if missing_features:
    print(f"⚠️  Missing features: {missing_features}")
    features = [f for f in features if f in df.columns]
    print(f"   Using available features: {features}")

X = df[features].fillna(df[features].mean())

# ========== 3. NORMALIZE FEATURES ==========
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ========== 4. TRAIN MODEL ==========
print("🤖 Training recommendation model...")
nn = NearestNeighbors(metric="cosine", algorithm="brute", n_neighbors=20)
nn.fit(X_scaled)
print("✅ Model trained successfully!")

# ========== 5. RECOMMENDATION FUNCTIONS ==========
def recommend(song_index, n=5):
    """
    Get n similar songs for a song at given index
    """
    if song_index >= len(df):
        raise ValueError(f"Song index {song_index} out of range (max {len(df)-1})")

    # Get more neighbors than needed to allow for filtering
    distances, indices = nn.kneighbors([X_scaled[song_index]], n_neighbors=n+10)

    # Skip the first one (it's the input song itself)
    recommended_indices = indices[0][1:]
    similarity_scores = 1 - distances[0][1:]

    results = df.iloc[recommended_indices][["track_name", "track_artist"]].copy()
    results["similarity_score"] = similarity_scores.round(3)

    # Add audio features
    for feature in features:
        results[feature] = df.iloc[recommended_indices][feature].values.round(3)

    # Remove duplicates by track name + artist
    results = results.drop_duplicates(subset=["track_name", "track_artist"])

    # Limit to n unique recommendations
    return results.reset_index(drop=True).head(n)

def recommend_by_name(song_name, n=5):
    """
    Find songs similar to a given song name (exact match)
    """
    clean_df = df.dropna(subset=["track_name"])

    match = clean_df[clean_df["track_name"].str.lower() == song_name.lower()]
    if match.empty:
        match = clean_df[clean_df["track_name"].str.lower().str.contains(song_name.lower(), na=False)]
    if match.empty:
        print(f"❌ Song '{song_name}' not found in dataset")
        return None

    song_index = match.index[0]
    song_info = match.iloc[0]
    print(f"🎯 Found: '{song_info['track_name']}' by {song_info['track_artist']}")

    return recommend(song_index, n)

def search_songs(query, limit=10):
    """
    Search for songs by name (partial match)
    """
    clean_df = df.dropna(subset=["track_name"])
    matches = clean_df[clean_df["track_name"].str.lower().str.contains(query.lower(), na=False)]
    if matches.empty:
        return pd.DataFrame()
    return matches[["track_name", "track_artist"] + features].head(limit)

# ========== 6. TEST THE ENGINE ==========
if __name__ == "__main__":
    print("\n" + "="*50)
    print("🔧 Testing Recommendation Engine")
    print("="*50)

    print("\n📋 Sample songs in dataset:")
    sample = df[["track_name", "track_artist"]].head(5)
    for i, (_, row) in enumerate(sample.iterrows(), 1):
        print(f"   {i}. {row['track_name']} - {row['track_artist']}")

    print("\n🧪 Test recommendation:")
    try:
        test_results = recommend(0, n=3)
        print(f"   Recommendations for '{df.iloc[0]['track_name']}':")
        for i, (_, row) in enumerate(test_results.iterrows(), 1):
            print(f"     {i}. {row['track_name']} - {row['track_artist']} (score: {row['similarity_score']})")
    except Exception as e:
        print(f"   Test failed: {e}")

    print("\n✅ Engine ready! Import this module in app.py")