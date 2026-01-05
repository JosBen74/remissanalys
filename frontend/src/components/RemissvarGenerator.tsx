import { useState } from 'react'
import { FileText, Settings, Eye, CheckSquare, Download } from 'lucide-react'
import PDFUpload from './PDFUpload'
import ContextForm from './ContextForm'
import RemissvarPreview from './RemissvarPreview'
import ValidationChecklist from './ValidationChecklist'
import ExportOptions from './ExportOptions'
import type { RemissvarState, ContextData } from '../types'
import './RemissvarGenerator.css'

const RemissvarGenerator = () => {
  const [state, setState] = useState<RemissvarState>({
    step: 'upload',
    souText: '',
    context: {
      erfarenheter: [],
      referenser: [],
      prioriterade_forslag: [],
      regionala_exempel: []
    },
    remissvarText: '',
    isGenerating: false,
    error: null,
    metadata: null
  })

  const handlePDFUploaded = (text: string, metadata: any) => {
    setState(prev => ({
      ...prev,
      souText: text,
      metadata: metadata,
      step: 'context',
      error: null
    }))
  }

  const handleContextSubmit = (context: ContextData) => {
    setState(prev => ({
      ...prev,
      context,
      step: 'generate'
    }))
  }

  const handleRemissvarGenerated = (text: string, metadata: any) => {
    setState(prev => ({
      ...prev,
      remissvarText: text,
      metadata: { ...prev.metadata, ...metadata },
      step: 'preview',
      isGenerating: false,
      error: null
    }))
  }

  const handleGenerationError = (error: string) => {
    setState(prev => ({
      ...prev,
      isGenerating: false,
      error
    }))
  }

  const handleValidationComplete = () => {
    setState(prev => ({
      ...prev,
      step: 'export'
    }))
  }

  const goToStep = (step: RemissvarState['step']) => {
    setState(prev => ({ ...prev, step }))
  }

  const steps = [
    { id: 'upload', label: 'Ladda upp SOU', icon: FileText },
    { id: 'context', label: 'Kontext', icon: Settings },
    { id: 'generate', label: 'Generera', icon: Settings },
    { id: 'preview', label: 'Förhandsgranska', icon: Eye },
    { id: 'validate', label: 'Validera', icon: CheckSquare },
    { id: 'export', label: 'Exportera', icon: Download },
  ] as const

  const currentStepIndex = steps.findIndex(s => s.id === state.step)

  return (
    <div className="remissvar-generator">
      {/* Progress steps */}
      <div className="card">
        <div className="steps-container">
          {steps.map((step, index) => {
            const Icon = step.icon
            const isActive = index === currentStepIndex
            const isCompleted = index < currentStepIndex
            const isClickable = index <= currentStepIndex

            return (
              <div
                key={step.id}
                className={`step ${isActive ? 'active' : ''} ${isCompleted ? 'completed' : ''} ${isClickable ? 'clickable' : ''}`}
                onClick={() => isClickable && goToStep(step.id)}
              >
                <div className="step-icon">
                  <Icon size={20} />
                </div>
                <div className="step-label">{step.label}</div>
                {index < steps.length - 1 && <div className="step-connector" />}
              </div>
            )
          })}
        </div>
      </div>

      {/* Error display */}
      {state.error && (
        <div className="alert alert-error">
          <strong>Fel:</strong> {state.error}
        </div>
      )}

      {/* Step content */}
      <div className="step-content">
        {state.step === 'upload' && (
          <PDFUpload
            onPDFUploaded={handlePDFUploaded}
            onError={handleGenerationError}
          />
        )}

        {state.step === 'context' && (
          <ContextForm
            initialContext={state.context}
            onSubmit={handleContextSubmit}
            onBack={() => goToStep('upload')}
          />
        )}

        {state.step === 'generate' && (
          <RemissvarPreview
            souText={state.souText}
            context={state.context}
            remissvarText={state.remissvarText}
            isGenerating={state.isGenerating}
            onGenerate={() => setState(prev => ({ ...prev, isGenerating: true }))}
            onGenerated={handleRemissvarGenerated}
            onError={handleGenerationError}
            onNext={() => goToStep('preview')}
            onBack={() => goToStep('context')}
          />
        )}

        {state.step === 'preview' && state.remissvarText && (
          <div className="card">
            <h2>Förhandsgranska remissvar</h2>
            <p style={{ color: 'var(--text-light)', marginBottom: '24px' }}>
              Granska det genererade remissvaret innan validering.
            </p>

            <div style={{
              backgroundColor: 'var(--bg)',
              border: '1px solid var(--border)',
              borderRadius: '8px',
              padding: '24px',
              marginBottom: '24px',
              maxHeight: '600px',
              overflowY: 'auto'
            }}>
              <div style={{
                whiteSpace: 'pre-wrap',
                fontFamily: 'var(--font-mono)',
                fontSize: '14px',
                lineHeight: '1.6'
              }}>
                {state.remissvarText}
              </div>
            </div>

            <div className="stats-grid" style={{ marginBottom: '24px' }}>
              <div className="stat-card">
                <div className="stat-value">{state.remissvarText.length}</div>
                <div className="stat-label">Tecken</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{state.remissvarText.split(/\s+/).length}</div>
                <div className="stat-label">Ord</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{state.metadata?.model || 'Claude'}</div>
                <div className="stat-label">AI-modell</div>
              </div>
            </div>

            <div className="button-group space-between">
              <button
                className="btn-outline"
                onClick={() => goToStep('generate')}
              >
                Tillbaka
              </button>
              <button
                className="btn-primary"
                onClick={() => goToStep('validate')}
              >
                Fortsätt till validering
              </button>
            </div>
          </div>
        )}

        {state.step === 'validate' && (
          <ValidationChecklist
            remissvarText={state.remissvarText}
            onComplete={handleValidationComplete}
            onBack={() => goToStep('preview')}
          />
        )}

        {state.step === 'export' && (
          <ExportOptions
            remissvarText={state.remissvarText}
            metadata={state.metadata}
            onBack={() => goToStep('validate')}
          />
        )}
      </div>
    </div>
  )
}

export default RemissvarGenerator
