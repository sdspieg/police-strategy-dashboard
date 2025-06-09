#!/bin/bash

echo "🚀 Police Strategy Dashboard Deployment Script"
echo "============================================"

# Create deployment directory in home folder
DEPLOY_DIR="$HOME/projects/police-dashboard"
echo "📁 Creating deployment directory: $DEPLOY_DIR"
mkdir -p "$DEPLOY_DIR"

# Copy all files
echo "📋 Copying files..."
cp -r ./* "$DEPLOY_DIR/"
cp .gitignore "$DEPLOY_DIR/" 2>/dev/null || true

# Update data path in prepare script
echo "🔧 Updating data paths..."
cd "$DEPLOY_DIR"
sed -i "s|os.path.join(base_dir, '..', '..', 'scraped_Google Search_metadata')|'/mnt/g/My Drive/HCSS Projects - trash/HCSS Projects/TNO/Police/Benchmark/scraped_Google Search_metadata'|g" prepare_deployment_data.py

# Run data preparation
echo "📊 Preparing deployment data..."
python3 prepare_deployment_data.py

# Initialize git
echo "🌿 Initializing Git repository..."
git init
git branch -m main
git add .
git commit -m "Initial commit: Police Strategy Dashboard"

echo ""
echo "✅ Deployment preparation complete!"
echo ""
echo "📍 Your deployment-ready project is at: $DEPLOY_DIR"
echo ""
echo "Next steps:"
echo "1. cd $DEPLOY_DIR"
echo "2. Create a GitHub repository at https://github.com/new"
echo "3. Run: git remote add origin https://github.com/YOUR_USERNAME/police-strategy-dashboard.git"
echo "4. Run: git push -u origin main"
echo ""
echo "For Heroku deployment:"
echo "1. heroku create police-strategy-dashboard"
echo "2. git push heroku main"
echo "3. heroku open"