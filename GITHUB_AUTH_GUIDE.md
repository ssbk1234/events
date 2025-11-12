# GitHub Authentication Guide

## Option 1: Personal Access Token (Recommended)

### Step 1: Create a Personal Access Token

1. Go to GitHub.com and sign in
2. Click your profile picture (top right) → **Settings**
3. Scroll down to **Developer settings** (left sidebar)
4. Click **Personal access tokens** → **Tokens (classic)**
5. Click **Generate new token** → **Generate new token (classic)**
6. Give it a name (e.g., "Event Tester Repo")
7. Select expiration (recommend 90 days or custom)
8. Check the **repo** scope (this gives full access to repositories)
9. Click **Generate token** at the bottom
10. **IMPORTANT**: Copy the token immediately (you won't see it again!)

### Step 2: Push Using the Token

Run this command in your terminal:

```bash
cd "/Users/stevekim/Library/Mobile Documents/com~apple~CloudDocs/cursorai/Event Tester"
git push -u origin main
```

When prompted:
- **Username**: `ssbk1234`
- **Password**: Paste your Personal Access Token (not your GitHub password!)

---

## Option 2: GitHub CLI (Easier, if installed)

### Check if GitHub CLI is installed:

```bash
which gh
```

If it's installed, authenticate:

```bash
gh auth login
```

Follow the prompts:
1. Choose **GitHub.com**
2. Choose **HTTPS**
3. Authenticate via web browser (recommended) or token
4. Follow the browser instructions

Then push:

```bash
git push -u origin main
```

### Install GitHub CLI (if not installed):

**macOS:**
```bash
brew install gh
```

**Other platforms:** See https://cli.github.com/

---

## Option 3: SSH Keys (For frequent use)

### Step 1: Check if you have SSH keys

```bash
ls -al ~/.ssh
```

Look for `id_rsa.pub` or `id_ed25519.pub`

### Step 2: Generate SSH key (if needed)

```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
```

Press Enter to accept default location, then set a passphrase (optional but recommended)

### Step 3: Add SSH key to GitHub

```bash
cat ~/.ssh/id_ed25519.pub
```

Copy the output, then:
1. Go to GitHub → Settings → SSH and GPG keys
2. Click **New SSH key**
3. Paste your public key
4. Click **Add SSH key**

### Step 4: Update remote URL and push

```bash
cd "/Users/stevekim/Library/Mobile Documents/com~apple~CloudDocs/cursorai/Event Tester"
git remote set-url origin git@github.com:ssbk1234/events.git
git push -u origin main
```

---

## Troubleshooting

### If you get "remote: Support for password authentication was removed"

GitHub no longer accepts passwords. You **must** use a Personal Access Token.

### If you get "Permission denied"

- Make sure you have write access to the `ssbk1234/events` repository
- Verify the repository exists at https://github.com/ssbk1234/events
- Check that your token has `repo` scope

### Store credentials (avoid entering token each time)

**macOS Keychain:**
```bash
git config --global credential.helper osxkeychain
```

**Linux:**
```bash
git config --global credential.helper store
```

After first successful push, credentials will be saved.

---

## Quick Start (Fastest Method)

1. Create Personal Access Token: https://github.com/settings/tokens/new
2. Copy the token
3. Run:
   ```bash
   cd "/Users/stevekim/Library/Mobile Documents/com~apple~CloudDocs/cursorai/Event Tester"
   git push -u origin main
   ```
4. Enter username: `ssbk1234`
5. Enter password: Paste your token

Done! 🎉

