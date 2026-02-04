# 🚀 Quick Start Guide

## Prerequisites

- Python 3.8+
- Node.js 18+
- MongoDB running on `mongodb://localhost:27017`

## 1. Setup Backend (2 minutes)

```bash
# Install Python dependencies
cd backend
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your MongoDB URI and ImgBB API key

# Import data to MongoDB
python app/services/import_data.py
```

## 2. Start Backend (1 minute)

```bash
# From backend directory
python main.py
```

✅ Backend running on http://localhost:8000

## 3. Start Frontend (1 minute)

```bash
# Open new terminal, navigate to frontend
cd frontend
npm run dev
```

✅ Frontend running on http://localhost:5174

## 4. Test the Application

1. Open http://localhost:5174 in your browser
2. You should see:
   - Dashboard with statistics
   - Posts grid showing your Instagram data
   - Navigation for Posts/Images/Products

## 5. API Documentation

Visit http://localhost:8000/docs for interactive API documentation (Swagger UI)

## Troubleshooting

**MongoDB not running?**

```bash
brew services start mongodb-community
# or
mongod --config /usr/local/etc/mongod.conf
```

**Port already in use?**

- Backend: Edit `backend/main.py` line 72, change port
- Frontend: Port will auto-increment to 5175, 5176, etc.

**No data showing?**

```bash
# Make sure you've imported data
python backend/app/services/import_data.py
```

## Next Steps

1. Parse your Instagram export: `python parse_threads.py`
2. Upload images to ImgBB: `python upload_images_imgbb_v2.py`
3. Update JSON with URLs: `python update_json_with_imgbb.py`
4. Re-import to MongoDB: `python backend/app/services/import_data.py`
