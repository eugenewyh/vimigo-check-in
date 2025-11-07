# ⚡ Quick Start - Deploy in 15 Minutes

**100% FREE deployment** (no credit card required!)

---

## 🎯 Choose Your Backend Host

### Option 1: Render.com (Easiest - Recommended for beginners)
✅ Easiest to set up (web UI)
⚠️ Sleeps after 15 min (30s wake time)

### Option 2: Fly.io (Best Performance)
✅ No sleep time (always on)
✅ Best for daily use
⚠️ Requires CLI installation

### Option 3: Koyeb
✅ No sleep time
✅ Easy web UI
✅ Good balance

---

## 📋 Step 1: Deploy Backend (Choose ONE)

### Using Render.com (Easiest)

1. Go to [render.com](https://render.com) → Sign up with GitHub
2. Click "New +" → "Web Service"
3. Connect your `vimigo-check-in` repository
4. Configure:
   ```
   Name: vimigo-backend
   Region: Singapore
   Branch: main
   Root Directory: backend
   Runtime: Docker ⚠️ (Important!)
   Instance Type: Free
   ```

5. Add environment variables (click "Add Environment Variable"):
   ```
   VIMIGO_EMAIL = your-email@example.com
   VIMIGO_PASSWORD = your-password
   FIXED_LATITUDE = 3.1390
   FIXED_LONGITUDE = 101.6869
   AUTOMATION_API_KEY = e0b6cce7f50eb2e267f588174d02b7a49435da96d50c79b2da6c2530081ba05a
   ```

6. Click "Create Web Service"
7. Wait 5-10 minutes
8. **Copy your URL**: `https://vimigo-backend.onrender.com`

---

### Using Fly.io (Best Performance)

1. Install Fly CLI:
   ```bash
   # macOS
   brew install flyctl

   # Linux
   curl -L https://fly.io/install.sh | sh
   ```

2. Sign up and login:
   ```bash
   fly auth signup
   ```

3. Deploy:
   ```bash
   cd backend
   fly launch --dockerfile Dockerfile

   # Answer prompts:
   # - App name: vimigo-backend
   # - Region: Singapore (sin)
   # - Database: No
   # - Deploy now: No
   ```

4. Set secrets:
   ```bash
   fly secrets set VIMIGO_EMAIL="your-email@example.com"
   fly secrets set VIMIGO_PASSWORD="your-password"
   fly secrets set FIXED_LATITUDE="3.1390"
   fly secrets set FIXED_LONGITUDE="101.6869"
   fly secrets set AUTOMATION_API_KEY="e0b6cce7f50eb2e267f588174d02b7a49435da96d50c79b2da6c2530081ba05a"
   ```

5. Deploy:
   ```bash
   fly deploy
   ```

6. Get URL:
   ```bash
   fly status
   # URL: https://vimigo-backend.fly.dev
   ```

---

## 🎨 Step 2: Deploy Frontend to Vercel

1. Go to [vercel.com](https://vercel.com) → Sign up with GitHub
2. Click "Add New..." → "Project"
3. Import your `vimigo-check-in` repository
4. Configure:
   ```
   Framework Preset: Next.js
   Root Directory: frontend
   Build Command: npm run build
   ```

5. Add environment variable:
   ```
   NEXT_PUBLIC_API_URL = https://vimigo-backend.onrender.com
   ```
   (Replace with your actual backend URL from Step 1)

6. Click "Deploy"
7. Wait 1-2 minutes
8. **Copy your Vercel URL**: `https://your-app.vercel.app`

---

## 🔄 Step 3: Connect Them

### If using Render:
1. Go to Render dashboard → Your backend service
2. Click "Environment" tab
3. Add variable:
   ```
   ALLOWED_ORIGINS = https://your-app.vercel.app
   ```
4. Click "Save Changes" (auto-redeploys)

### If using Fly.io:
```bash
fly secrets set ALLOWED_ORIGINS="https://your-app.vercel.app"
```

---

## ✅ Step 4: Test It!

1. Visit your Vercel URL: `https://your-app.vercel.app`
2. Wait 30 seconds if using Render (wake up time)
3. Enter your Vimigo credentials
4. Click "Login"
5. Test check-in!

---

## 🎉 You're Done!

Your app is now deployed and running 100% FREE!

**What you have:**
- ✅ Frontend: Your Vercel URL
- ✅ Backend: Your Render/Fly.io URL
- ✅ API Docs: `your-backend-url/docs`
- ✅ Quick check-in API for automation

---

## 🐛 Common Issues

**Frontend can't connect?**
- Check `NEXT_PUBLIC_API_URL` in Vercel settings
- Verify `ALLOWED_ORIGINS` in backend
- Wait 30 seconds (Render wake-up)

**Backend build fails?**
- Make sure Root Directory = `backend`
- Make sure Runtime = Docker
- Check all env variables are set

**CORS errors?**
- Update `ALLOWED_ORIGINS` with your Vercel URL
- Include `https://` in the URL
- Wait for auto-redeploy

---

## 📱 Bonus: Automated Check-in

Test the API directly:
```bash
curl -X POST https://your-backend-url/api/quick-checkin \
  -H "x-api-key: e0b6cce7f50eb2e267f588174d02b7a49435da96d50c79b2da6c2530081ba05a"
```

Set up iOS Shortcuts or Android Tasker to run this daily at 9 AM!

---

**Need detailed instructions?** See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

**Total Time**: 15-20 minutes
**Total Cost**: $0/month
**Credit Card**: Not required!
