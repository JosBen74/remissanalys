import { useState, useEffect } from 'react'
import { Wand2, RefreshCw } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import { api } from '../services/api'
import type { ContextData } from '../types'

interface RemissvarPreviewProps {
  souText: string
  context: ContextData
  remissvarText: string
  isGenerating: boolean
  onGenerate: () => void
  onGenerated: (text: string, metadata: any) => void
  onError: (error: string) => void
  onNext: () => void
  onBack: () => void
}

const RemissvarPreview = ({
  souText,
  context,
  remissvarText,
  isGenerating,
  onGenerate,
  onGenerated,
  onError,
  onNext,
  onBack
}: RemissvarPreviewProps) => {
  const [editedText, setEditedText] = useState(remissvarText)
  const [isEditing, setIsEditing] = useState(false)

  useEffect(() => {
    setEditedText(remissvarText)
  }, [remissvarText])

  const handleGenerate = async () => {
    onGenerate()

    try {
      const response = await api.generateRemissvar({
        sou_text: souText,
        context: Object.values(context).some(arr => arr.length > 0) ? context : undefined
      })

      onGenerated(response.remissvar_text, response.metadata)
    } catch (error: any) {
      console.error('Generation error:', error)
      onError(error.response?.data?.detail || 'Fel vid generering av remissvar')
    }
  }

  const handleSaveEdit = () => {
    onGenerated(editedText, {})
    setIsEditing(false)
  }

  const wordCount = editedText.split(/\s+/).filter(w => w.length > 0).length
  const charCount = editedText.length
  const perspektivCount = (editedText.match(/###/g) || []).length

  return (
    <div className="card">
      <h2>Generera remissvar</h2>
      <p style={{ color: 'var(--text-light)', marginBottom: '24px' }}>
        Generera ett utkast till remissvar baserat på SOU-texten och din kontext.
      </p>

      {!remissvarText && !isGenerating && (
        <div style={{ textAlign: 'center', padding: '48px' }}>
          <Wand2 size={64} color="var(--primary)" style={{ marginBottom: '24px' }} />
          <h3 style={{ marginBottom: '16px' }}>Redo att generera</h3>
          <p style={{ color: 'var(--text-light)', marginBottom: '24px' }}>
            Klicka på knappen nedan för att generera ett utkast till remissvar med AI.
            Detta kan ta 30-60 sekunder.
          </p>
          <button
            className="btn-primary"
            onClick={handleGenerate}
            style={{ padding: '12px 32px', fontSize: '16px' }}
          >
            <Wand2 size={20} style={{ marginRight: '8px', display: 'inline-block', verticalAlign: 'middle' }} />
            Generera remissvar
          </button>
        </div>
      )}

      {isGenerating && (
        <div style={{ textAlign: 'center', padding: '48px' }}>
          <div className="spinner" style={{ width: '48px', height: '48px', margin: '0 auto 24px' }} />
          <h3 style={{ marginBottom: '16px' }}>Genererar remissvar...</h3>
          <p style={{ color: 'var(--text-light)' }}>
            AI:n analyserar utredningen enligt 28-perspektivsmodellen.
            Detta tar normalt 30-60 sekunder.
          </p>
        </div>
      )}

      {remissvarText && !isGenerating && (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">{wordCount.toLocaleString('sv-SE')}</div>
              <div className="stat-label">Ord</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{charCount.toLocaleString('sv-SE')}</div>
              <div className="stat-label">Tecken</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{perspektivCount}</div>
              <div className="stat-label">Perspektiv</div>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '12px', marginBottom: '16px' }}>
            <button
              className="btn-outline"
              onClick={() => setIsEditing(!isEditing)}
            >
              {isEditing ? 'Visa förhandsgranskning' : 'Redigera text'}
            </button>
            <button
              className="btn-outline"
              onClick={handleGenerate}
            >
              <RefreshCw size={16} style={{ marginRight: '4px', display: 'inline-block', verticalAlign: 'middle' }} />
              Generera om
            </button>
          </div>

          {isEditing ? (
            <div>
              <textarea
                value={editedText}
                onChange={(e) => setEditedText(e.target.value)}
                style={{
                  width: '100%',
                  minHeight: '500px',
                  fontFamily: 'monospace',
                  fontSize: '13px',
                  padding: '16px',
                  border: '1px solid var(--border)',
                  borderRadius: '8px'
                }}
              />
              <button
                className="btn-primary"
                onClick={handleSaveEdit}
                style={{ marginTop: '12px' }}
              >
                Spara ändringar
              </button>
            </div>
          ) : (
            <div className="preview-container">
              <div className="markdown-preview">
                <ReactMarkdown>{editedText}</ReactMarkdown>
              </div>
            </div>
          )}

          <div className="button-group space-between" style={{ marginTop: '24px' }}>
            <button
              className="btn-outline"
              onClick={onBack}
            >
              Tillbaka
            </button>
            <button
              className="btn-primary"
              onClick={onNext}
            >
              Fortsätt till validering
            </button>
          </div>
        </>
      )}
    </div>
  )
}

export default RemissvarPreview
