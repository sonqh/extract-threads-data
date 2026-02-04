import { useState, useEffect } from 'react';
import './App.css';
import { api } from './services/api';

function App() {
  const [stats, setStats] = useState(null);
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [view, setView] = useState('posts'); // posts, images, products

  useEffect(() => {
    loadData();
  }, [view]);

  const loadData = async () => {
    setLoading(true);
    try {
      const statsData = await api.getStats();
      setStats(statsData);

      if (view === 'posts') {
        const postsData = await api.getPosts({ limit: 20 });
        setPosts(postsData);
      }
    } catch (error) {
      console.error('Error loading data:', error);
    }
    setLoading(false);
  };

  return (
    <div className="App">
      <header>
        <h1>📸 Instagram Data Manager</h1>
        <nav>
          <button onClick={() => setView('posts')} className={view === 'posts' ? 'active' : ''}>
            Posts
          </button>
          <button onClick={() => setView('images')} className={view === 'images' ? 'active' : ''}>
            Images
          </button>
          <button onClick={() => setView('products')} className={view === 'products' ? 'active' : ''}>
            Products
          </button>
        </nav>
      </header>

      {stats && (
        <div className="stats">
          <div className="stat-card">
            <h3>{stats.total_posts}</h3>
            <p>Total Posts</p>
          </div>
          <div className="stat-card">
            <h3>{stats.total_images}</h3>
            <p>Total Images</p>
          </div>
          <div className="stat-card">
            <h3>{stats.posts_with_products}</h3>
            <p>Posts with Products</p>
          </div>
        </div>
      )}

      <main>
        {loading ? (
          <p>Loading...</p>
        ) : (
          <div className="posts-grid">
            {posts.map(post => (
              <div key={post.post_id} className="post-card">
                <div className="post-header">
                  <span className="post-id">#{post.post_id}</span>
                  {post.timestamp && <span className="post-time">{new Date(post.timestamp).toLocaleDateString()}</span>}
                </div>
                
                {post.images && post.images.length > 0 && (
                  <div className="post-images">
                    {post.images.slice(0, 3).map((img, idx) => (
                      <img key={idx} src={img.imgbb_url || `/media/${img.src}`} alt={img.alt} />
                    ))}
                  </div>
                )}

                {post.caption && (
                  <p className="post-caption">{post.caption.substring(0, 150)}{post.caption.length > 150 ? '...' : ''}</p>
                )}

                {post.products && post.products.length > 0 && (
                  <div className="post-products">
                    <span className="product-badge">🛍️ {post.products.length} products</span>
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
