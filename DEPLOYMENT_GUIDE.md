# 🚀 Deployment Guide - Vimigo Check-in Application

This guide will help you deploy your Vimigo check-in application to **100% FREE** hosting providers (no credit card required).

## 📋 Architecture Overview

- **Frontend**: Next.js 14 + React + TypeScript → **Vercel** (Free)
- **Backend**: Python FastAPI + Playwright → **Render.com** or **Fly.io** (Free tier, no CC required)

---

## 🎯 Part 1: Deploy Backend to Render.com (RECOMMENDED - Truly Free!)

### Why Render.com?
- ✅ **100% Free tier** (no credit card required!)
- ✅ 750 hours/month free (enough for 24/7 operation)
- ✅ Native Docker support
- ✅ Playwright/Chromium works perfectly
- ✅ Easy environment variable management
- ✅ Automatic HTTPS
- ⚠️ Sleeps after 15 minutes of inactivity (first request takes ~30 seconds to wake up)

### Step-by-Step Instructions

#### 1. Sign Up for Render
1. Go to [render.com](https://render.com)
2. Click "Get Started for Free"
3. Sign up with GitHub (recommended for auto-deployment)
4. **No credit card required!**

#### 2. Create New Web Service
1. Click "New +" button (top right)
2. Select "Web Service"
3. Click "Connect a repository" or use "Public Git repository"
4. If connecting GitHub:
   - Authorize Render to access your repos
   - Select your `vimigo-check-in` repository
5. If using public repo:
   - Enter your repo URL: `https://github.com/yourusername/vimigo-check-in`

#### 3. Configure Web Service
Fill in the following settings:

- **Name**: `vimigo-backend` (or any name you prefer)
- **Region**: Singapore (closest to Malaysia/Southeast Asia)
- **Branch**: `main` (or your default branch)
- **Root Directory**: `backend`
- **Runtime**: **Docker** ⚠️ (Important! Select Docker, not Python)
- **Instance Type**: **Free** (select the free tier)

#### 4. Add Environment Variables
Scroll down to "Environment Variables" section and click "Add Environment Variable".

Add these variables one by one:

**Required Variables:**

| Key | Value | Description |
|-----|-------|-------------|
| `VIMIGO_EMAIL` | `your-email@example.com` | Your Vimigo login email |
| `VIMIGO_PASSWORD` | `your-password` | Your Vimigo password |
| `FIXED_LATITUDE` | `3.1390` | Your office GPS latitude |
| `FIXED_LONGITUDE` | `101.6869` | Your office GPS longitude |
| `AUTOMATION_API_KEY` | `e0b6cce7f50eb2e267f588174d02b7a49435da96d50c79b2da6c2530081ba05a` | Security key for API |

**Optional (add after first deploy):**

| Key | Value |
|-----|-------|
| `ALLOWED_ORIGINS` | `https://your-app.vercel.app` |
| `HISTORY_FILE` | `/app/data/history.jsonl` |

⚠️ **Note**: Leave `ALLOWED_ORIGINS` as `*` for first deployment. Update it after deploying frontend.

#### 5. Deploy Backend
1. Click "Create Web Service" button at the bottom
2. Render will start building your Docker image
3. Wait 5-10 minutes for the build to complete
4. Watch the logs for any errors

#### 6. Get Your Backend URL
1. Once deployment is complete, you'll see your service URL at the top
2. It will look like: `https://vimigo-backend.onrender.com`
3. **Copy this URL** - you'll need it for the frontend!

#### 7. Test Your Backend
Open your backend URL in a browser: `https://vimigo-backend.onrender.com`

You should see:
```json
{
  "name": "Vimigo Check-in API (Browser Automation)",
  "version": "2.0.0",
  "status": "running"
}
```

✅ If you see this, your backend is deployed successfully!

---

## 🎨 Part 2: Deploy Frontend to Vercel

### Why Vercel?
- ✅ Made for Next.js (creators of Next.js)
- ✅ Generous free tier
- ✅ Global CDN
- ✅ Automatic HTTPS
- ✅ Zero configuration

### Step-by-Step Instructions

#### 1. Sign Up for Vercel
1. Go to [vercel.com](https://vercel.com)
2. Click "Start Deploying"
3. Sign up with GitHub (recommended)

#### 2. Import Your Project
1. Click "Add New..." → "Project"
2. Import your `vimigo-check-in` repository
3. Vercel will auto-detect Next.js

#### 3. Configure Build Settings
1. **Framework Preset**: Next.js (auto-detected)
2. **Root Directory**: `frontend`
3. **Build Command**: `npm run build` (default)
4. **Output Directory**: `.next` (default)

#### 4. Add Environment Variables
Click "Environment Variables" and add:

| Key | Value |
|-----|-------|
| `NEXT_PUBLIC_API_URL` | `https://vimigo-backend.onrender.com` |

Replace `vimigo-backend.onrender.com` with your actual Render backend URL from Part 1.

#### 5. Deploy Frontend
1. Click "Deploy"
2. Wait for build (~1-2 minutes)
3. Once deployed, copy your Vercel URL (e.g., `https://vimigo-check-in.vercel.app`)

---

## 🔄 Part 3: Connect Frontend & Backend

### Update Render CORS Settings

1. Go back to your Render dashboard
2. Click on your backend service (`vimigo-backend`)
3. Go to "Environment" tab
4. Add or update the `ALLOWED_ORIGINS` variable:

```
ALLOWED_ORIGINS=https://your-app.vercel.app
```

Replace `your-app.vercel.app` with your actual Vercel URL.

5. Click "Save Changes"
6. Render will automatically redeploy with the new settings (~2-3 minutes)

---

## ✅ Part 4: Test Your Deployment

### Test Backend Health
Open your browser and visit:
```
https://vimigo-backend.onrender.com/
```

⚠️ **First request may take 30 seconds** as Render wakes up your service.

You should see:
```json
{
  "name": "Vimigo Check-in API (Browser Automation)",
  "version": "2.0.0",
  "status": "running"
}
```

### Test Frontend
1. Visit your Vercel URL: `https://your-app.vercel.app`
2. Enter your Vimigo credentials
3. Click "Login" (may take 30s on first try)
4. Test check-in functionality

### Test API Endpoint (Optional)
Use curl or terminal to test the quick check-in endpoint:

```bash
curl -X POST https://vimigo-backend.onrender.com/api/quick-checkin \
  -H "x-api-key: e0b6cce7f50eb2e267f588174d02b7a49435da96d50c79b2da6c2530081ba05a" \
  -H "Content-Type: application/json"
```

---

## 🔧 Alternative Option 1: Deploy Backend to Fly.io

Fly.io offers a truly free tier with **no sleep time** (always on!):

### Step-by-Step Instructions

#### 1. Install Fly CLI
```bash
# macOS
brew install flyctl

# Linux
curl -L https://fly.io/install.sh | sh

# Windows
powershell -Command "iwr https://fly.io/install.ps1 -useb | iex"
```

#### 2. Sign Up and Login
```bash
fly auth signup  # or: fly auth login
```

#### 3. Launch Your App
```bash
cd backend
fly launch --dockerfile Dockerfile

# Answer the prompts:
# - App name: vimigo-backend (or any name)
# - Region: Singapore (sin)
# - Database: No
# - Deploy now: No (we need to set env vars first)
```

#### 4. Set Environment Variables
```bash
fly secrets set VIMIGO_EMAIL="your-email@example.com"
fly secrets set VIMIGO_PASSWORD="your-password"
fly secrets set FIXED_LATITUDE="3.1390"
fly secrets set FIXED_LONGITUDE="101.6869"
fly secrets set AUTOMATION_API_KEY="e0b6cce7f50eb2e267f588174d02b7a49435da96d50c79b2da6c2530081ba05a"
fly secrets set ALLOWED_ORIGINS="https://your-app.vercel.app"
```

#### 5. Deploy
```bash
fly deploy
```

#### 6. Get Your URL
```bash
fly status
# Your URL will be: https://vimigo-backend.fly.dev
```

**Benefits of Fly.io:**
- ✅ No sleep time (always responsive)
- ✅ Better performance than Render
- ✅ Free tier includes 3 VMs
- ✅ Great for Playwright/browser automation

---

## 🔧 Alternative Option 2: Koyeb (No Credit Card)

Another great free option:

#### 1. Sign Up
1. Go to [koyeb.com](https://koyeb.com)
2. Sign up with GitHub (no credit card!)

#### 2. Deploy
1. Click "Create App"
2. Select "GitHub" as source
3. Choose your repository
4. Configure:
   - **Builder**: Docker
   - **Dockerfile path**: `backend/Dockerfile`
   - **Port**: 8000
   - **Instance**: Free tier

#### 3. Add Environment Variables
Same as Render (see Part 1, Step 4)

#### 4. Deploy
Click "Deploy" and wait ~5 minutes.

**Benefits of Koyeb:**
- ✅ No credit card needed
- ✅ Always on (no sleep)
- ✅ Good performance
- ✅ Auto-scaling

---

## 📱 Bonus: Mobile Quick Check-in

Once deployed, you can use iOS Shortcuts or Android Tasker for automated check-ins:

### iOS Shortcut Example
1. Open Shortcuts app
2. Create new shortcut
3. Add "Get Contents of URL" action:
   - URL: `https://vimigo-backend.onrender.com/api/quick-checkin`
   - Method: POST
   - Headers: `x-api-key: e0b6cce7f50eb2e267f588174d02b7a49435da96d50c79b2da6c2530081ba05a`

4. Save and set automation to run daily at 9 AM

---

## 🎯 Summary

After deployment, you'll have:

- ✅ **Frontend**: `https://your-app.vercel.app`
- ✅ **Backend**: `https://vimigo-backend.onrender.com` (or fly.dev/koyeb)
- ✅ **API Docs**: `https://vimigo-backend.onrender.com/docs`
- ✅ **Quick Check-in**: POST to `/api/quick-checkin` with API key

---

## 🐛 Troubleshooting

### Frontend can't connect to backend
- Check `NEXT_PUBLIC_API_URL` environment variable in Vercel
- Verify CORS settings (`ALLOWED_ORIGINS`) in your backend host
- Wait 30 seconds on first request (Render wake-up time)
- Check backend logs for errors

### Backend deployment fails
- Check build logs in Render/Fly.io dashboard
- Ensure all required environment variables are set
- Verify Dockerfile syntax
- Make sure Root Directory is set to `backend`

### Playwright/Chromium errors
- Docker image includes Chromium pre-installed
- Check memory usage (Render free tier: 512MB RAM)
- Headless mode is already enabled
- Try restarting the service if browser crashes

### CORS errors in browser console
- Update `ALLOWED_ORIGINS` to include your Vercel domain
- Format: `https://your-app.vercel.app` (include https://)
- Save changes and wait for auto-redeploy
- Clear browser cache and try again

### "Service Unavailable" or 503 errors
- **Render**: First request takes ~30 seconds to wake up
- **Solution**: Wait patiently or use Fly.io/Koyeb for always-on hosting
- Keep a tab open to prevent sleep (not recommended for production)

### Frontend shows "Network Error"
- Check if backend URL is correct in Vercel env vars
- Test backend directly in browser first
- Look for typos in the URL (common mistake!)

---

## 💰 Cost Breakdown

| Service | Free Tier | Limits | Sleep Time |
|---------|-----------|--------|------------|
| **Vercel** | Free forever | 100GB bandwidth/month | Never |
| **Render** | Free forever | 750 hours/month | 15 min inactivity |
| **Fly.io** | Free forever | 3 VMs, limited resources | Never |
| **Koyeb** | Free forever | Limited resources | Never |

**Total Cost**: **$0/month** (100% FREE!)

### Recommendation by Use Case:

- 🏃 **Best for daily use**: Fly.io or Koyeb (no sleep time)
- 💰 **Simplest setup**: Render.com (easiest to get started)
- ⚡ **Best performance**: Fly.io (closest to Singapore)
- 🎓 **Best for learning**: Render.com (great UI, easy debugging)

---

## 🔐 Security Checklist

- [ ] Changed `AUTOMATION_API_KEY` to a unique value
- [ ] Set `ALLOWED_ORIGINS` to your specific Vercel URL (not `*`)
- [ ] Never committed `.env` files to Git
- [ ] Using HTTPS for all endpoints
- [ ] Credentials stored as environment variables only

---

## 🚀 Next Steps

1. Set up custom domain (optional)
2. Enable monitoring with Railway/Vercel dashboards
3. Set up automatic check-in schedule
4. Create mobile shortcuts for quick access

Happy deploying! 🎉
