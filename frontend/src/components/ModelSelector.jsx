import { useState } from 'react'

const CATEGORY_LABELS = {
  'brain': 'Brain',
  'head_neck': 'Head & Neck',
  'breast': 'Breast',
  'thorax': 'Thorax/Lung',
  'liver': 'Liver',
  'abdomen': 'Abdomen',
  'pelvis': 'Pelvis',
  'other': 'Other'
}

function ModelSelector({ models, selectedModel, onSelectModel }) {
  const [expandedCategories, setExpandedCategories] = useState({})

  const toggleCategory = (category) => {
    setExpandedCategories(prev => ({
      ...prev,
      [category]: !prev[category]
    }))
  }

  const handleSelectModel = (model) => {
    onSelectModel(model)
  }

  const categories = Object.entries(models).filter(([_, modelList]) => modelList.length > 0)

  if (categories.length === 0) {
    return (
      <div style={{ marginTop: '1rem', padding: '1rem', backgroundColor: '#2a2a2a', borderRadius: '4px' }}>
        <p style={{ fontSize: '0.9rem', color: '#888' }}>
          No nnU-Net models found. Please ensure models are installed in the configured directory.
        </p>
      </div>
    )
  }

  return (
    <div className="model-list">
      <h4>Select Model:</h4>
      {categories.map(([category, modelList]) => (
        <div key={category} className="model-category">
          <h3
            onClick={() => toggleCategory(category)}
            style={{ cursor: 'pointer', userSelect: 'none' }}
          >
            {expandedCategories[category] ? '▼' : '▶'} {CATEGORY_LABELS[category] || category}
            <span style={{ fontSize: '0.8em', color: '#888', marginLeft: '0.5rem' }}>
              ({modelList.length})
            </span>
          </h3>
          {expandedCategories[category] && (
            <div>
              {modelList.map((model, index) => (
                <div
                  key={index}
                  className={`model-item ${selectedModel === model ? 'selected' : ''}`}
                  onClick={() => handleSelectModel(model)}
                  title={`${model.dataset}\n${model.trainer} / ${model.plans}`}
                >
                  {model.display_name}
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

export default ModelSelector
