# Deployment Guide for Police Strategy Dashboard

## Prerequisites
- Git installed locally
- GitHub account
- Heroku account (free tier works)
- Heroku CLI installed

## Step 1: Push to GitHub

1. **Initialize git repository** (if not already done):
```bash
cd "/mnt/g/My Drive/HCSS Projects - trash/HCSS Projects/TNO/Police/Benchmark/Police websites/police_dashboard"
git init
```

2. **Add all files**:
```bash
git add .
git commit -m "Initial commit: Police Strategy Dashboard"
```

3. **Create repository on GitHub**:
- Go to https://github.com/new
- Name it something like `police-strategy-dashboard`
- Don't initialize with README (we already have one)
- Create repository

4. **Push to GitHub**:
```bash
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/police-strategy-dashboard.git
git branch -M main
git push -u origin main
```

## Step 2: Deploy to Heroku

1. **Login to Heroku**:
```bash
heroku login
```

2. **Create Heroku app**:
```bash
heroku create police-strategy-dashboard
# Note: If name is taken, Heroku will suggest an alternative
```

3. **Deploy to Heroku**:
```bash
git push heroku main
```

4. **Open your app**:
```bash
heroku open
```

## Important Notes for Data Handling

Since your JSONL data files are large, you have several options:

### Option 1: Include Data Files (if < 500MB total)
- Simply commit the data files with your code
- Heroku's slug size limit is 500MB

### Option 2: Use GitHub LFS (Large File Storage)
```bash
git lfs track "*.jsonl"
git add .gitattributes
git add scraped_Google\ Search_metadata/*.jsonl
git commit -m "Add data files with LFS"
```

### Option 3: Use External Storage (Recommended for large datasets)
- Store data in AWS S3, Google Cloud Storage, or Dropbox
- Modify app.py to download data on startup
- Set storage credentials as Heroku environment variables

### Option 4: Pre-process Data
- Create a summary file with aggregated data
- Only deploy the summary instead of raw JSONL files

## Environment Variables (if needed)

Set environment variables on Heroku:
```bash
heroku config:set VARIABLE_NAME=value
```

## Monitoring

View logs:
```bash
heroku logs --tail
```

Check app status:
```bash
heroku ps
```

## Updating the App

After making changes:
```bash
git add .
git commit -m "Description of changes"
git push origin main  # Push to GitHub
git push heroku main  # Push to Heroku
```

## Custom Domain (Optional)

Add a custom domain:
```bash
heroku domains:add www.yourdomain.com
```

## Troubleshooting

1. **If deployment fails**, check logs:
```bash
heroku logs --tail
```

2. **If app crashes**, check dyno status:
```bash
heroku ps
```

3. **For memory issues**, consider upgrading dyno:
```bash
heroku ps:resize web=standard-1x
```

## Free Tier Limitations
- App sleeps after 30 mins of inactivity
- Limited to 550-1000 dyno hours per month
- Max slug size: 500MB

For production use, consider upgrading to Hobby ($7/month) or Professional dynos.