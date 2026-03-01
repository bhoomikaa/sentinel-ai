# Push Sentinel AI to Your GitHub — Single Contributor (bhoomikaa)

**Why 2 contributors?** GitHub adds one if you create the repo with "Add a README" — that initial commit is a 2nd contributor. Fix: delete repo, create completely empty, then push.

## Step 1: Delete the repo

1. Go to https://github.com/bhoomikaa/sentinel-ai
2. **Settings** → scroll to bottom → **Delete this repository**
3. Type the repo name to confirm → Delete

## Step 2: Create empty repo (critical)

1. Go to https://github.com/new
2. Repository name: `sentinel-ai`
3. **Public** or **Private** — your choice
4. **Leave ALL checkboxes UNCHECKED** — no README, no .gitignore, no license
5. **Create repository**

## Step 3: Git config (already set)

Author is already **bhoomikaa** / **bhoomikaa@users.noreply.github.com** — your GitHub profile.

## Step 4: Push (first time — no remote yet)

```bash
cd /Users/spartan/Desktop/sentinel-ai

# Remove old remote if you had one
git remote remove origin 2>/dev/null

# Add fresh remote
git remote add origin https://github.com/bhoomikaa/sentinel-ai.git

# Push (use --force if you had pushed before)
git branch -M main
git push -u origin main
```

## Step 5: Link commits to your profile (if needed)

GitHub ties contributors to **verified emails**. Add this to your account:
1. GitHub → **Settings** → **Emails** → **Add email address**
2. Add: `bhoomikaa@users.noreply.github.com` (or use **Keep my email addresses private** — it may already be set)

## Step 6: Verify

- Open https://github.com/bhoomikaa/sentinel-ai
- **Contributors** should show **1** — bhoomikaa only

---

**Note:** If you use SSH instead of HTTPS:

```bash
git remote add origin git@github.com:bhoomikaa/sentinel-ai.git
git push -u origin main
```
