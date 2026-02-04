# Instagram Threads Data Pipeline

Complete automation for parsing, converting, uploading, and storing Instagram Threads data with duplicate detection.

## 📊 What This Does

1. **Parses** Instagram Threads HTML export → 1,680 posts
2. **Converts** WebP images to JPG → 3,059 images
3. **Uploads** to ImgBB with duplicate detection → Cloud URLs
4. **Stores** JSON with all mappings
5. **Optional**: Import to MongoDB

## ⚙️ Setup (5 minutes)

### Step 1: Create .env Configuration File

```bash
cp .env.example .env
```

Edit `.env` and add your API key:
```
IMGBB_API_KEY=your_actual_api_key_here
```

**Get free API key:** https://imgbb.com/api

### Step 2: Install Dependencies

```bash
pip3 install beautifulsoup4 Pillow requests python-dotenv
```

### Step 3: Run Pipeline

```bash
python3 parse_threads.py
python3 upload_images_imgbb_v2.py
python3 update_json_with_imgbb.py
```

## 🔑 API Key Placement - ANSWER TO YOUR QUESTION

### Best Practice: Use .env File ⭐

**Where to put your key:**

1. **Copy the template:**
   ```bash
   cp .env.example .env
   ```

2. **Edit the .env file:**
   ```bash
   nano .env
   # or your preferred editor
   ```

3. **Add your ImgBB API key:**
   ```
   IMGBB_API_KEY=your_actual_key_here
   ```

4. **Save and close** (Ctrl+X in nano, then Y, then Enter)

5. **Run the script:**
   ```bash
   python3 upload_images_imgbb_v2.py
   ```

The script automatically loads your key from the `.env` file. No hardcoding needed!

### Why .env?
- ✅ Secure (not in your code)
- ✅ Easy to update
- ✅ Safe for Git (.gitignore it)
- ✅ Works with environment variables

### Alternative Options:
- **Environment Variable**: `export IMGBB_API_KEY='your_key'` then run script
- **Fallback**: If no .env exists, script will ask you to enter key interactively

## 📁 Project Structure

```
/
├── parse_threads.py              Extract posts from HTML
├── upload_images_imgbb_v2.py     Upload images with dedup
├── update_json_with_imgbb.py     Add cloud URLs to JSON
├── mongodb_formatter.py          MongoDB integration (optional)
│
├── .env.example                  Template (copy to .env)
├── .env                          Your config (create from .env.example)
│
├── README.md                     This file
├── INDEX.md                      Full detailed guide
├── MONGODB_GUIDE.md              MongoDB setup
│
└── Data/
    ├── media/                    3,059 JPG images
    ├── your_instagram_activity/  JSON outputs
    └── start_here.html           Original export
```

## 📊 Results

After running the pipeline:

- **1,680 posts** extracted from Threads
- **3,059 images** converted to JPG and uploaded
- **938 products** identified
- **Cloud URLs** for all images
- **JSON files** with complete mappings

## 🚀 Quick Start

```bash
# 1. Create .env
cp .env.example .env
nano .env  # Add IMGBB_API_KEY=...

# 2. Install dependencies
pip3 install beautifulsoup4 Pillow requests python-dotenv

# 3. Run pipeline
python3 parse_threads.py
python3 upload_images_imgbb_v2.py
python3 update_json_with_imgbb.py

# Done! 🎉
```

## ✨ Features

✅ Duplicate detection (skip identical images)
✅ Auto resume (handles interruptions)
✅ Parallel uploads (3 workers)
✅ JSON export with organization
✅ CSV export (spreadsheet-ready)
✅ MongoDB integration (optional)
✅ Secure API keys (environment variables)
✅ Progress tracking (real-time updates)

## 🛠️ Troubleshooting

**"API key not found"**
```bash
cp .env.example .env
nano .env  # Add your key
```

**"ModuleNotFoundError"**
```bash
pip3 install beautifulsoup4 Pillow requests python-dotenv
```

**"Upload timeout"**
Run again - script resumes from where it stopped.

## 📚 More Information

- **Full Guide**: See `INDEX.md`
- **MongoDB**: See `MONGODB_GUIDE.md`
- **Get API Key**: https://imgbb.com/api

---

**Ready?** Create your `.env` file and run the scripts! 🚀
