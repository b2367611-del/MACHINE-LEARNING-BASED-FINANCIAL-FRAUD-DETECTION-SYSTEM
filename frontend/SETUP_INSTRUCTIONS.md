# Frontend Setup Instructions

## Option 1: Install Node.js and Run React App (Recommended)

### Step 1: Install Node.js
1. Go to https://nodejs.org/
2. Download the LTS version (recommended for most users)
3. Run the installer and follow the setup wizard
4. Restart your PowerShell/Command Prompt

### Step 2: Install Dependencies and Run
```powershell
cd C:\Projects\Banking\frontend
npm install
npm start
```

The application will open at http://localhost:3000

## Option 2: Simple HTML Version (Immediate Use)

If you want to test the system immediately without installing Node.js, I can create a simple HTML version that connects directly to your backend API.

### Benefits of Each Option:

**React App (Option 1):**
- ✅ Full featured modern interface
- ✅ Component-based architecture  
- ✅ TypeScript support
- ✅ Hot reload during development
- ✅ Optimized production builds
- ✅ Better maintainability

**Simple HTML (Option 2):**
- ✅ No installation required
- ✅ Works immediately
- ✅ Direct browser access
- ❌ Less sophisticated UI
- ❌ No modern React features
- ❌ Limited functionality

## Verification

After installing Node.js, you can verify the installation:
```powershell
node --version
npm --version
```

Both commands should return version numbers if properly installed.

## Troubleshooting

**If npm install fails:**
- Make sure you're in the frontend directory
- Try: `npm install --legacy-peer-deps`
- Clear npm cache: `npm cache clean --force`

**If the app doesn't start:**
- Check that the backend is running on port 8000
- Verify no other app is using port 3000
- Check firewall settings