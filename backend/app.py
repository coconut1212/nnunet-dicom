"""
Flask API for DICOM Viewer and nnU-Net Segmentation
"""
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import uuid
import logging
from pathlib import Path
import numpy as np
from io import BytesIO
import base64
from PIL import Image

from config import Config
from dicom_handler import DICOMProcessor
from models import NnUNetModelManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app, resources={r"/api/*": {"origins": Config.CORS_ORIGINS}})

# Initialize application directories
Config.init_app()

# Initialize components
dicom_processor = DICOMProcessor(Config.UPLOAD_FOLDER)
model_manager = NnUNetModelManager(Config.NNUNET_RESULTS_FOLDER, Config.MODEL_CATEGORIES)

# Store active sessions
active_sessions = {}


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'DICOM Viewer and nnU-Net Segmentation API is running'
    })


@app.route('/api/upload', methods=['POST'])
def upload_dicom():
    """
    Upload DICOM files

    Expected: multipart/form-data with DICOM files
    Returns: Session ID and image metadata
    """
    try:
        if 'files[]' not in request.files:
            return jsonify({'error': 'No files provided'}), 400

        files = request.files.getlist('files[]')
        if not files:
            return jsonify({'error': 'No files provided'}), 400

        # Generate session ID
        session_id = str(uuid.uuid4())

        # Save uploaded files
        session_dir = dicom_processor.save_uploaded_files(files, session_id)

        # Read DICOM series
        image, metadata = dicom_processor.read_dicom_series(session_dir)

        # Prepare for viewer
        viewer_data = dicom_processor.prepare_for_viewer(
            image, session_id, Config.TEMP_FOLDER
        )

        # Convert to NIfTI for potential segmentation
        nifti_path = Config.TEMP_FOLDER / session_id / 'input.nii.gz'
        dicom_processor.convert_to_nifti(image, nifti_path)

        # Store session info
        active_sessions[session_id] = {
            'session_dir': str(session_dir),
            'nifti_path': str(nifti_path),
            'metadata': metadata,
            'viewer_data': viewer_data,
            'segmentation': None
        }

        logger.info(f"Created session {session_id} with {len(files)} files")

        return jsonify({
            'sessionId': session_id,
            'metadata': metadata,
            'viewerData': viewer_data
        })

    except Exception as e:
        logger.error(f"Error uploading DICOM: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/slice/<session_id>/<plane>/<int:slice_index>', methods=['GET'])
def get_slice(session_id, plane, slice_index):
    """
    Get a 2D slice from the 3D volume

    Args:
        session_id: Session identifier
        plane: Plane type ('axial', 'coronal', 'sagittal')
        slice_index: Slice index

    Returns:
        PNG image of the slice
    """
    try:
        if session_id not in active_sessions:
            return jsonify({'error': 'Session not found'}), 404

        # Get slice data
        slice_data = dicom_processor.get_slice_data(
            session_id, plane, slice_index, Config.TEMP_FOLDER
        )

        # Check if segmentation overlay is requested
        show_segmentation = request.args.get('segmentation', 'false').lower() == 'true'

        if show_segmentation and active_sessions[session_id].get('segmentation'):
            # Load segmentation data
            seg_file = Config.TEMP_FOLDER / session_id / 'segmentation_data.npy'
            if seg_file.exists():
                seg_array = np.load(str(seg_file))

                # Get corresponding segmentation slice
                if plane == 'axial' or plane == 'transverse':
                    seg_slice = seg_array[slice_index, :, :]
                elif plane == 'coronal':
                    seg_slice = seg_array[:, slice_index, :]
                elif plane == 'sagittal':
                    seg_slice = seg_array[:, :, slice_index]

                # Return both image and segmentation
                return jsonify({
                    'image': _array_to_base64(slice_data),
                    'segmentation': _array_to_base64(seg_slice)
                })

        # Normalize and convert to image
        slice_normalized = _normalize_array(slice_data)

        # Convert to PNG
        img = Image.fromarray(slice_normalized)
        img_io = BytesIO()
        img.save(img_io, 'PNG')
        img_io.seek(0)

        return send_file(img_io, mimetype='image/png')

    except Exception as e:
        logger.error(f"Error getting slice: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/slice-data/<session_id>/<plane>/<int:slice_index>', methods=['GET'])
def get_slice_data(session_id, plane, slice_index):
    """
    Get slice data as JSON (for more control in frontend)

    Returns raw array data and segmentation if available
    """
    try:
        if session_id not in active_sessions:
            return jsonify({'error': 'Session not found'}), 404

        # Get slice data
        slice_data = dicom_processor.get_slice_data(
            session_id, plane, slice_index, Config.TEMP_FOLDER
        )

        response = {
            'image': slice_data.tolist(),
            'shape': slice_data.shape
        }

        # Add segmentation if available
        if active_sessions[session_id].get('segmentation'):
            seg_file = Config.TEMP_FOLDER / session_id / 'segmentation_data.npy'
            if seg_file.exists():
                seg_array = np.load(str(seg_file))

                if plane == 'axial' or plane == 'transverse':
                    seg_slice = seg_array[slice_index, :, :]
                elif plane == 'coronal':
                    seg_slice = seg_array[:, slice_index, :]
                elif plane == 'sagittal':
                    seg_slice = seg_array[:, :, slice_index]

                response['segmentation'] = seg_slice.tolist()

        return jsonify(response)

    except Exception as e:
        logger.error(f"Error getting slice data: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/models', methods=['GET'])
def get_models():
    """
    Get available nnU-Net models organized by category

    Returns:
        Dictionary of models by anatomical region
    """
    try:
        models = model_manager.get_models_by_category()
        return jsonify(models)

    except Exception as e:
        logger.error(f"Error getting models: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/segment', methods=['POST'])
def run_segmentation():
    """
    Run nnU-Net segmentation on uploaded DICOM

    Expected JSON:
        {
            "sessionId": "session-uuid",
            "modelInfo": {model information dict},
            "configuration": "3d_fullres",
            "folds": "0"
        }

    Returns:
        Segmentation metadata
    """
    try:
        data = request.json

        if not data or 'sessionId' not in data:
            return jsonify({'error': 'Session ID required'}), 400

        session_id = data['sessionId']

        if session_id not in active_sessions:
            return jsonify({'error': 'Session not found'}), 404

        if 'modelInfo' not in data:
            return jsonify({'error': 'Model information required'}), 400

        # Get session info
        session = active_sessions[session_id]
        input_file = Path(session['nifti_path'])

        # Prepare output file
        output_file = Config.TEMP_FOLDER / session_id / 'segmentation.nii.gz'

        # Run inference
        model_info = data['modelInfo']
        configuration = data.get('configuration', '3d_fullres')
        folds = data.get('folds', '0')

        logger.info(f"Running segmentation for session {session_id}")

        # Use simplified inference method
        model_manager.run_simple_inference(
            input_file=input_file,
            output_file=output_file,
            dataset_name=model_info['dataset'],
            configuration=configuration,
            folds=folds
        )

        # Convert segmentation for viewer
        seg_info = model_manager.convert_segmentation_for_viewer(
            output_file, Config.TEMP_FOLDER, session_id
        )

        # Update session
        active_sessions[session_id]['segmentation'] = seg_info

        logger.info(f"Segmentation completed for session {session_id}")

        return jsonify({
            'success': True,
            'segmentation': seg_info
        })

    except Exception as e:
        logger.error(f"Error running segmentation: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/session/<session_id>', methods=['GET'])
def get_session_info(session_id):
    """Get session information"""
    try:
        if session_id not in active_sessions:
            return jsonify({'error': 'Session not found'}), 404

        session = active_sessions[session_id]

        return jsonify({
            'sessionId': session_id,
            'metadata': session['metadata'],
            'viewerData': session['viewer_data'],
            'hasSegmentation': session['segmentation'] is not None,
            'segmentation': session.get('segmentation')
        })

    except Exception as e:
        logger.error(f"Error getting session info: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/session/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    """Delete session and clean up files"""
    try:
        if session_id not in active_sessions:
            return jsonify({'error': 'Session not found'}), 404

        # Clean up files
        import shutil
        session_upload_dir = Path(active_sessions[session_id]['session_dir'])
        session_temp_dir = Config.TEMP_FOLDER / session_id

        if session_upload_dir.exists():
            shutil.rmtree(session_upload_dir)

        if session_temp_dir.exists():
            shutil.rmtree(session_temp_dir)

        # Remove from active sessions
        del active_sessions[session_id]

        logger.info(f"Deleted session {session_id}")

        return jsonify({'success': True})

    except Exception as e:
        logger.error(f"Error deleting session: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


def _normalize_array(array: np.ndarray) -> np.ndarray:
    """Normalize array to 0-255 uint8 range"""
    array_min = np.min(array)
    array_max = np.max(array)

    if array_max > array_min:
        normalized = ((array - array_min) / (array_max - array_min) * 255).astype(np.uint8)
    else:
        normalized = np.zeros_like(array, dtype=np.uint8)

    return normalized


def _array_to_base64(array: np.ndarray) -> str:
    """Convert numpy array to base64 encoded string"""
    normalized = _normalize_array(array)
    img = Image.fromarray(normalized)
    img_io = BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    return base64.b64encode(img_io.getvalue()).decode('utf-8')


if __name__ == '__main__':
    logger.info("Starting DICOM Viewer and nnU-Net Segmentation API")
    logger.info(f"nnU-Net results folder: {Config.NNUNET_RESULTS_FOLDER}")

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
