"""
nnU-Net model discovery and inference
"""
import os
from pathlib import Path
from typing import List, Dict, Optional
import logging
import json
import subprocess
import SimpleITK as sitk
import numpy as np

logger = logging.getLogger(__name__)


class NnUNetModelManager:
    """Manage nnU-Net models and perform inference"""

    def __init__(self, results_folder: Path, model_categories: Dict):
        self.results_folder = Path(results_folder)
        self.model_categories = model_categories
        self.available_models = self._discover_models()

    def _discover_models(self) -> Dict[str, List[Dict]]:
        """
        Discover available nnU-Net models in the results folder

        Returns:
            Dictionary mapping categories to list of model info
        """
        models_by_category = {cat: [] for cat in self.model_categories.keys()}

        if not self.results_folder.exists():
            logger.warning(f"nnU-Net results folder not found: {self.results_folder}")
            return models_by_category

        # Look for dataset folders (e.g., Dataset001_BrainTumor)
        for dataset_dir in self.results_folder.iterdir():
            if not dataset_dir.is_dir():
                continue

            # Extract dataset name and number
            dataset_name = dataset_dir.name

            # Look for trainer directories
            for trainer_dir in dataset_dir.iterdir():
                if not trainer_dir.is_dir():
                    continue

                # Look for plans directories
                for plans_dir in trainer_dir.iterdir():
                    if not plans_dir.is_dir():
                        continue

                    # Look for fold directories
                    for fold_dir in plans_dir.iterdir():
                        if not fold_dir.is_dir() or not fold_dir.name.startswith('fold_'):
                            continue

                        # Check if checkpoint exists
                        checkpoint_final = fold_dir / 'checkpoint_final.pth'
                        checkpoint_best = fold_dir / 'checkpoint_best.pth'

                        if checkpoint_final.exists() or checkpoint_best.exists():
                            model_info = {
                                'dataset': dataset_name,
                                'trainer': trainer_dir.name,
                                'plans': plans_dir.name,
                                'fold': fold_dir.name,
                                'path': str(fold_dir),
                                'display_name': f"{dataset_name} ({trainer_dir.name})"
                            }

                            # Categorize model
                            category = self._categorize_model(dataset_name)
                            models_by_category[category].append(model_info)

        logger.info(f"Discovered {sum(len(models) for models in models_by_category.values())} models")
        return models_by_category

    def _categorize_model(self, dataset_name: str) -> str:
        """Categorize model based on dataset name"""
        dataset_lower = dataset_name.lower()

        for category, keywords in self.model_categories.items():
            if category == 'other':
                continue
            for keyword in keywords:
                if keyword in dataset_lower:
                    return category

        return 'other'

    def get_models_by_category(self) -> Dict[str, List[Dict]]:
        """Get all models organized by category"""
        return self.available_models

    def run_inference(
        self,
        input_file: Path,
        output_file: Path,
        model_info: Dict,
        use_folds: Optional[List[int]] = None
    ) -> Path:
        """
        Run nnU-Net inference on input image

        Args:
            input_file: Path to input NIfTI file
            output_file: Path to output segmentation file
            model_info: Model information dictionary
            use_folds: List of folds to use (default: [0])

        Returns:
            Path to output segmentation file
        """
        if use_folds is None:
            use_folds = [0]

        try:
            # Prepare output directory
            output_file.parent.mkdir(exist_ok=True, parents=True)

            # For nnU-Net v2, use the predict command
            # This is a simplified version - you may need to adjust based on your nnU-Net version
            cmd = self._build_inference_command(input_file, output_file, model_info, use_folds)

            logger.info(f"Running inference: {' '.join(cmd)}")

            # Run inference
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            logger.info(f"Inference completed successfully")
            logger.debug(f"Output: {result.stdout}")

            return output_file

        except subprocess.CalledProcessError as e:
            logger.error(f"Inference failed: {e.stderr}")
            raise RuntimeError(f"nnU-Net inference failed: {e.stderr}")
        except Exception as e:
            logger.error(f"Error during inference: {e}")
            raise

    def _build_inference_command(
        self,
        input_file: Path,
        output_file: Path,
        model_info: Dict,
        use_folds: List[int]
    ) -> List[str]:
        """
        Build nnU-Net inference command

        Note: This assumes nnU-Net v2. Adjust for v1 if needed.
        """
        # For nnU-Net v2:
        # nnUNetv2_predict -i INPUT_FOLDER -o OUTPUT_FOLDER -d DATASET_ID -c CONFIGURATION -f FOLDS

        # Create temporary input/output directories
        input_dir = input_file.parent
        output_dir = output_file.parent

        # Extract dataset ID from dataset name (e.g., Dataset001_BrainTumor -> 1)
        dataset_id = self._extract_dataset_id(model_info['dataset'])

        # Configuration (2d, 3d_fullres, 3d_lowres, etc.)
        # This is typically part of the trainer name
        config = self._extract_config(model_info['trainer'])

        cmd = [
            'nnUNetv2_predict',
            '-i', str(input_dir),
            '-o', str(output_dir),
            '-d', str(dataset_id),
            '-c', config,
            '-f', *[str(f) for f in use_folds]
        ]

        return cmd

    def _extract_dataset_id(self, dataset_name: str) -> int:
        """Extract dataset ID from dataset name (e.g., Dataset001_BrainTumor -> 1)"""
        import re
        match = re.search(r'Dataset(\d+)', dataset_name)
        if match:
            return int(match.group(1))
        return 0

    def _extract_config(self, trainer_name: str) -> str:
        """Extract configuration from trainer name"""
        # Common configurations: 2d, 3d_fullres, 3d_lowres, 3d_cascade_fullres
        if '3d_fullres' in trainer_name.lower():
            return '3d_fullres'
        elif '3d_lowres' in trainer_name.lower():
            return '3d_lowres'
        elif '2d' in trainer_name.lower():
            return '2d'
        elif 'cascade' in trainer_name.lower():
            return '3d_cascade_fullres'
        else:
            return '3d_fullres'  # default

    def run_simple_inference(
        self,
        input_file: Path,
        output_file: Path,
        dataset_name: str,
        configuration: str = '3d_fullres',
        folds: str = '0'
    ) -> Path:
        """
        Simplified inference method with direct parameters

        Args:
            input_file: Path to input NIfTI file
            output_file: Path to output segmentation file
            dataset_name: Dataset name (e.g., 'Dataset001_BrainTumor')
            configuration: Configuration ('2d', '3d_fullres', etc.)
            folds: Folds to use (e.g., '0', 'all')

        Returns:
            Path to output segmentation file
        """
        try:
            output_file.parent.mkdir(exist_ok=True, parents=True)

            # Extract dataset ID
            dataset_id = self._extract_dataset_id(dataset_name)

            # Create input/output directories
            input_dir = input_file.parent
            output_dir = output_file.parent

            # Build command
            cmd = [
                'nnUNetv2_predict',
                '-i', str(input_dir),
                '-o', str(output_dir),
                '-d', str(dataset_id),
                '-c', configuration,
                '-f', folds
            ]

            logger.info(f"Running inference: {' '.join(cmd)}")

            # Run inference
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)

            logger.info("Inference completed successfully")
            return output_file

        except Exception as e:
            logger.error(f"Error during inference: {e}")
            raise

    def convert_segmentation_for_viewer(self, seg_file: Path, temp_dir: Path, session_id: str) -> Dict:
        """
        Convert segmentation to format suitable for web viewer

        Args:
            seg_file: Path to segmentation NIfTI file
            temp_dir: Temporary directory
            session_id: Session identifier

        Returns:
            Dictionary with segmentation info
        """
        # Read segmentation
        seg_image = sitk.ReadImage(str(seg_file))
        seg_array = sitk.GetArrayFromImage(seg_image)

        # Get unique labels
        unique_labels = np.unique(seg_array)
        unique_labels = unique_labels[unique_labels > 0]  # Exclude background

        # Save segmentation array
        seg_array_file = temp_dir / session_id / 'segmentation_data.npy'
        seg_array_file.parent.mkdir(exist_ok=True, parents=True)
        np.save(str(seg_array_file), seg_array)

        seg_info = {
            'sessionId': session_id,
            'labels': [int(label) for label in unique_labels],
            'shape': list(seg_array.shape)
        }

        return seg_info
