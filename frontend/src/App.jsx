import { useState, useEffect } from "react";
import "./App.css";
import { api } from "./services/api";

function App() {
  const [stats, setStats] = useState(null);
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [view, setView] = useState("posts"); // posts, images, products

  useEffect(() => {
    loadData();
  }, [view]);

  const loadData = async () => {
    setLoading(true);
    try {
      const statsData = await api.getStats();
      setStats(statsData);

      if (view === "posts") {
        const postsData = await api.getPosts({ limit: 20 });
        setPosts(postsData);
      }
    } catch (error) {
      console.error("Error loading data:", error);
    }
    setLoading(false);
  };

  return (
    <div className="App">
      <header>
        <h1>📸 Instagram Data Manager</h1>
        <nav>
          <button
            onClick={() => setView("posts")}
            className={view === "posts" ? "active" : ""}
          >
            Posts
          </button>
          <button
            onClick={() => setView("images")}
            className={view === "images" ? "active" : ""}
          >
            Images
          </button>
          <button
            onClick={() => setView("products")}
            className={view === "products" ? "active" : ""}
          >
            Products
          </button>
        </nav>
      </header>

      {stats && (
        <div className="stats">
          <div className="stat-card">
            <h3>{stats.posts}</h3>
            <p>Total Posts</p>
          </div>
          <div className="stat-card">
            <h3>{stats.images}</h3>
            <p>Total Images</p>
          </div>
          <div className="stat-card">
            <h3>{stats.products}</h3>
            <p>Total Products</p>
          </div>
        </div>
      )}

      <main>
        {loading ? (
          <p>Loading...</p>
        ) : (
          <div className="posts-grid">
            {posts.map((post) => (
              <div key={post.excelId || post._id} className="post-card">
                <div className="post-header">
                  <span className="post-id">#{post.excelId}</span>
                  {post.scheduledAt && (
                    <span className="post-time">
                      {new Date(post.scheduledAt).toLocaleDateString()}
                    </span>
                  )}
                </div>

                {post.imageUrls && post.imageUrls.length > 0 && (
                  <div className="post-images">
                    {post.imageUrls.slice(0, 3).map((url, idx) => (
                      <img
                        key={idx}
                        src={
                          url.startsWith("http")
                            ? url
                            : `http://localhost:8000/${url}`
                        }
                        alt={`Post ${post.excelId} image ${idx + 1}`}
                      />
                    ))}
                  </div>
                )}

                {post.content && (
                  <p className="post-caption">
                    {post.content.substring(0, 150)}
                    {post.content.length > 150 ? "..." : ""}
                  </p>
                )}

                {post.comment && (
                  <p className="post-comment">
                    <strong>Link/Promo:</strong> {post.comment}
                  </p>
                )}

                {post.legacy_products && post.legacy_products.length > 0 && (
                  <div className="post-products">
                    <span className="product-badge">
                      🛍️ {post.legacy_products.length} products
                    </span>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
