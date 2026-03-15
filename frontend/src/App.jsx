import { useState, useEffect } from "react";
import axios from "axios";

const OMDB_API_KEY = "73da6b98";

function App() {
  const [userId, setUserId] = useState("");
  const [movie, setMovie] = useState("");
  const [moviesList, setMoviesList] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    document.body.style.margin = "0";
    document.body.style.overflowX = "hidden";
  }, []);

  // Load movies for dropdown
  useEffect(() => {
    axios
      .get("http://127.0.0.1:8000/movies")
      .then((res) => setMoviesList(res.data.movies))
      .catch(() => setError("Failed to load movie list"));
  }, []);

  const fetchPoster = async (title) => {
    try {
      const cleanTitle = title.replace(/\(\d{4}\)/, "");
      const res = await axios.get("http://www.omdbapi.com/", {
        params: {
          apikey: OMDB_API_KEY,
          t: cleanTitle,
        },
      });
      return res.data.Poster && res.data.Poster !== "N/A"
        ? res.data.Poster
        : null;
    } catch {
      return null;
    }
  };

  const getRecommendations = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await axios.get(
        "http://127.0.0.1:8000/recommend",
        {
          params: {
            user_id: userId,
            movie: movie,
          },
        }
      );

      const withPosters = await Promise.all(
        response.data.recommendations.map(async (rec) => ({
          ...rec,
          poster: await fetchPoster(rec.title),
        }))
      );

      setRecommendations(withPosters);
    } catch {
      setError("Unable to fetch recommendations.");
      setRecommendations([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <h1 style={styles.title}>🎬 Movie Recommendation System</h1>
        <p style={styles.subtitle}>
          Personalized & explainable movie recommendations
        </p>

        <div style={styles.inputBox}>
          <input
            type="number"
            placeholder="User ID (1–943)"
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            style={styles.input}
          />

          <select
            value={movie}
            onChange={(e) => setMovie(e.target.value)}
            style={{ ...styles.input, width: "320px" }}
          >
            <option value="">Select a movie</option>
            {moviesList.map((m, i) => (
              <option key={i} value={m}>
                {m}
              </option>
            ))}
          </select>

          <button onClick={getRecommendations} style={styles.button}>
            {loading ? "Loading..." : "Get Recommendations"}
          </button>
        </div>

        {error && <p style={styles.error}>{error}</p>}
      </div>

      <div style={styles.cards}>
        {recommendations.map((rec, idx) => (
          <div key={idx} style={styles.card}>
            {rec.poster ? (
              <img src={rec.poster} alt={rec.title} style={styles.poster} />
            ) : (
              <div style={styles.noPoster}>No Poster</div>
            )}

            <h3>{rec.title}</h3>
            <p>
              <strong>Genres:</strong> {rec.genres.join(", ")}
            </p>
            <p style={styles.explain}>
              <strong>Why?</strong>
              <br />
              {rec.explanation}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ===== FULL-SCREEN STYLES ===== */

const styles = {
  page: {
    minHeight: "100vh",
    width: "100vw",
    background: "linear-gradient(135deg, #0f2027, #203a43, #2c5364)",
    padding: "30px",
    boxSizing: "border-box",
    color: "#ffffff",
    fontFamily: "Segoe UI, sans-serif",
  },

  header: {
    marginBottom: "40px",
  },

  title: {
    fontSize: "2.8rem",
    marginBottom: "8px",
  },

  subtitle: {
    color: "#cfdfe6",
    marginBottom: "24px",
  },

  inputBox: {
    display: "flex",
    gap: "12px",
    flexWrap: "wrap",
    alignItems: "center",
  },

  input: {
    padding: "10px",
    borderRadius: "6px",
    border: "none",
  },

  button: {
    padding: "10px 18px",
    borderRadius: "6px",
    border: "none",
    background: "#ff9800",
    fontWeight: "bold",
    cursor: "pointer",
  },

  error: {
    color: "#ff8a8a",
    marginTop: "10px",
  },

  cards: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
    gap: "22px",
  },

  card: {
    background: "rgba(255,255,255,0.14)",
    borderRadius: "14px",
    padding: "16px",
  },

  poster: {
    width: "100%",
    borderRadius: "10px",
    marginBottom: "10px",
  },

  noPoster: {
    height: "360px",
    background: "#444",
    borderRadius: "10px",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: "10px",
  },

  explain: {
    fontSize: "0.9rem",
    opacity: 0.9,
  },
};

export default App;
