import { useState, useEffect, useRef } from 'react'
import axios from 'axios'

const API_BASE_URL = '/api'

function MultiplanarViewer({ sessionId, viewerData, segmentation }) {
  const [sliceIndices, setSliceIndices] = useState({
    axial: 0,
    coronal: 0,
    sagittal: 0
  })

  const [sliceImages, setSliceImages] = useState({
    axial: null,
    coronal: null,
    sagittal: null
  })

  const [showSegmentation, setShowSegmentation] = useState(false)
  const [windowLevel, setWindowLevel] = useState({
    center: viewerData?.intensity?.windowCenter || 0,
    width: viewerData?.intensity?.windowWidth || 1000
  })

  const canvasRefs = {
    axial: useRef(null),
    coronal: useRef(null),
    sagittal: useRef(null)
  }

  // Initialize slice indices to middle of volume
  useEffect(() => {
    if (viewerData) {
      setSliceIndices({
        axial: Math.floor(viewerData.dimensions.depth / 2),
        coronal: Math.floor(viewerData.dimensions.height / 2),
        sagittal: Math.floor(viewerData.dimensions.width / 2)
      })
      setWindowLevel({
        center: viewerData.intensity.windowCenter,
        width: viewerData.intensity.windowWidth
      })
    }
  }, [viewerData])

  // Load slice images when indices change
  useEffect(() => {
    if (sessionId) {
      loadSliceImage('axial', sliceIndices.axial)
      loadSliceImage('coronal', sliceIndices.coronal)
      loadSliceImage('sagittal', sliceIndices.sagittal)
    }
  }, [sessionId, sliceIndices, showSegmentation])

  // Draw images on canvas when they're loaded
  useEffect(() => {
    Object.entries(sliceImages).forEach(([plane, imageData]) => {
      if (imageData && canvasRefs[plane].current) {
        drawImageOnCanvas(plane, imageData)
      }
    })
  }, [sliceImages, windowLevel])

  const loadSliceImage = async (plane, sliceIndex) => {
    try {
      const url = `${API_BASE_URL}/slice/${sessionId}/${plane}/${sliceIndex}`
      const params = showSegmentation && segmentation ? { segmentation: 'true' } : {}

      const response = await axios.get(url, {
        params,
        responseType: 'blob'
      })

      const imageUrl = URL.createObjectURL(response.data)
      const img = new Image()
      img.onload = () => {
        setSliceImages(prev => ({
          ...prev,
          [plane]: img
        }))
      }
      img.src = imageUrl
    } catch (err) {
      console.error(`Error loading ${plane} slice:`, err)
    }
  }

  const drawImageOnCanvas = (plane, image) => {
    const canvas = canvasRefs[plane].current
    if (!canvas) return

    const ctx = canvas.getContext('2d')

    // Set canvas size to match container
    const container = canvas.parentElement
    canvas.width = container.clientWidth
    canvas.height = container.clientHeight

    // Clear canvas
    ctx.fillStyle = 'black'
    ctx.fillRect(0, 0, canvas.width, canvas.height)

    // Calculate scaling to fit image in canvas while maintaining aspect ratio
    const scale = Math.min(
      canvas.width / image.width,
      canvas.height / image.height
    )

    const scaledWidth = image.width * scale
    const scaledHeight = image.height * scale
    const x = (canvas.width - scaledWidth) / 2
    const y = (canvas.height - scaledHeight) / 2

    // Draw image
    ctx.drawImage(image, x, y, scaledWidth, scaledHeight)
  }

  const handleSliceChange = (plane, value) => {
    setSliceIndices(prev => ({
      ...prev,
      [plane]: parseInt(value)
    }))
  }

  const handleWindowChange = (type, value) => {
    setWindowLevel(prev => ({
      ...prev,
      [type]: parseFloat(value)
    }))
  }

  const getMaxSliceIndex = (plane) => {
    if (!viewerData) return 0

    switch (plane) {
      case 'axial':
        return viewerData.dimensions.depth - 1
      case 'coronal':
        return viewerData.dimensions.height - 1
      case 'sagittal':
        return viewerData.dimensions.width - 1
      default:
        return 0
    }
  }

  if (!viewerData) {
    return <div>Loading viewer...</div>
  }

  return (
    <>
      <div className="viewer-grid">
        {/* Axial (Transverse) View */}
        <div className="viewer-panel">
          <div className="viewer-label">Axial (Transverse)</div>
          <canvas
            ref={canvasRefs.axial}
            className="viewer-canvas"
          />
        </div>

        {/* Coronal View */}
        <div className="viewer-panel">
          <div className="viewer-label">Coronal</div>
          <canvas
            ref={canvasRefs.coronal}
            className="viewer-canvas"
          />
        </div>

        {/* Sagittal View */}
        <div className="viewer-panel">
          <div className="viewer-label">Sagittal</div>
          <canvas
            ref={canvasRefs.sagittal}
            className="viewer-canvas"
          />
        </div>

        {/* 3D/Info View (placeholder) */}
        <div className="viewer-panel">
          <div className="viewer-label">Information</div>
          <div style={{
            padding: '2rem',
            color: 'white',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.5rem'
          }}>
            <div>
              <strong>Dimensions:</strong> {viewerData.dimensions.width} × {viewerData.dimensions.height} × {viewerData.dimensions.depth}
            </div>
            <div>
              <strong>Spacing:</strong> {viewerData.spacing.x.toFixed(2)} × {viewerData.spacing.y.toFixed(2)} × {viewerData.spacing.z.toFixed(2)} mm
            </div>
            <div>
              <strong>Intensity Range:</strong> {viewerData.intensity.min.toFixed(0)} to {viewerData.intensity.max.toFixed(0)}
            </div>
            {segmentation && (
              <>
                <div style={{ marginTop: '1rem', paddingTop: '1rem', borderTop: '1px solid #333' }}>
                  <strong>Segmentation Available</strong>
                </div>
                <div>
                  <strong>Labels:</strong> {segmentation.labels.join(', ')}
                </div>
                <div style={{ marginTop: '0.5rem' }}>
                  <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                    <input
                      type="checkbox"
                      checked={showSegmentation}
                      onChange={(e) => setShowSegmentation(e.target.checked)}
                    />
                    Show Segmentation Overlay
                  </label>
                </div>
              </>
            )}
          </div>
        </div>
      </div>

      {/* Slice Controls */}
      <div className="controls">
        <div className="slider-container">
          <label>Axial:</label>
          <input
            type="range"
            min="0"
            max={getMaxSliceIndex('axial')}
            value={sliceIndices.axial}
            onChange={(e) => handleSliceChange('axial', e.target.value)}
          />
          <span className="slider-value">
            {sliceIndices.axial} / {getMaxSliceIndex('axial')}
          </span>
        </div>

        <div className="slider-container">
          <label>Coronal:</label>
          <input
            type="range"
            min="0"
            max={getMaxSliceIndex('coronal')}
            value={sliceIndices.coronal}
            onChange={(e) => handleSliceChange('coronal', e.target.value)}
          />
          <span className="slider-value">
            {sliceIndices.coronal} / {getMaxSliceIndex('coronal')}
          </span>
        </div>

        <div className="slider-container">
          <label>Sagittal:</label>
          <input
            type="range"
            min="0"
            max={getMaxSliceIndex('sagittal')}
            value={sliceIndices.sagittal}
            onChange={(e) => handleSliceChange('sagittal', e.target.value)}
          />
          <span className="slider-value">
            {sliceIndices.sagittal} / {getMaxSliceIndex('sagittal')}
          </span>
        </div>
      </div>
    </>
  )
}

export default MultiplanarViewer
