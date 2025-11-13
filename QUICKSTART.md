# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites
- Python 3.8+
- Node.js 16+
- nnU-Net installed with models

## Setup

### 1. Install Backend Dependencies
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
pip install nnunetv2
```

### 2. Configure Model Path

Edit `backend/config.py`:
```python
# Windows
NNUNET_RESULTS_FOLDER = Path(r'D:\nnUNet_data\nnUNet_results')

# Linux/Mac
NNUNET_RESULTS_FOLDER = Path('/path/to/nnUNet_results')
```

### 3. Install Frontend Dependencies
```bash
cd frontend
npm install
```

## Run

### Terminal 1: Start Backend
```bash
cd backend
python app.py
```

### Terminal 2: Start Frontend
```bash
cd frontend
npm run dev
```

### Open Browser
Navigate to: `http://localhost:5173`

## Usage Flow

1. **Upload** - Drag & drop DICOM files
2. **View** - Use sliders to navigate slices in 3 planes
3. **Select Model** - Choose anatomical region and model
4. **Segment** - Click "Run Segmentation"
5. **Visualize** - Enable overlay to see results

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Backend won't start | Activate virtual environment |
| No models found | Check path in config.py |
| Upload fails | Ensure files are valid DICOM |
| Segmentation fails | Check nnU-Net installation |

## Need More Help?

- See `README.md` for full documentation
- See `SETUP_WINDOWS.md` for detailed Windows guide
- Check backend console for errors
- Check browser console (F12) for frontend errors

## Tips

- Upload entire DICOM series (all slices) for best results
- Models are auto-categorized by anatomical region
- Segmentation may take several minutes depending on:
  - Image size
  - Model complexity
  - CPU vs GPU
- Use GPU for faster inference (requires CUDA setup)

## Project Structure

```
nnunet-dicom/
├── backend/          # Flask API server
│   ├── app.py       # Main application
│   ├── config.py    # Configuration
│   ├── dicom_handler.py
│   └── models.py
├── frontend/         # React UI
│   ├── src/
│   │   ├── App.jsx
│   │   └── components/
│   └── package.json
└── README.md
```

## Common Commands

```bash
# Backend
cd backend
python app.py                    # Start server
pip install -r requirements.txt  # Install deps

# Frontend
cd frontend
npm run dev      # Development server
npm run build    # Production build
npm run preview  # Preview build

# Both
deactivate       # Exit Python venv (backend)
Ctrl+C          # Stop server
```

Enjoy using the DICOM Viewer with nnU-Net Segmentation!
