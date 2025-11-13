"""
Configuration file for DICOM Viewer and nnU-Net Segmentation Application
"""
import os
from pathlib import Path

class Config:
    """Application configuration"""

    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max file upload

    # File upload settings
    UPLOAD_FOLDER = Path('uploads')
    TEMP_FOLDER = Path('temp')
    ALLOWED_EXTENSIONS = {'.dcm', '.dicom', '.ima', '.nii', '.nii.gz'}

    # nnU-Net settings
    # For Windows: use raw string or forward slashes
    NNUNET_RESULTS_FOLDER = Path(r'D:\nnUNet_data\nnUNet_results')

    # Model categories by anatomical region
    MODEL_CATEGORIES = {
        'brain': ['brain', 'head', 'skull', 'cerebral'],
        'head_neck': ['hn', 'head_neck', 'neck', 'throat', 'larynx'],
        'breast': ['breast', 'mammary'],
        'thorax': ['lung', 'chest', 'thorax', 'mediastinum'],
        'liver': ['liver', 'hepatic'],
        'abdomen': ['abdomen', 'abdominal', 'kidney', 'spleen', 'pancreas'],
        'pelvis': ['pelvis', 'pelvic', 'prostate', 'bladder', 'uterus'],
        'other': []
    }

    # CORS settings
    CORS_ORIGINS = ['http://localhost:5173', 'http://localhost:3000', 'http://127.0.0.1:5173']

    @staticmethod
    def init_app():
        """Initialize application directories"""
        Config.UPLOAD_FOLDER.mkdir(exist_ok=True)
        Config.TEMP_FOLDER.mkdir(exist_ok=True)
