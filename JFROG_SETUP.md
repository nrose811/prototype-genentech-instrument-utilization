# JFrog Artifactory Setup Guide

This guide will help you set up JFrog Artifactory credentials for building and running this project.

## Prerequisites

- Access to TetraScience JFrog Artifactory instance
- JFrog account credentials

## Step 1: Get Your JFrog Credentials

### Option A: Using JFrog Platform UI

1. Log in to JFrog Platform at: https://tetrascience.jfrog.io/
2. Click on your profile icon (top right corner)
3. Select **"Edit Profile"** or **"Set Me Up"**
4. Generate an **Identity Token** or **API Key**:
   - Click **"Generate Identity Token"** or **"Generate API Key"**
   - Give it a description (e.g., "Local Development")
   - Set an expiration time (or leave it as default)
   - Copy the generated token - **you won't be able to see it again!**

### Option B: Using JFrog CLI

```bash
# Install JFrog CLI if not already installed
# See: https://jfrog.com/getcli/

# Configure JFrog CLI
jf config add

# Generate a token
jf access-token-create
```

## Step 2: Create Your .env File

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and fill in your credentials:

   ```bash
   # Your JFrog username (usually your email)
   TS_PYPI_VIRTUAL_USER=your.email@tetrascience.com

   # Your JFrog token from Step 1
   TS_PYPI_VIRTUAL_TOKEN=your-generated-token-here

   # NPM Registry (usually this default value)
   TS_NPM_VIRTUAL_REGISTRY=https://tetrascience.jfrog.io/artifactory/api/npm/ts-npm-virtual/

   # Base64 encoded auth (see Step 3)
   TS_NPM_VIRTUAL_AUTH=your-base64-encoded-auth
   ```

## Step 3: Generate NPM Authentication Token

The `TS_NPM_VIRTUAL_AUTH` needs to be a Base64-encoded string in the format `username:token`.

### On Linux/Mac:
```bash
echo -n "your.email@tetrascience.com:your-token" | base64
```

### On Windows PowerShell:
```powershell
[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("your.email@tetrascience.com:your-token"))
```

Copy the output and paste it as the value for `TS_NPM_VIRTUAL_AUTH` in your `.env` file.

## Step 4: Configure Poetry for JFrog (Optional for local development)

If you need to install packages locally (not just in Docker), configure Poetry:

```bash
poetry config http-basic.ts_pypi_virtual your.email@tetrascience.com your-token
```

This stores the credentials in Poetry's auth.toml file.

## Step 5: Verify Your Setup

### Test PyPI Access:
```bash
poetry install
```

### Test Docker Build:
```bash
poetry run poe docker-build
```

If both commands succeed, your JFrog credentials are configured correctly!

## Troubleshooting

### "401 Unauthorized" Error
- Double-check your username and token
- Ensure your token hasn't expired
- Verify you have access to the TetraScience Artifactory repositories

### "Cannot find package" Error
- Verify the repository URLs are correct
- Check that you have permissions to access the specific repository
- Contact your TetraScience admin for repository access

### NPM Authentication Issues
- Verify your Base64 encoding is correct (no extra spaces or newlines)
- Make sure you're using the correct registry URL
- Try regenerating your token

## Security Best Practices

1. **Never commit `.env` file** - It's already in `.gitignore`
2. **Rotate tokens regularly** - Set expiration dates on your tokens
3. **Use different tokens** for different environments (local, CI/CD, etc.)
4. **Keep tokens secure** - Don't share them in chat, email, or screenshots

## Additional Resources

- [JFrog Artifactory Documentation](https://jfrog.com/help/r/jfrog-artifactory-documentation)
- [Poetry Configuration](https://python-poetry.org/docs/configuration/)
- [TetraScience Internal Documentation](https://tetrascience.zendesk.com/)

