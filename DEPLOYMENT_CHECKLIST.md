# 🚀 Deployment Checklist for Render.com

## Pre-Deployment Checklist

### ✅ Code Preparation
- [x] Flask app created with all endpoints
- [x] Database models defined
- [x] HTML/CSS/JS UI implemented
- [x] LangChain agent integrated
- [x] Requirements.txt created
- [x] Procfile created
- [x] Runtime.txt specified
- [x] render.yaml configuration file created

### ✅ Environment Variables Setup
- [ ] Get Google API Key from [Google AI Studio](https://makersuite.google.com/app/apikey)
- [ ] Set up environment variables in Render dashboard

## Step-by-Step Deployment Guide

### 1. Prepare Your Repository
```bash
# Make sure all files are committed
git add .
git commit -m "Initial currency converter app"
git push origin main
```

### 2. Deploy on Render (Method 1: Blueprint - Recommended)

1. **Go to Render Dashboard**
   - Visit [dashboard.render.com](https://dashboard.render.com)
   - Sign up/Login with GitHub

2. **Create Blueprint**
   - Click "New +" → "Blueprint"
   - Connect your GitHub repository
   - Render will automatically detect `render.yaml`

3. **Configure Environment Variables**
   - In your service dashboard, go to "Environment" tab
   - Add the following variables:
     ```
     GOOGLE_API_KEY=your_actual_google_api_key_here
     ```

4. **Deploy**
   - Click "Apply" to deploy
   - Wait for build to complete (5-10 minutes)

### 3. Deploy on Render (Method 2: Manual)

1. **Create Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

2. **Configure Settings**
   - **Name**: `currency-converter` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`

3. **Add Environment Variables**
   - `GOOGLE_API_KEY`: Your Google API key
   - `FLASK_ENV`: `production`

4. **Create Database (Optional)**
   - Click "New +" → "PostgreSQL"
   - Choose "Free" plan
   - Connect to your web service

### 4. Post-Deployment Verification

1. **Test Health Endpoint**
   ```
   https://your-app-name.onrender.com/health
   ```

2. **Test Main Application**
   ```
   https://your-app-name.onrender.com
   ```

3. **Test Conversion API**
   ```bash
   curl -X POST https://your-app-name.onrender.com/convert \
     -H "Content-Type: application/json" \
     -d '{"from_currency":"INR","to_currency":"USD","amount":100}'
   ```

## Environment Variables Reference

| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `GOOGLE_API_KEY` | Google Generative AI API key | Yes | `AIzaSy...` |
| `DATABASE_URL` | Database connection string | Auto | `postgresql://...` |
| `FLASK_ENV` | Flask environment | No | `production` |

## Troubleshooting Common Issues

### Build Failures
- **Issue**: Package installation fails
- **Solution**: Check `requirements.txt` for correct package versions

### Runtime Errors
- **Issue**: App crashes on startup
- **Solution**: Check logs in Render dashboard, verify environment variables

### API Key Issues
- **Issue**: Google API errors
- **Solution**: Verify API key is correct and has Gemini AI access

### Database Issues
- **Issue**: Database connection fails
- **Solution**: Check `DATABASE_URL` is properly set by Render

## Monitoring and Maintenance

### Logs
- View logs in Render dashboard under "Logs" tab
- Monitor for errors and performance issues

### Database
- Free PostgreSQL has 1GB limit
- Monitor usage in Render dashboard
- Consider upgrading if needed

### Performance
- Free tier has cold starts (30s delay after inactivity)
- Consider upgrading to paid tier for production use

## Security Considerations

- ✅ API keys stored as environment variables
- ✅ No sensitive data in code
- ✅ HTTPS enabled by default on Render
- ✅ Database credentials managed by Render

## Cost Estimation

### Free Tier
- Web Service: Free (with limitations)
- PostgreSQL: Free (1GB limit)
- **Total**: $0/month

### Paid Tier (Recommended for Production)
- Web Service: $7/month
- PostgreSQL: $7/month
- **Total**: $14/month

## Support Resources

- [Render Documentation](https://render.com/docs)
- [Flask Deployment Guide](https://flask.palletsprojects.com/en/2.3.x/deploying/)
- [LangChain Documentation](https://python.langchain.com/docs/)

---

**🎉 Congratulations!** Your currency converter app should now be live on the internet!
