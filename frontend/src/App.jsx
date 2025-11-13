import { useState, useEffect } from 'react'
import FileUpload from './components/FileUpload'
import ModelSelector from './components/ModelSelector'
import MultiplanarViewer from './components/MultiplanarViewer'
import axios from 'axios'

const API_BASE_URL = '/api'

function App() {
  const [sessionId, setSessionId] = useState(null)
  const [viewerData, setViewerData] = useState(null)
  const [metadata, setMetadata] = useState(null)
  const [models, setModels] = useState({})
  const [selectedModel, setSelectedModel] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [segmentation, setSegmentation] = useState(null)

  // Load available models on mount
  useEffect(() => {
    loadModels()
  }, [])

  const loadModels = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/models`)
      setModels(response.data)
    } catch (err) {
      console.error('Error loading models:', err)
      setError('Failed to load nnU-Net models. Make sure the backend is running and models are available.')
    }
  }

  const handleFilesUploaded = async (files) => {
    setLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      files.forEach(file => {
        formData.append('files[]', file)
      })

      const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })

      setSessionId(response.data.sessionId)
      setViewerData(response.data.viewerData)
      setMetadata(response.data.metadata)
      setSegmentation(null)
    } catch (err) {
      console.error('Error uploading files:', err)
      setError(err.response?.data?.error || 'Failed to upload DICOM files')
    } finally {
      setLoading(false)
    }
  }

  const handleRunSegmentation = async () => {
    if (!sessionId || !selectedModel) {
      setError('Please select a model first')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/segment`, {
        sessionId: sessionId,
        modelInfo: selectedModel,
        configuration: '3d_fullres',
        folds: '0'
      })

      setSegmentation(response.data.segmentation)
    } catch (err) {
      console.error('Error running segmentation:', err)
      setError(err.response?.data?.error || 'Segmentation failed. Check backend logs for details.')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    if (sessionId) {
      axios.delete(`${API_BASE_URL}/session/${sessionId}`)
        .catch(err => console.error('Error deleting session:', err))
    }
    setSessionId(null)
    setViewerData(null)
    setMetadata(null)
    setSegmentation(null)
    setSelectedModel(null)
    setError(null)
  }

  return (
    <div className="container">
      <header className="header">
        <h1>DICOM Viewer - nnU-Net Segmentation</h1>
        {sessionId && (
          <button onClick={handleReset}>New Session</button>
        )}
      </header>

      <div className="main-content">
        <aside className="sidebar">
          {!sessionId ? (
            <FileUpload onFilesUploaded={handleFilesUploaded} />
          ) : (
            <>
              {metadata && (
                <div className="metadata">
                  <h3>Image Information</h3>
                  <div className="metadata-item">
                    <span className="metadata-label">Modality:</span>
                    <span className="metadata-value">{metadata.Modality}</span>
                  </div>
                  <div className="metadata-item">
                    <span className="metadata-label">Patient:</span>
                    <span className="metadata-value">{metadata.PatientName}</span>
                  </div>
                  <div className="metadata-item">
                    <span className="metadata-label">Study Date:</span>
                    <span className="metadata-value">{metadata.StudyDate}</span>
                  </div>
                  <div className="metadata-item">
                    <span className="metadata-label">Series:</span>
                    <span className="metadata-value">{metadata.SeriesDescription}</span>
                  </div>
                </div>
              )}

              <div className="segmentation-controls">
                <h3>Segmentation</h3>
                <ModelSelector
                  models={models}
                  selectedModel={selectedModel}
                  onSelectModel={setSelectedModel}
                />
                <button
                  onClick={handleRunSegmentation}
                  disabled={!selectedModel || loading}
                  style={{ width: '100%', marginTop: '1rem' }}
                >
                  {loading ? 'Running...' : 'Run Segmentation'}
                </button>
              </div>
            </>
          )}

          {error && (
            <div className="error">
              {error}
            </div>
          )}
        </aside>

        <main className="viewer-area">
          {viewerData && sessionId ? (
            <MultiplanarViewer
              sessionId={sessionId}
              viewerData={viewerData}
              segmentation={segmentation}
            />
          ) : (
            <div style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              height: '100%',
              color: '#666',
              fontSize: '1.2rem'
            }}>
              Upload DICOM files to begin
            </div>
          )}
        </main>
      </div>

      {loading && (
        <div className="loading">
          <div className="spinner"></div>
          <p>Processing...</p>
        </div>
      )}
    </div>
  )
}

export default App
