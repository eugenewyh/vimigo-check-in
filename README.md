# Vimigo Check-in Automation

A web-based tool for automating Vimigo attendance check-ins with GPS location spoofing using **headless Chrome browser automation**. Built with Python (FastAPI) backend and TypeScript (Next.js) frontend.

## ✨ Features

- ✅ **Browser Automation** - Uses Playwright with headless Chrome (no API reverse engineering needed)
- ✅ **GPS Location Spoofing** - Browser reports fixed GPS coordinates
- ✅ **Web Interface** - Simple UI for managing check-ins
- ✅ **Quick Check-in API** - Single endpoint for automated check-ins
- ✅ **Free Deployment** - Deploy to Render + Vercel for free
- ✅ **Mobile Ready** - Works with iOS Shortcuts and Android Tasker

## ⚠️ Disclaimer

**This tool is for personal educational use only.** Using this tool to spoof your location may violate your employer's attendance policies and could result in disciplinary action. Use at your own risk and responsibility.

## 🚀 Quick Start

### Option 1: Deploy to Cloud (Recommended)

See **[DEPLOY_QUICKSTART.md](DEPLOY_QUICKSTART.md)** for a 15-minute deployment guide to Render + Vercel (100% free, no credit card required).

### Option 2: Run Locally

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd vimigo-check-in
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Start backend** (in one terminal)
   ```bash
   ./start-backend.sh
   ```

4. **Start frontend** (in another terminal)
   ```bash
   ./start-frontend.sh
   ```

5. **Open browser**
   ```
   http://localhost:3000
   ```

## 📋 Project Structure

```
vimigo-check-in/
├── backend/                    # Python FastAPI backend
│   ├── main.py                # REST API server
│   ├── browser_automation.py  # Playwright automation
│   ├── location_spoofer.py    # GPS spoofing
│   ├── config.py              # Configuration
│   ├── Dockerfile             # Docker image
│   └── requirements.txt       # Dependencies
├── frontend/                   # Next.js frontend
│   ├── src/pages/             # React pages
│   ├── src/services/          # API client
│   └── package.json           # Dependencies
├── .env.example               # Environment template
├── README.md                  # This file
├── DEPLOYMENT_GUIDE.md        # Full deployment guide
└── DEPLOY_QUICKSTART.md       # Quick deployment guide
```

## 🔧 Configuration

Edit `.env` file:

```env
# Vimigo Credentials (Required)
VIMIGO_EMAIL=your-email@example.com
VIMIGO_PASSWORD=your-password

# Fixed GPS Location (Required)
FIXED_LATITUDE=3.1390
FIXED_LONGITUDE=101.6869

# API Security (Required for automation)
AUTOMATION_API_KEY=your-secure-key-here

# Backend Config (Optional)
BACKEND_HOST=localhost
BACKEND_PORT=8000

# Frontend Config (Required for production)
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🎯 Usage

### Web Interface

1. Open `http://localhost:3000` (or your deployed URL)
2. Enter your Vimigo credentials
3. Click "Login"
4. Click "Check In" or "Check Out"

### API Endpoint

Quick check-in via curl:

```bash
curl -X POST https://your-backend-url/api/quick-checkin \
  -H "x-api-key: your-api-key" \
  -H "Content-Type: application/json"
```

### iOS Shortcuts

1. Open Shortcuts app
2. Create new shortcut
3. Add "Get Contents of URL" action
4. Set URL to `https://your-backend-url/api/quick-checkin`
5. Add header: `x-api-key: your-api-key`
6. Set method to POST
7. Schedule daily at 9 AM

## 📚 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API info |
| `/api/login` | POST | Login to Vimigo |
| `/api/checkin` | POST | Check in |
| `/api/checkout` | POST | Check out |
| `/api/status` | GET | Get status |
| `/api/location` | GET/PUT | Get/update location |
| `/api/quick-checkin` | POST | Quick check-in (requires API key) |
| `/docs` | GET | Interactive API docs |

## 🛠️ Development

### Prerequisites

- Python 3.8+
- Node.js 18+
- npm or yarn

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
python main.py
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

## 🐛 Troubleshooting

### Backend not starting
- Check if port 8000 is available
- Verify Python version (3.8+)
- Ensure Playwright is installed: `playwright install chromium`

### Frontend can't connect
- Verify `NEXT_PUBLIC_API_URL` in `.env`
- Check if backend is running on the correct port
- Check CORS settings in `backend/main.py`

### Login fails
- Verify Vimigo credentials in `.env`
- Check if Vimigo website is accessible
- Look at backend logs for error messages

### Deployment issues
See **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** for detailed troubleshooting.

## 🔐 Security

- ✅ Never commit `.env` file (already in `.gitignore`)
- ✅ Use strong API keys for automation endpoints
- ✅ Set `ALLOWED_ORIGINS` to your frontend URL in production
- ✅ Keep dependencies updated
- ✅ Use HTTPS for production deployments

## 📖 Documentation

- **[DEPLOY_QUICKSTART.md](DEPLOY_QUICKSTART.md)** - 15-minute deployment guide
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Full deployment documentation
- **`.env.example`** - Environment variables template

## 🎉 Deployment Options

| Service | Cost | Setup Time | Sleep Time |
|---------|------|------------|------------|
| **Render** | Free | 15 min | 15 min inactivity |
| **Fly.io** | Free | 20 min | Never |
| **Vercel** | Free | 5 min | Never |

See deployment guides for step-by-step instructions.

## 📱 Mobile Automation

Works with:
- iOS Shortcuts (schedule daily check-ins)
- Android Tasker
- IFTTT
- Any HTTP client

## 🤝 Contributing

This is a personal project. Feel free to fork and modify for your own use.

## 📄 License

This project is for educational purposes only. Use at your own risk.

## 🙏 Acknowledgments

- Built with FastAPI and Next.js
- Browser automation powered by Playwright
- Deployed on Render and Vercel
