# Render Deployment Guide - TDIS Application

## Current Status

Your Render backend is currently **not working** because:
1. ❌ SQLite with persistent disk requires a paid plan
2. ❌ Database connection is failing

## Solution: Use Supabase PostgreSQL (Free)

You already created a Supabase database. Here's how to connect it:

---

## Step-by-Step Deployment

### 1. Update Render Environment Variables

Go to your **tdis-backend** service on Render:
1. Click **"Environment"** tab
2. Update/Add these variables:

**Required:**
```
DATABASE_URL = postgresql://postgres:YOUR_PASSWORD@db.yppqmliwgyqueqlhkivc.supabase.co:5432/postgres
UPLOAD_FOLDER = /tmp/uploads
LOGS_FOLDER = /tmp/logs
SEED_DEFAULT_USERS = true
ENABLE_AI_EXTRACTION = true
OPENAI_API_KEY = your-openai-api-key-here
```

**Replace:**
- `YOUR_PASSWORD` with your Supabase database password from setup

**Optional (if removed):**
```
CORS_ORIGINS = https://tdis-frontend.onrender.com,http://localhost:3000
SECRET_KEY = (auto-generated)
```

3. Click **"Save Changes"**

---

### 2. Remove Disk Configuration (if exists)

Since persistent disks require paid plan:
1. Go to **"Settings"** tab
2. If you see a "Disks" section, remove any disk
3. We'll use `/tmp` for uploads (ephemeral, but free)

---

### 3. What DATABASE_URL Should Be

Your Supabase connection string from earlier:
```
postgresql://postgres:YOUR_PASSWORD@db.yppqmliwgyqueqlhkivc.supabase.co:5432/postgres
```

Get the correct password from your Supabase project settings.

---

### 4. Verify Deployment

After saving environment variables:
1. Render will auto-redeploy (takes 2-3 minutes)
2. Check logs for:
   ```
   AI Extraction Agent initialized with model: gpt-4o-mini
   Database tables created/verified
   Created user: Elsie (admin=True)
   Application initialized successfully
   ```

3. Visit: `https://tdis.onrender.com/api/health`
   Should show:
   ```json
   {
     "status": "healthy",
     "database": "connected",
     "cache": "...",
     "version": "1.0.0"
   }
   ```

---

### 5. Deploy Frontend (if not done)

1. Go to Render Dashboard
2. Click **"New +"** → **"Static Site"**
3. Connect your GitHub repo (SetladiElsie/TDIS)
4. Branch: `develop`
5. Build Command:
   ```
   cd frontend && npm install && REACT_APP_API_URL=https://tdis.onrender.com/api npm run build
   ```
6. Publish Directory: `frontend/build`
7. Click **"Create Static Site"**

---

## Important Notes

### File Uploads (Using /tmp)

**⚠️ Limitations:**
- Files stored in `/tmp` are **ephemeral** (deleted on restart)
- Not suitable for long-term storage
- OK for temporary processing then download

**Solutions:**
1. **Use cloud storage** (AWS S3, Cloudflare R2, Backblaze B2)
2. **Upgrade to paid plan** for persistent disk
3. **Accept temporary storage** (files only during processing)

### Database

**✅ Supabase PostgreSQL:**
- Free 500MB
- Never expires
- Always persistent
- Good for production

---

## Current Configuration Summary

**Backend:**
- Platform: Render (free tier)
- Database: Supabase PostgreSQL (free)
- Storage: /tmp (ephemeral)
- AI: OpenAI GPT-4o-mini enabled

**Frontend:**
- Platform: Render (static site, free)
- Build: React production build

**Cost:** $0/month (completely free!)

---

## Troubleshooting

### Database not connecting
- Check DATABASE_URL is correct
- Password must match Supabase password
- Format: `postgresql://` not `postgres://`

### Files disappearing
- `/tmp` files are deleted on restart
- This is normal for free tier
- Upgrade or use cloud storage

### AI not working
- Check OPENAI_API_KEY is set
- Check ENABLE_AI_EXTRACTION=true
- Verify OpenAI account has credits

---

## Next Steps

1. ✅ Update DATABASE_URL on Render
2. ✅ Wait for redeploy
3. ✅ Test: https://tdis.onrender.com/api/health
4. ✅ Login with: elsie@tia-solutions.co.za / TempPass123!
5. ✅ Upload and test extraction

Your app will be fully deployed and working! 🚀
