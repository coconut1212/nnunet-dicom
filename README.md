# DICOM Viewer with nnU-Net Segmentation

A web-based application for viewing DICOM images (CT, MRI, PET) with multi-planar reconstruction and automated segmentation using nnU-Net models.

## Features

- **DICOM Image Upload**: Support for CT, MRI, and PET DICOM series
- **Multi-Planar Reconstruction (MPR)**: View images in three orthogonal planes:
  - Axial (Transverse)
  - Coronal
  - Sagittal
- **Interactive Viewer**: Slice navigation with real-time updates
- **nnU-Net Segmentation**: Automated medical image segmentation using pre-trained nnU-Net models
- **Model Organization**: Models categorized by anatomical region:
  - Brain
  - Head & Neck
  - Breast
  - Thorax/Lung
  - Liver
  - Abdomen
  - Pelvis
- **Segmentation Overlay**: Visualize segmentation results overlaid on original images

## Architecture

### Backend (Python/Flask)
- DICOM processing using SimpleITK and pydicom
- nnU-Net model discovery and inference
- RESTful API for image handling and segmentation
- Image data conversion and slice extraction

### Frontend (React)
- Modern React-based UI with Vite
- Canvas-based image rendering
- Interactive controls for slice navigation
- Model selection interface
- Real-time segmentation visualization

## Prerequisites

### System Requirements
- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn
- Windows/Linux/macOS

### Required Software
- nnU-Net (v2 recommended)
- Pre-trained nnU-Net models

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd nnunet-dicom
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install nnU-Net
pip install nnunetv2
```

### 3. Configure nnU-Net Path

Edit `backend/config.py` and update the path to your nnU-Net results folder:

```python
# For Windows
NNUNET_RESULTS_FOLDER = Path(r'D:\nnUNet_data\nnUNet_results')

# For Linux/Mac
NNUNET_RESULTS_FOLDER = Path('/path/to/nnUNet_data/nnUNet_results')
```

### 4. Frontend Setup

```bash
# Navigate to frontend directory
cd ../frontend

# Install dependencies
npm install
```

## Running the Application

### 1. Start Backend Server

```bash
cd backend
python app.py
```

The backend API will be available at `http://localhost:5000`

### 2. Start Frontend Development Server

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:5173`

### 3. Access the Application

Open your web browser and navigate to `http://localhost:5173`

## Usage

### 1. Upload DICOM Files

- Drag and drop DICOM files onto the upload area, or
- Click to select files from your computer
- Multiple files can be uploaded (entire DICOM series)

### 2. View Images

Once uploaded, images will be displayed in three orthogonal planes:
- Use the sliders at the bottom to navigate through slices
- Each plane can be controlled independently

### 3. Run Segmentation

1. Select an anatomical region category from the sidebar
2. Choose a specific nnU-Net model
3. Click "Run Segmentation"
4. Wait for processing to complete
5. Enable "Show Segmentation Overlay" to view results

### 4. Start New Session

Click "New Session" in the header to upload new DICOM files

## API Endpoints

### Health Check
```
GET /api/health
```

### Upload DICOM Files
```
POST /api/upload
Content-Type: multipart/form-data
Body: files[]
```

### Get Slice Image
```
GET /api/slice/<session_id>/<plane>/<slice_index>
Parameters: segmentation (optional, boolean)
```

### Get Available Models
```
GET /api/models
```

### Run Segmentation
```
POST /api/segment
Body: {
  sessionId: string,
  modelInfo: object,
  configuration: string,
  folds: string
}
```

### Get Session Info
```
GET /api/session/<session_id>
```

### Delete Session
```
DELETE /api/session/<session_id>
```

## Configuration

### Backend Configuration (`backend/config.py`)

- `NNUNET_RESULTS_FOLDER`: Path to nnU-Net results directory
- `UPLOAD_FOLDER`: Temporary storage for uploaded DICOM files
- `TEMP_FOLDER`: Temporary storage for processed data
- `MAX_CONTENT_LENGTH`: Maximum upload file size (default: 500MB)
- `MODEL_CATEGORIES`: Anatomical region keywords for model categorization

### Frontend Configuration (`frontend/vite.config.js`)

- Server port: Default 5173
- API proxy: Routes `/api/*` to backend at `localhost:5000`

## Troubleshooting

### Backend Issues

**Models not loading:**
- Verify the `NNUNET_RESULTS_FOLDER` path in `config.py`
- Ensure nnU-Net models are properly installed and structured
- Check backend console for error messages

**Segmentation fails:**
- Verify nnU-Net is properly installed: `pip show nnunetv2`
- Check that the model has checkpoint files (`checkpoint_final.pth` or `checkpoint_best.pth`)
- Review backend logs for detailed error messages

**DICOM upload fails:**
- Ensure files are valid DICOM format
- Check file size is within `MAX_CONTENT_LENGTH` limit
- Verify SimpleITK and pydicom are properly installed

### Frontend Issues

**Cannot connect to backend:**
- Ensure backend server is running on port 5000
- Check CORS settings in `backend/config.py`
- Verify proxy configuration in `frontend/vite.config.js`

**Images not displaying:**
- Check browser console for errors
- Verify DICOM series was successfully uploaded (check backend logs)
- Try refreshing the page

## Development

### Adding New Features

**Backend:**
- API endpoints: Edit `backend/app.py`
- DICOM processing: Edit `backend/dicom_handler.py`
- Model management: Edit `backend/models.py`
- Configuration: Edit `backend/config.py`

**Frontend:**
- UI components: Add to `frontend/src/components/`
- Main application: Edit `frontend/src/App.jsx`
- Styling: Edit `frontend/src/index.css`

### Building for Production

```bash
# Build frontend
cd frontend
npm run build

# Serve with a production server (e.g., nginx, Apache)
# Or use a Python server
cd dist
python -m http.server 8080
```

## License

[Specify your license here]

## Acknowledgments

- nnU-Net: https://github.com/MIC-DKFZ/nnUNet
- SimpleITK: https://simpleitk.org/
- pydicom: https://pydicom.github.io/

## Support

For issues and questions, please open an issue on the GitHub repository.
