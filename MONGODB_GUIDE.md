# MongoDB Integration Guide

Complete workflow to import your Instagram Threads data into MongoDB with ImgBB image URLs.

## 📊 What You Have

✅ **1,680 Instagram posts** formatted for MongoDB
✅ **3,059 JPG images** ready for cloud upload
✅ **938 unique products** with Shopee links
✅ **MongoDB documents** (JSONL and JSON formats)

---

## 🗂️ Generated MongoDB Files

Located in: `your_instagram_activity/threads/parsed_data/`

| File                         | Size   | Format               | Purpose                       |
| ---------------------------- | ------ | -------------------- | ----------------------------- |
| `mongodb_documents.json`     | 1.6 MB | JSON Array           | Bulk import, backup, analysis |
| `mongodb_documents.jsonl`    | 1.3 MB | JSONL (one per line) | **Best for mongoimport**      |
| `MONGODB_IMPORT_COMMANDS.md` | 731 B  | Documentation        | Import commands reference     |

---

## 📋 MongoDB Document Structure

Each document looks like this:

```json
{
  "_id": "instagram_post_1",
  "source": "instagram_threads",
  "post_id": 1,
  "content": {
    "caption": "Set xinh iu cho mí bà nè https://s.shopee.vn/6fb73NNO8P",
    "timestamp": "Jan 17, 2026 9:21 am",
    "parsed_date": "2026-01-17T09:21:00"
  },
  "media": [
    {
      "filename": "17903096388325596.jpg",
      "local_path": "media/17903096388325596.jpg",
      "type": "image",
      "alt_text": "",
      "imgbb": {
        "display_url": "https://i.ibb.co/98W13PY/...",
        "url": "https://i.ibb.co/w04Prt6/...",
        "viewer_url": "https://ibb.co/...",
        "delete_url": "https://ibb.co/.../...",
        "id": "2ndCYJK",
        "image": {
          "url": "https://i.ibb.co/w04Prt6/...",
          "extension": "jpg"
        },
        "thumb": {
          "url": "https://i.ibb.co/2ndCYJK/..."
        },
        "medium": {
          "url": "https://i.ibb.co/98W13PY/..."
        }
      }
    }
  ],
  "products": [
    {
      "url": "https://s.shopee.vn/6fb73NNO8P",
      "source": "s.shopee.vn",
      "platform": "Shopee",
      "product_code": "6fb73NNO8P"
    }
  ],
  "search_text": "set xinh iu...",
  "metadata": {
    "created_at": "2026-02-03T14:37:10.887721",
    "updated_at": "2026-02-03T14:37:10.887724"
  }
}
```

### Key Fields:

- **`_id`**: Unique identifier
- **`content`**: Caption, timestamp, parsed date
- **`media`**: Array of images (with or without ImgBB URLs)
- **`products`**: Array of Shopee links with product codes
- **`search_text`**: Indexed for full-text search
- **`metadata`**: Timestamps for tracking

---

## 🚀 4 Ways to Import to MongoDB

### Option 1: Command Line (mongoimport) ⭐ RECOMMENDED

```bash
# Prerequisites:
# 1. Install MongoDB tools: brew install mongodb-database-tools
# 2. Replace YOUR_CONNECTION_STRING with your MongoDB URI

mongoimport \
  --db instagram_db \
  --collection posts \
  --file mongodb_documents.jsonl \
  --uri "mongodb+srv://user:password@cluster.mongodb.net/instagram_db"
```

**Advantages:**

- ✅ Fastest method
- ✅ No dependencies
- ✅ Progress bar
- ✅ Resume capability

**Example MongoDB URI:**

```
mongodb+srv://user:password@cluster0.abc123.mongodb.net/instagram_db
```

---

### Option 2: MongoDB Shell (mongosh)

```bash
# Connect to MongoDB
mongosh "mongodb+srv://user:password@cluster.mongodb.net/instagram_db"

# In mongosh shell:
# Load and insert documents
const fs = require('fs');
const docs = fs.readFileSync('mongodb_documents.jsonl', 'utf-8')
  .split('\n')
  .filter(line => line.trim())
  .map(line => JSON.parse(line));

db.posts.insertMany(docs);

# Verify
db.posts.countDocuments();  // Should show 1680

# Create indexes for performance
db.posts.createIndex({ "post_id": 1 });
db.posts.createIndex({ "content.timestamp": 1 });
db.posts.createIndex({ "products.url": 1 });
db.posts.createIndex({ "search_text": "text" });
db.posts.createIndex({ "media.imgbb.id": 1 });
```

---

### Option 3: Python + PyMongo

```python
from pymongo import MongoClient
import json

# Connect to MongoDB
client = MongoClient('mongodb+srv://user:password@cluster.mongodb.net/')
db = client.instagram_db
collection = db.posts

# Read and insert documents
documents = []
with open('mongodb_documents.jsonl', 'r') as f:
    for line in f:
        if line.strip():
            documents.append(json.loads(line))

# Insert with error handling
result = collection.insert_many(documents, ordered=False)
print(f"Inserted {len(result.inserted_ids)} documents")

# Create indexes
collection.create_index("post_id")
collection.create_index("content.timestamp")
collection.create_index("products.url")
collection.create_index([("search_text", "text")])

# Verify
print(f"Total documents: {collection.count_documents({})}")
```

---

### Option 4: MongoDB Atlas UI (No Code)

1. **Go to MongoDB Atlas**
   - Navigate to your cluster
   - Click "Collections" tab

2. **Create New Collection**
   - Database: `instagram_db`
   - Collection: `posts`

3. **Use Import Function**
   - Click the three dots → "Import Data"
   - Select file: `mongodb_documents.jsonl`
   - Select format: JSONL

4. **Monitor Progress**
   - Watch import progress bar
   - Wait for completion

---

## 🔄 Adding ImgBB URLs After Upload

When you complete the ImgBB upload, run:

```bash
# Update MongoDB documents with ImgBB URLs
python3 update_json_with_imgbb.py

# Then regenerate MongoDB documents
python3 mongodb_formatter.py

# Re-import to MongoDB (replace documents)
mongoimport \
  --db instagram_db \
  --collection posts \
  --file mongodb_documents.jsonl \
  --mode upsert \
  --upsertFields "_id" \
  --uri "mongodb+srv://..."
```

---

## 📊 Query Examples

After importing, you can query your data:

### Find posts by product

```javascript
db.posts.find({ "products.product_code": "6fb73NNO8P" });
```

### Search by caption

```javascript
db.posts.find({ $text: { $search: "áo dài" } });
```

### Find posts with images

```javascript
db.posts.find({ media: { $exists: true, $ne: [] } });
```

### Get ImgBB URLs for a post

```javascript
db.posts.findOne({ post_id: 1 }, { "media.imgbb.display_url": 1 });
```

### Count posts by platform

```javascript
db.posts.aggregate([
  { $unwind: "$products" },
  { $group: { _id: "$products.platform", count: { $sum: 1 } } },
]);
```

### Find most recommended products

```javascript
db.posts.aggregate([
  { $unwind: "$products" },
  {
    $group: {
      _id: "$products.product_code",
      count: { $sum: 1 },
      urls: { $push: "$products.url" },
    },
  },
  { $sort: { count: -1 } },
  { $limit: 10 },
]);
```

---

## 🎯 Workflow Summary

```
Step 1: Upload Images to ImgBB
  └─ python3 upload_images_imgbb.py (12-13 hours)

Step 2: Update with ImgBB URLs
  └─ python3 update_json_with_imgbb.py (1 min)

Step 3: Generate MongoDB Documents
  └─ python3 mongodb_formatter.py (already done!)

Step 4: Import to MongoDB
  └─ mongoimport command (5-10 minutes)

Step 5: Query & Analyze
  └─ Use MongoDB queries to analyze data
```

---

## 💾 File Sizes & Performance

| Operation                 | Time            | Notes                 |
| ------------------------- | --------------- | --------------------- |
| Parse HTML                | ~2 min          | Already done ✅       |
| Convert WebP→JPG          | ~45 sec         | Already done ✅       |
| Generate MongoDB docs     | ~10 sec         | Already done ✅       |
| Upload to ImgBB           | 12-13 hrs       | Awaiting API key      |
| Import to MongoDB         | 5-10 min        | Single mongoimport    |
| Create indexes            | 2-3 min         | Automatic with import |
| **Total (without ImgBB)** | **~20 minutes** |                       |

---

## 🔍 Verification Checklist

After importing:

```bash
# Check in MongoDB:
1. Count documents
   db.posts.countDocuments()  // Should be 1680

2. Find sample document
   db.posts.findOne()

3. Check indexes
   db.posts.getIndexes()

4. Verify products field
   db.posts.findOne({products: {$ne: []}})

5. Verify media field
   db.posts.findOne({media: {$ne: []}})

6. Test full-text search
   db.posts.find({$text: {$search: "áo dài"}}).count()
```

---

## 🆘 Troubleshooting

### Import fails: "duplicate key error"

```bash
# Solution: Use upsert mode
mongoimport --mode upsert --upsertFields "_id" ...
```

### Too slow on free tier

```bash
# Solutions:
1. Use paid tier (faster servers)
2. Split into batches
3. Increase connection timeout
```

### ImgBB URLs not showing

```bash
# Regenerate after upload completes:
python3 update_json_with_imgbb.py
python3 mongodb_formatter.py
# Re-import with --mode upsert
```

### Missing fields in MongoDB

```bash
# Check with projection:
db.posts.findOne({}, {media: 1, products: 1})
```

---

## 📚 MongoDB Resources

- **Official Docs**: https://docs.mongodb.com/
- **PyMongo Guide**: https://pymongo.readthedocs.io/
- **Atlas Documentation**: https://www.mongodb.com/docs/atlas/
- **Query Language**: https://docs.mongodb.com/manual/reference/operator/query/

---

## 🎁 Bonus Features

### Bulk Update with ImgBB URLs

After uploading images, update all documents:

```python
from pymongo import MongoClient
import json

client = MongoClient('mongodb+srv://...')
db = client.instagram_db

# Load new mapping
with open('imgbb_links_mapping.json') as f:
    mapping = json.load(f)['images']

# Update documents
for filename, urls in mapping.items():
    db.posts.update_many(
        {"media.filename": filename},
        {"$set": {"media.$.imgbb": urls}}
    )
```

### Export MongoDB Data

```bash
# Export to JSON
mongoexport --db instagram_db --collection posts \
  --out backup.json

# Export to CSV
mongoexport --db instagram_db --collection posts \
  --csv --fields "_id,content.caption,products.platform" \
  --out posts.csv
```

---

**Ready to import?**

→ Choose your import method above
→ Run the command with your MongoDB connection string
→ Verify with the checklist
→ Start querying! 🎉
