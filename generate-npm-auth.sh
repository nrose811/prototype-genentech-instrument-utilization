#!/bin/bash
# Bash script to generate NPM authentication token for JFrog
# Usage: ./generate-npm-auth.sh

echo "=== JFrog NPM Authentication Token Generator ==="
echo ""

# Prompt for username
read -p "Enter your JFrog username (e.g., your.email@tetrascience.com): " username

# Prompt for token (hidden input)
read -s -p "Enter your JFrog token: " token
echo ""

# Create the auth string
auth_string="${username}:${token}"

# Convert to Base64
base64_auth=$(echo -n "$auth_string" | base64)

echo ""
echo "=== Generated NPM Authentication Token ==="
echo ""
echo "Add this to your .env file as TS_NPM_VIRTUAL_AUTH:"
echo ""
echo "$base64_auth"
echo ""
echo "Full .env entry:"
echo "TS_NPM_VIRTUAL_AUTH=$base64_auth"
echo ""

# Optionally copy to clipboard (if available)
if command -v pbcopy &> /dev/null; then
    echo "$base64_auth" | pbcopy
    echo "✓ Token copied to clipboard (macOS)!"
elif command -v xclip &> /dev/null; then
    echo "$base64_auth" | xclip -selection clipboard
    echo "✓ Token copied to clipboard (Linux)!"
elif command -v clip.exe &> /dev/null; then
    echo "$base64_auth" | clip.exe
    echo "✓ Token copied to clipboard (WSL)!"
else
    echo "Note: Could not copy to clipboard automatically"
fi

echo ""

