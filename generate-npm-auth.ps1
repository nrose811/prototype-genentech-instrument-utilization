# PowerShell script to generate NPM authentication token for JFrog
# Usage: .\generate-npm-auth.ps1

Write-Host "=== JFrog NPM Authentication Token Generator ===" -ForegroundColor Cyan
Write-Host ""

# Prompt for username
$username = Read-Host "Enter your JFrog username (e.g., your.email@tetrascience.com)"

# Prompt for token (masked input)
$tokenSecure = Read-Host "Enter your JFrog token" -AsSecureString
$token = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($tokenSecure)
)

# Create the auth string
$authString = "${username}:${token}"

# Convert to Base64
$bytes = [Text.Encoding]::UTF8.GetBytes($authString)
$base64 = [Convert]::ToBase64String($bytes)

Write-Host ""
Write-Host "=== Generated NPM Authentication Token ===" -ForegroundColor Green
Write-Host ""
Write-Host "Add this to your .env file as TS_NPM_VIRTUAL_AUTH:" -ForegroundColor Yellow
Write-Host ""
Write-Host $base64 -ForegroundColor White
Write-Host ""
Write-Host "Full .env entry:" -ForegroundColor Yellow
Write-Host "TS_NPM_VIRTUAL_AUTH=$base64" -ForegroundColor White
Write-Host ""

# Optionally copy to clipboard
try {
    Set-Clipboard -Value $base64
    Write-Host "✓ Token copied to clipboard!" -ForegroundColor Green
} catch {
    Write-Host "Note: Could not copy to clipboard automatically" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

