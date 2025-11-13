"""
DICOM file handling and processing utilities
"""
import numpy as np
import SimpleITK as sitk
import pydicom
from pathlib import Path
import json
from typing import List, Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class DICOMProcessor:
    """Process and convert DICOM files for viewing and segmentation"""

    def __init__(self, upload_dir: Path):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(exist_ok=True)

    def save_uploaded_files(self, files, session_id: str) -> Path:
        """
        Save uploaded DICOM files to session directory

        Args:
            files: List of uploaded files
            session_id: Unique session identifier

        Returns:
            Path to session directory
        """
        session_dir = self.upload_dir / session_id
        session_dir.mkdir(exist_ok=True)

        for file in files:
            file_path = session_dir / file.filename
            file.save(str(file_path))

        logger.info(f"Saved {len(files)} files to {session_dir}")
        return session_dir

    def read_dicom_series(self, directory: Path) -> Tuple[sitk.Image, Dict]:
        """
        Read DICOM series from directory using SimpleITK

        Args:
            directory: Path to directory containing DICOM files

        Returns:
            Tuple of (SimpleITK image, metadata dictionary)
        """
        reader = sitk.ImageSeriesReader()
        dicom_names = reader.GetGDCMSeriesFileNames(str(directory))

        if not dicom_names:
            raise ValueError("No DICOM series found in directory")

        reader.SetFileNames(dicom_names)
        image = reader.Execute()

        # Read metadata from first file
        metadata = self._extract_metadata(dicom_names[0])

        logger.info(f"Read DICOM series: {image.GetSize()}, spacing: {image.GetSpacing()}")
        return image, metadata

    def _extract_metadata(self, dicom_file: str) -> Dict:
        """Extract metadata from DICOM file"""
        try:
            ds = pydicom.dcmread(dicom_file)
            metadata = {
                'PatientName': str(getattr(ds, 'PatientName', 'Unknown')),
                'PatientID': str(getattr(ds, 'PatientID', 'Unknown')),
                'StudyDate': str(getattr(ds, 'StudyDate', 'Unknown')),
                'Modality': str(getattr(ds, 'Modality', 'Unknown')),
                'SeriesDescription': str(getattr(ds, 'SeriesDescription', 'Unknown')),
                'ImageType': str(getattr(ds, 'ImageType', 'Unknown')),
                'PixelSpacing': list(getattr(ds, 'PixelSpacing', [1.0, 1.0])),
                'SliceThickness': float(getattr(ds, 'SliceThickness', 1.0)),
            }
            return metadata
        except Exception as e:
            logger.error(f"Error extracting metadata: {e}")
            return {}

    def convert_to_nifti(self, image: sitk.Image, output_path: Path) -> Path:
        """
        Convert SimpleITK image to NIfTI format for nnU-Net

        Args:
            image: SimpleITK image
            output_path: Output NIfTI file path

        Returns:
            Path to saved NIfTI file
        """
        output_path.parent.mkdir(exist_ok=True, parents=True)
        sitk.WriteImage(image, str(output_path))
        logger.info(f"Saved NIfTI file to {output_path}")
        return output_path

    def prepare_for_viewer(self, image: sitk.Image, session_id: str, temp_dir: Path) -> Dict:
        """
        Prepare image data for web viewer

        Args:
            image: SimpleITK image
            session_id: Session identifier
            temp_dir: Temporary directory for viewer data

        Returns:
            Dictionary with viewer configuration
        """
        # Convert to numpy array
        array = sitk.GetArrayFromImage(image)  # Shape: (slices, height, width)

        # Get image properties
        spacing = image.GetSpacing()  # (x, y, z)
        origin = image.GetOrigin()
        direction = image.GetDirection()
        size = image.GetSize()

        # Normalize intensities for better visualization
        array_min = float(np.min(array))
        array_max = float(np.max(array))

        # Create viewer config
        viewer_data = {
            'sessionId': session_id,
            'dimensions': {
                'width': int(size[0]),
                'height': int(size[1]),
                'depth': int(size[2])
            },
            'spacing': {
                'x': float(spacing[0]),
                'y': float(spacing[1]),
                'z': float(spacing[2])
            },
            'origin': {
                'x': float(origin[0]),
                'y': float(origin[1]),
                'z': float(origin[2])
            },
            'intensity': {
                'min': array_min,
                'max': array_max,
                'windowCenter': float((array_max + array_min) / 2),
                'windowWidth': float(array_max - array_min)
            },
            'arrayShape': list(array.shape)
        }

        # Save array data as binary file for efficient transfer
        array_file = temp_dir / session_id / 'image_data.npy'
        array_file.parent.mkdir(exist_ok=True, parents=True)
        np.save(str(array_file), array)

        return viewer_data

    def get_slice_data(self, session_id: str, plane: str, slice_index: int, temp_dir: Path) -> np.ndarray:
        """
        Get 2D slice from 3D volume

        Args:
            session_id: Session identifier
            plane: Plane type ('axial', 'coronal', 'sagittal')
            slice_index: Slice index
            temp_dir: Temporary directory

        Returns:
            2D numpy array
        """
        array_file = temp_dir / session_id / 'image_data.npy'
        array = np.load(str(array_file))

        if plane == 'axial' or plane == 'transverse':
            slice_data = array[slice_index, :, :]
        elif plane == 'coronal':
            slice_data = array[:, slice_index, :]
        elif plane == 'sagittal':
            slice_data = array[:, :, slice_index]
        else:
            raise ValueError(f"Invalid plane: {plane}")

        return slice_data

    def overlay_segmentation(self, image_array: np.ndarray, seg_array: np.ndarray, alpha: float = 0.3) -> np.ndarray:
        """
        Overlay segmentation on image

        Args:
            image_array: Original image array
            seg_array: Segmentation mask array
            alpha: Overlay transparency

        Returns:
            Overlaid image array
        """
        # This is a simple implementation - can be enhanced
        # In practice, you'd want to send both arrays separately to frontend
        # and do the overlay in JavaScript for better control
        overlay = image_array.copy()
        mask = seg_array > 0
        overlay[mask] = (1 - alpha) * overlay[mask] + alpha * seg_array[mask]
        return overlay
