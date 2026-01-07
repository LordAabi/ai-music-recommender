"""
Flask Backend for Music Recommender
Run with: python app.py
"""
from flask import Flask, request, jsonify
from engine import recommend_by_name, recommend, df
import pandas as pd

app = Flask(__name__)

@app.route("/")
def home():
    """Home endpoint - check if server is running"""
    return jsonify({
        "message": "Music Recommender API",
        "endpoints": {
            "/recommend": "GET ?song=SONG_NAME&n=5 (exact match)",
            "/search": "GET ?q=QUERY&n=5 (partial match)",
            "/stats": "GET dataset statistics"
        },
        "status": "running"
    })

@app.route("/recommend", methods=["GET"])
def recommend_endpoint():
    """Exact song name match endpoint"""
    song = request.args.get("song")
    n = request.args.get("n", default=5, type=int)
    
    if not song:
        return jsonify({"error": "Please provide a 'song' query parameter"}), 400
    
    if not isinstance(n, int) or n <= 0:
        return jsonify({"error": "Parameter 'n' must be positive integer"}), 400
    
    print(f"📞 API Call: /recommend?song={song}&n={n}")
    
    try:
        results = recommend_by_name(song, n=n)
        if results is None:
            return jsonify({"error": f"Song '{song}' not found in dataset"}), 404
        
        response = results.to_dict(orient="records")
        return jsonify({
            "query": song,
            "count": len(response),
            "recommendations": response
        })
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@app.route("/search", methods=["GET"])
def search_recommend():
    """Partial song name search endpoint"""
    q = request.args.get("q")
    n = request.args.get("n", default=5, type=int)
    
    if not q:
        return jsonify({"error": "Please provide a 'q' query parameter"}), 400
    
    if not isinstance(n, int) or n <= 0:
        return jsonify({"error": "Parameter 'n' must be positive integer"}), 400
    
    print(f"🔍 API Call: /search?q={q}&n={n}")
    
    try:
        clean_df = df.dropna(subset=["track_name"])
        subset = clean_df[clean_df["track_name"].str.lower().str.contains(q.lower(), na=False)]
        
        if subset.empty:
            return jsonify({"error": f"No matches found for '{q}'"}), 404
        
        matches = subset[["track_name", "track_artist"]].head(5).to_dict(orient="records")
        
        song_index = subset.index[0]
        song_name = subset.iloc[0]["track_name"]
        song_artist = subset.iloc[0]["track_artist"]
        
        results = recommend(song_index, n=n)
        
        return jsonify({
            "query": q,
            "matches_found": len(subset),
            "selected_song": {
                "name": song_name,
                "artist": song_artist
            },
            "other_matches": matches,
            "recommendations": results.to_dict(orient="records")
        })
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@app.route("/stats", methods=["GET"])
def stats():
    """Get dataset statistics"""
    try:
        return jsonify({
            "total_songs": len(df),
            "features": list(df.columns),
            "sample_songs": df[["track_name", "track_artist"]].head(10).to_dict(orient="records")
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("🎵 Starting Music Recommender API...")
    print(f"📊 Loaded {len(df)} songs")
    print("🌐 Server running on: http://localhost:5000")
    print("📋 Available endpoints:")
    print("   GET /                    - API info")
    print("   GET /recommend?song=NAME - Get recommendations")
    print("   GET /search?q=QUERY      - Search and recommend")
    print("   GET /stats               - Dataset statistics")
    print("\nPress Ctrl+C to stop\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)