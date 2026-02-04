# Instagram Threads Data Pipeline

Complete automation for parsing, converting, uploading, and storing Instagram Threads data with duplicate detection.

## 📋 Business Requirements

### Business Context

A content creator/business owner needs to manage and analyze their Instagram Threads data export from Meta. The current challenge is that Instagram data exports come as raw HTML files with embedded images and links, making it difficult to:

- Track product posts and associated images
- Identify which posts contain product links (Shopee, TikTok Shop)
- Separate main content posts from reply comments
- Host images externally for faster access
- Search and filter through historical posts

### Business Objectives

1. **Data Organization**: Transform unstructured HTML export into structured, searchable database
2. **Product Tracking**: Identify and catalog all product links from posts (excluding replies)
3. **Image Management**: Convert and host images on CDN (ImgBB) for better accessibility
4. **Data Accessibility**: Provide web interface for easy browsing, searching, and filtering
5. **Automation**: Minimize manual work through automated parsing and upload pipeline

### User Needs

As a content creator managing Instagram Threads data, I need to:

- **Extract posts** from Instagram HTML export into structured format
- **Identify products** by extracting Shopee and TikTok Shop links from captions
- **Distinguish content types** between main posts and reply comments
- **Convert images** from WebP to JPG format for compatibility
- **Upload images** to cloud storage (ImgBB) with duplicate detection
- **Store data** in MongoDB for fast querying and retrieval
- **Access via web UI** to browse posts, view images, and search products
- **Track statistics** such as total posts, images, and products

### Functional Requirements

#### Data Parsing (parse_threads.py)

- **FR-1**: Parse Instagram Threads HTML export (threads_and_replies.html)
- **FR-2**: Extract post metadata: post_id, caption, timestamp
- **FR-3**: Extract images with local paths (convert .webp references to .jpg)
- **FR-4**: Detect reply posts using "Is reply: true/false" in HTML
- **FR-5**: Extract product URLs only from main posts (not replies)
- **FR-6**: Identify product platform (Shopee, TikTok Shop) from URL patterns
- **FR-7**: Export structured data to JSON format
- **FR-8**: Generate statistics report (total posts, images, products)

#### Image Processing (upload_images_imgbb_v2.py)

- **FR-9**: Upload JPG images to ImgBB CDN
- **FR-10**: Implement duplicate detection to skip already-uploaded images
- **FR-11**: Handle upload errors with retry logic
- **FR-12**: Track upload progress with real-time status
- **FR-13**: Store ImgBB URLs for future reference

#### Backend API (FastAPI)

- **FR-14**: Provide REST API endpoints for CRUD operations
- **FR-15**: Support post pagination and filtering (has_images, has_products)
- **FR-16**: Enable caption search functionality
- **FR-17**: List images with ImgBB URLs
- **FR-18**: Group products by platform
- **FR-19**: Provide database statistics endpoint
- **FR-20**: Support CORS for React frontend access

#### Frontend Web Interface (React + Vite)

- **FR-21**: Display dashboard with key metrics (posts, images, products)
- **FR-22**: Show posts in responsive grid layout
- **FR-23**: Display post images in gallery format
- **FR-24**: Indicate product count per post with badge
- **FR-25**: Navigate between Posts/Images/Products views
- **FR-26**: Format timestamps in readable format
- **FR-27**: Truncate long captions with "read more" indicator

#### Data Storage (MongoDB)

- **FR-28**: Store posts with embedded images and products
- **FR-29**: Support efficient querying by post_id, timestamp, caption
- **FR-30**: Maintain referential integrity between posts, images, products

#### Data Quality & Validation

- **FR-31**: Validate complete post items before inserting to main collection
- **FR-32**: Verify post has all 3 required components: image(s), caption, product link(s)
- **FR-33**: Route incomplete posts to `pending_review` collection for manual review
- **FR-34**: Flag posts missing images in pending collection
- **FR-35**: Flag posts missing caption in pending collection
- **FR-36**: Flag posts missing Shopee/product links in pending collection
- **FR-37**: Provide admin interface to review and complete pending posts
- **FR-38**: Support moving posts from pending to main collection after completion

### Data Constraints

#### 🔴 PRIMARY CONSTRAINT: Complete Post Validation (TOP PRIORITY)

**This is the CRITICAL BUSINESS RULE that determines database insertion.**

A post item is **ONLY inserted** into the main `posts` collection if and only if it contains **ALL 3 required components:**

```
✅ COMPLETE POST ITEM = Image(s) + Caption + Shopee Link
❌ INCOMPLETE POST ITEM = Missing ANY of the above → Pending Review
```

**Validation Decision Matrix:**

| Has Image(s) | Has Caption | Has Shopee Link | Decision   | Collection       |
| ------------ | ----------- | --------------- | ---------- | ---------------- |
| ✅ Yes       | ✅ Yes      | ✅ Yes          | **ACCEPT** | `posts` (main)   |
| ❌ No        | ✅ Yes      | ✅ Yes          | **REJECT** | `pending_review` |
| ✅ Yes       | ❌ No       | ✅ Yes          | **REJECT** | `pending_review` |
| ✅ Yes       | ✅ Yes      | ❌ No           | **REJECT** | `pending_review` |
| ❌ No        | ❌ No       | ✅ Yes          | **REJECT** | `pending_review` |
| ❌ No        | ✅ Yes      | ❌ No           | **REJECT** | `pending_review` |
| ✅ Yes       | ❌ No       | ❌ No           | **REJECT** | `pending_review` |
| ❌ No        | ❌ No       | ❌ No           | **REJECT** | `pending_review` |

**Any combination that is NOT (✅ Yes, ✅ Yes, ✅ Yes) = Pending Review**

#### Detailed Preconditions for Main Collection Insertion

A post item is considered **complete** and ready for insertion into the main `posts` collection when it meets ALL of the following criteria:

1. **HAS Image(s)** ⚠️ MANDATORY
   - Must contain at least one image object in `images[]` array
   - Image must have valid `src` path pointing to existing JPG file
   - Validation: `images.length > 0 && images[0].src.endsWith('.jpg')`
   - **Missing = REJECT to pending_review**

2. **HAS Caption** ⚠️ MANDATORY
   - Must contain non-empty `caption` field
   - Caption must be a string with at least 1 character
   - Validation: `caption && caption.trim().length > 0`
   - **Missing = REJECT to pending_review**

3. **HAS Shopee Link** ⚠️ MANDATORY
   - Must contain at least one product object in `products[]` array
   - Product URL must be from Shopee platform
   - Validation: `products.length > 0 && products.some(p => p.platform === 'Shopee')`
   - **Missing = REJECT to pending_review**

#### Incomplete Post Handling

Posts that **FAIL** to meet any of the above criteria are routed to the `pending_review` collection with:

```javascript
{
  ...post_data,                    // Original post data
  validation_status: "incomplete", // Status flag
  missing_fields: [],              // Array of missing components
  review_status: "pending",        // Review state
  flagged_at: DateTime,            // Timestamp when flagged
  review_notes: ""                 // For manual reviewer notes
}
```

**Missing Field Indicators:**

- `missing_fields: ["image"]` - No images found
- `missing_fields: ["caption"]` - Caption is empty or null
- `missing_fields: ["shopee_link"]` - No Shopee product links found
- `missing_fields: ["image", "caption"]` - Multiple fields missing

#### Database Collections

**Main Collection: `posts`**

- Contains only validated, complete posts
- All posts have images + caption + Shopee link
- Used for production queries and frontend display

**Pending Collection: `pending_review`**

- Contains incomplete posts requiring manual review
- Includes validation failure reasons
- Admin can review, complete, and migrate to main collection

#### Validation Flow

```
Parse Post from HTML
        ↓
    Validate
        ↓
   ┌────────┐
   │Complete?│
   └────┬───┘
        │
    ┌───┴───┐
   Yes      No
    │        │
    ↓        ↓
  posts   pending_review
(main)    (manual review)
```

### Technical Requirements

#### Performance

- **TR-1**: Parse 1,680+ posts within 10 seconds
- **TR-2**: Handle 3,000+ images without memory issues
- **TR-3**: API response time < 500ms for list operations
- **TR-4**: Frontend loads within 2 seconds

#### Scalability

- **TR-5**: Support up to 10,000 posts
- **TR-6**: Handle concurrent frontend users
- **TR-7**: Efficient MongoDB indexing for fast queries

#### Reliability

- **TR-8**: Resume image upload on interruption (no re-upload)
- **TR-9**: Validate data integrity during parsing
- **TR-10**: Handle missing images gracefully
- **TR-11**: Provide error messages for failed operations

#### Security

- **TR-12**: Store API keys in environment variables (.env)
- **TR-13**: Exclude sensitive folders from git (.gitignore)
- **TR-14**: Sanitize user inputs in API endpoints
- **TR-15**: Use MongoDB connection with authentication support

#### Maintainability

- **TR-16**: Modular code structure (separate parsing, upload, API logic)
- **TR-17**: Comprehensive documentation (README, guides)
- **TR-18**: Environment-based configuration (.env files)
- **TR-19**: Consistent code style and naming conventions

### Success Criteria

1. ✅ **Data Accuracy**: 100% of posts parsed correctly with proper classification (main post vs reply)
2. ✅ **Product Detection**: 866 posts with products identified (no false positives from replies)
3. ✅ **Image Conversion**: All 3,062 images converted from WebP to JPG
4. ✅ **CDN Upload**: Images uploaded to ImgBB with public URLs
5. ✅ **API Availability**: Backend responds with < 500ms on average
6. ✅ **UI Usability**: Web interface loads and displays data without errors
7. ✅ **Data Persistence**: MongoDB stores all data reliably
8. ✅ **Search Functionality**: Caption search returns relevant results

### Constraints

- **Budget**: Free tier services only (ImgBB free API)
- **Infrastructure**: Local MongoDB instance (no cloud hosting required)
- **Timeline**: Immediate use (no long-term development)
- **Platform**: macOS development environment

### Assumptions

- Instagram data export format remains consistent
- ImgBB API maintains free tier with sufficient quota
- User has MongoDB installed and running locally
- Product URLs follow predictable patterns (Shopee, TikTok Shop domains)

## 📋 Technical Requirements

### System Requirements

- **Python**: 3.8 or higher
- **Node.js**: 18 or higher
- **MongoDB**: Local instance running on port 27017

### Python Dependencies

```bash
# Data parsing and image processing
beautifulsoup4>=4.12.0
Pillow>=10.0.0
requests>=2.31.0
python-dotenv>=1.0.0

# Backend (FastAPI)
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
motor>=3.3.2
pymongo>=4.6.0
pydantic>=2.5.0
```

### Frontend Dependencies

```bash
# Installed automatically with npm install
react>=18.0.0
vite>=7.0.0
```

### API Keys

- **ImgBB API Key**: Free tier available at https://imgbb.com/api

## �📊 What This Does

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
├── backend/                      FastAPI application
│   ├── main.py                   Application entry point
│   ├── requirements.txt          Python dependencies
│   ├── .env.example              Environment config template
│   └── app/
│       ├── models/               Data models & DB connection
│       │   ├── database.py       MongoDB connection manager
│       │   └── schemas.py        Pydantic models
│       ├── routes/               API endpoints
│       │   ├── posts.py          Posts CRUD operations
│       │   ├── images.py         Image management
│       │   └── products.py       Product endpoints
│       └── services/             Business logic
│           └── import_data.py    JSON to MongoDB import
│
├── frontend/                     React application
│   ├── src/
│   │   ├── App.jsx               Main component
│   │   ├── App.css               Styling
│   │   └── services/
│   │       └── api.js            API client
│   ├── package.json              Node dependencies
│   └── vite.config.js            Vite configuration
│
├── parse_threads.py              Extract posts from HTML
├── upload_images_imgbb_v2.py     Upload images with dedup
├── update_json_with_imgbb.py     Add cloud URLs to JSON
├── mongodb_formatter.py          MongoDB integration
│
├── .env.example                  Template (copy to .env)
├── .env                          Your config (create from .env.example)
│
├── README.md                     This file
├── INDEX.md                      Full detailed guide
├── MONGODB_GUIDE.md              MongoDB setup
├── QUICKSTART.md                 Quick start guide
│
└── Data/
    ├── media/                    3,059 JPG images
    ├── your_instagram_activity/  JSON outputs
    └── start_here.html           Original export
```

## 🗂️ Data Structure & Relationships

### Database Schema (MongoDB)

**Collection: `posts`**

```javascript
{
  post_id: Integer,           // Unique post identifier
  caption: String,            // Post caption text
  timestamp: String,          // Post creation time (ISO format)
  is_reply: Boolean,          // Whether post is a reply
  images: [Image],            // Array of image objects
  products: [Product],        // Array of product objects
  created_at: DateTime        // Import timestamp
}
```

**Embedded: `Image` (within posts)**

```javascript
{
  src: String,                // Local file path (e.g., "media/17991535103871367.jpg")
  alt: String,                // Alt text description
  type: String,               // Media type ("image")
  imgbb_url: String           // Cloud CDN URL (after upload)
}
```

**Embedded: `Product` (within posts)**

```javascript
{
  url: String,                // Full product URL
  source: String,             // Source type ("caption")
  path: String,               // URL path component
  platform: String,           // Platform name ("Shopee", "TikTok Shop")
  product_code: String        // Extracted product identifier
}
```

### Relationships

```
Post (1) ──┬──> (N) Images
           │
           └──> (N) Products
```

- **One-to-Many**: Each Post contains 0-N Images
- **One-to-Many**: Each Post contains 0-N Products
- **Embedded Documents**: Images and Products are embedded within Post documents
- **No Separate Collections**: Images and Products are not stored in separate collections

### Data Flow

```
Instagram HTML Export
        ↓
   parse_threads.py
        ↓
  JSON File (image_caption_product_mapping.json)
        ↓
   import_data.py
        ↓
   MongoDB (posts collection)
        ↓
  FastAPI Backend (API endpoints)
        ↓
   React Frontend (UI)
```

### Key Constraints

- `post_id`: Unique identifier for each post
- `is_reply`: Products only extracted from posts where `is_reply = false`
- `images[].src`: Must end with `.jpg` extension
- `products[].platform`: Extracted from URL patterns (Shopee, TikTok Shop)

### Example Document

```json
{
  "post_id": 1234,
  "caption": "Check out this product: https://shopee.vn/...",
  "timestamp": "2024-11-15T10:30:00Z",
  "is_reply": false,
  "images": [
    {
      "src": "media/17991535103871367.jpg",
      "alt": "Product photo",
      "type": "image",
      "imgbb_url": "https://i.ibb.co/abc123/image.jpg"
    }
  ],
  "products": [
    {
      "url": "https://shopee.vn/product.123",
      "source": "caption",
      "path": "/product.123",
      "platform": "Shopee",
      "product_code": "123"
    }
  ],
  "created_at": "2025-02-04T12:00:00Z"
}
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
