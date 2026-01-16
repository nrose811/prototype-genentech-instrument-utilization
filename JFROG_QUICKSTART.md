# JFrog Setup - Quick Start

## 🚀 Quick Setup (5 minutes)

### 1. Get Your JFrog Token
1. Go to https://tetrascience.jfrog.io/
2. Login with your credentials
3. Click your profile icon (top right) → **Edit Profile**
4. Click **Generate Identity Token**
5. Copy the token (you won't see it again!)

### 2. Create .env File
```bash
# Copy the example file
cp .env.example .env
```

### 3. Fill in Your Credentials

Edit `.env` and replace these values:

```bash
TS_PYPI_VIRTUAL_USER=your.email@tetrascience.com
TS_PYPI_VIRTUAL_TOKEN=<paste-your-token-here>
TS_NPM_VIRTUAL_AUTH=<see-step-4>
```

### 4. Generate NPM Auth Token

**Option A - Use the helper script (Windows):**
```powershell
.\generate-npm-auth.ps1
```

**Option B - Manual (PowerShell):**
```powershell
$auth = "your.email@tetrascience.com:your-token"
[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($auth))
```

Copy the output and paste it as `TS_NPM_VIRTUAL_AUTH` in your `.env` file.

### 5. Test It!
```bash
poetry install
```

## ✅ You're Done!

Now you can:
- Run the app: `poetry run poe start`
- Build Docker: `poetry run poe docker-build`
- Run tests: `poetry run poe test`

## 🆘 Need Help?

See [JFROG_SETUP.md](JFROG_SETUP.md) for detailed instructions and troubleshooting.

## 📋 Example .env File

```bash
DEVELOPMENT_MODE=true
TS_PYPI_VIRTUAL_USER=john.doe@tetrascience.com
TS_PYPI_VIRTUAL_TOKEN=eyJ2ZXIiOiIyIiwidHlwIjoiSldUIiwiYWxnIjoiUlMyNTYi...
TS_NPM_VIRTUAL_REGISTRY=https://tetrascience.jfrog.io/artifactory/api/npm/ts-npm-virtual/
TS_NPM_VIRTUAL_AUTH=am9obi5kb2VAdGV0cmFzY2llbmNlLmNvbTpleUoyWlhJaU9pSXlJaXdpZEhsd0lqb2lTbGRVSWl3aVlXeG5Jam9pVWxNeU5UWWk=
```

## 🔒 Security Reminder

- Never commit `.env` to git
- Don't share your token with anyone
- Rotate tokens regularly

