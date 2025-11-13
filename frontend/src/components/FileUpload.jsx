import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'

function FileUpload({ onFilesUploaded }) {
  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      onFilesUploaded(acceptedFiles)
    }
  }, [onFilesUploaded])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/dicom': ['.dcm', '.dicom'],
      'application/octet-stream': ['.dcm', '.dicom', '.ima']
    },
    multiple: true
  })

  return (
    <div>
      <h3>Upload DICOM Files</h3>
      <div
        {...getRootProps()}
        className={`dropzone ${isDragActive ? 'active' : ''}`}
      >
        <input {...getInputProps()} />
        {isDragActive ? (
          <p>Drop DICOM files here...</p>
        ) : (
          <div>
            <p>Drag & drop DICOM files here</p>
            <p style={{ fontSize: '0.9em', color: '#888', marginTop: '0.5rem' }}>
              or click to select files
            </p>
            <p style={{ fontSize: '0.8em', color: '#666', marginTop: '1rem' }}>
              Supports CT, MRI, and PET DICOM series
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

export default FileUpload
