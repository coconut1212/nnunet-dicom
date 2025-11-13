# Setup Guide for Windows

This guide will walk you through setting up the DICOM Viewer with nnU-Net Segmentation on Windows.

## Prerequisites

### 1. Install Python

Download and install Python 3.8 or higher from [python.org](https://www.python.org/downloads/)

**Important:** During installation, check the box that says "Add Python to PATH"

Verify installation:
```cmd
python --version
```

### 2. Install Node.js

Download and install Node.js 16 or higher from [nodejs.org](https://nodejs.org/)

Verify installation:
```cmd
node --version
npm --version
```

### 3. Install Git (Optional but Recommended)

Download from [git-scm.com](https://git-scm.com/download/win)

## Step-by-Step Installation

### Step 1: Download or Clone the Project

If using Git:
```cmd
git clone <repository-url>
cd nnunet-dicom
```

Or download the ZIP file and extract it to a folder.

### Step 2: Set Up Backend

#### 2.1 Open Command Prompt

Navigate to the project directory:
```cmd
cd C:\path\to\nnunet-dicom\backend
```

#### 2.2 Create Virtual Environment

```cmd
python -m venv venv
```

#### 2.3 Activate Virtual Environment

```cmd
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your command prompt.

#### 2.4 Install Python Dependencies

```cmd
pip install --upgrade pip
pip install -r requirements.txt
```

#### 2.5 Install nnU-Net

```cmd
pip install nnunetv2
```

Or follow the official installation instructions from [nnU-Net GitHub](https://github.com/MIC-DKFZ/nnUNet)

**Note:** nnU-Net may require additional dependencies like PyTorch. Install PyTorch based on your system (CPU or GPU):

For CPU:
```cmd
pip install torch torchvision torchaudio
```

For GPU (CUDA 11.8):
```cmd
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

#### 2.6 Configure nnU-Net Path

Open `backend\config.py` in a text editor (Notepad++, VS Code, etc.)

Update the path to your nnU-Net results folder:
```python
NNUNET_RESULTS_FOLDER = Path(r'D:\nnUNet_data\nnUNet_results')
```

**Important:** Use `r'...'` (raw string) or forward slashes to avoid path issues:
```python
# Option 1: Raw string (recommended)
NNUNET_RESULTS_FOLDER = Path(r'D:\nnUNet_data\nnUNet_results')

# Option 2: Forward slashes
NNUNET_RESULTS_FOLDER = Path('D:/nnUNet_data/nnUNet_results')
```

### Step 3: Set Up Frontend

#### 3.1 Open a New Command Prompt

Navigate to the frontend directory:
```cmd
cd C:\path\to\nnunet-dicom\frontend
```

#### 3.2 Install Node Dependencies

```cmd
npm install
```

This may take a few minutes.

### Step 4: Verify nnU-Net Models

Ensure your nnU-Net models are properly organized:

```
D:\nnUNet_data\nnUNet_results\
├── Dataset001_BrainTumor\
│   └── nnUNetTrainer__nnUNetPlans__3d_fullres\
│       └── fold_0\
│           ├── checkpoint_final.pth
│           └── ...
├── Dataset002_Heart\
│   └── ...
└── ...
```

Each dataset should have:
- A trainer directory (e.g., `nnUNetTrainer__nnUNetPlans__3d_fullres`)
- A fold directory (e.g., `fold_0`)
- Checkpoint files (`checkpoint_final.pth` or `checkpoint_best.pth`)

## Running the Application

### Step 1: Start Backend Server

Open Command Prompt and navigate to backend:
```cmd
cd C:\path\to\nnunet-dicom\backend
venv\Scripts\activate
python app.py
```

You should see:
```
Starting DICOM Viewer and nnU-Net Segmentation API
nnU-Net results folder: D:\nnUNet_data\nnUNet_results
* Running on http://0.0.0.0:5000
```

**Keep this window open!**

### Step 2: Start Frontend Server

Open a NEW Command Prompt and navigate to frontend:
```cmd
cd C:\path\to\nnunet-dicom\frontend
npm run dev
```

You should see:
```
VITE v5.x.x ready in xxx ms

➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
```

**Keep this window open!**

### Step 3: Open Application

Open your web browser and go to:
```
http://localhost:5173
```

## Common Issues and Solutions

### Issue: "Python is not recognized"

**Solution:** Python was not added to PATH during installation.

1. Uninstall Python
2. Reinstall and check "Add Python to PATH"
3. Or manually add Python to PATH in System Environment Variables

### Issue: "npm is not recognized"

**Solution:** Node.js was not properly installed or PATH is not set.

1. Reinstall Node.js
2. Restart Command Prompt
3. Verify with `node --version`

### Issue: Backend says "No module named 'flask'"

**Solution:** Virtual environment not activated or dependencies not installed.

1. Make sure you activated the virtual environment: `venv\Scripts\activate`
2. Install dependencies: `pip install -r requirements.txt`

### Issue: "Cannot find nnU-Net models"

**Solution:** Path is incorrect or models are not properly structured.

1. Verify the path in `backend\config.py` is correct
2. Check that models exist in that directory
3. Ensure models have proper nnU-Net structure (see "Verify nnU-Net Models" above)

### Issue: Port 5000 or 5173 already in use

**Solution:** Another application is using that port.

For backend (port 5000), edit `backend\app.py`:
```python
app.run(host='0.0.0.0', port=5001, debug=True)  # Change to 5001
```

For frontend (port 5173), edit `frontend\vite.config.js`:
```javascript
server: {
  port: 5174,  // Change to 5174
  // ...
}
```

### Issue: Segmentation fails with error

**Solution:** nnU-Net or PyTorch not properly installed.

1. Verify nnU-Net installation: `pip show nnunetv2`
2. Verify PyTorch installation: `python -c "import torch; print(torch.__version__)"`
3. Check backend console for detailed error messages
4. Try running a simple nnU-Net inference from command line to test

### Issue: CORS errors in browser console

**Solution:** Backend and frontend are running on different ports.

1. Ensure backend is running on port 5000
2. Ensure frontend proxy is configured correctly in `vite.config.js`
3. Check `backend\config.py` CORS_ORIGINS includes your frontend URL

## Firewall Configuration

If you have trouble connecting frontend to backend:

1. Open Windows Firewall
2. Allow Python through the firewall
3. Allow Node.js through the firewall

## Using GPU for Segmentation (Optional)

For faster segmentation, you can use GPU acceleration:

1. Install CUDA Toolkit from [NVIDIA website](https://developer.nvidia.com/cuda-downloads)
2. Install GPU-enabled PyTorch:
   ```cmd
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```
3. Verify GPU is available:
   ```cmd
   python -c "import torch; print(torch.cuda.is_available())"
   ```

## Creating Desktop Shortcuts

### Backend Shortcut

Create a batch file `start_backend.bat`:
```batch
@echo off
cd C:\path\to\nnunet-dicom\backend
call venv\Scripts\activate
python app.py
pause
```

### Frontend Shortcut

Create a batch file `start_frontend.bat`:
```batch
@echo off
cd C:\path\to\nnunet-dicom\frontend
npm run dev
pause
```

Double-click these files to start the servers.

## Next Steps

Once everything is running:

1. Upload DICOM files by dragging and dropping
2. View images in three planes (Axial, Coronal, Sagittal)
3. Select a model category and specific model
4. Click "Run Segmentation"
5. View segmentation results with overlay

## Getting Help

If you encounter issues:

1. Check backend console for error messages
2. Check browser console (F12) for frontend errors
3. Review this guide and the main README.md
4. Open an issue on GitHub with:
   - Error messages
   - Steps to reproduce
   - Your system configuration

## Stopping the Application

To stop the servers:

1. Go to each Command Prompt window
2. Press `Ctrl+C`
3. Confirm with `Y` if prompted

To deactivate the virtual environment:
```cmd
deactivate
```
