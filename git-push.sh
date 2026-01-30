#!/bin/bash
# Git Push Helper Script

echo "🚀 Smoke Test Automation - Git Push Helper"
echo "=========================================="

# Check if git is initialized
if [ ! -d .git ]; then
    echo "📦 Initializing Git repository..."
    git init
    echo "✅ Git initialized"
fi

# Check if remote exists
if ! git remote | grep -q "origin"; then
    echo ""
    echo "🔗 Setting up remote repository..."
    read -p "Enter your GitHub repository URL: " repo_url
    git remote add origin "$repo_url"
    echo "✅ Remote 'origin' added"
else
    echo "✅ Remote 'origin' already exists"
fi

# Show current status
echo ""
echo "📋 Current Status:"
git status --short

# Add all files
echo ""
read -p "Add all files? (y/n): " add_all
if [ "$add_all" = "y" ]; then
    git add .
    echo "✅ All files staged"
fi

# Commit
echo ""
read -p "Enter commit message (or press Enter for default): " commit_msg
if [ -z "$commit_msg" ]; then
    commit_msg="Initial commit - Smoke Test Automation v1.0.0"
fi

git commit -m "$commit_msg"
echo "✅ Changes committed"

# Push
echo ""
read -p "Push to remote? (y/n): " do_push
if [ "$do_push" = "y" ]; then
    echo "🚀 Pushing to GitHub..."
    
    # Try to push to main, fallback to master
    if git push -u origin main 2>/dev/null; then
        echo "✅ Pushed to 'main' branch"
    else
        echo "Trying 'master' branch..."
        git branch -M main
        git push -u origin main
        echo "✅ Pushed to 'main' branch"
    fi
fi

echo ""
echo "🎉 Done! Your repository is ready."
echo ""
echo "Next steps:"
echo "1. Go to: https://github.com/bahadirgun87-dev/smokeapp"
echo "2. Verify files are uploaded"
echo "3. Follow DEPLOYMENT.md for production setup"
echo ""
