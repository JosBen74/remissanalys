import { useState, useEffect } from 'react'
import { Plus, Trash2, Info } from 'lucide-react'
import { api } from '../services/api'
import type { ContextData } from '../types'

interface ContextFormProps {
  initialContext: ContextData
  onSubmit: (context: ContextData) => void
  onBack: () => void
}

const ContextForm = ({ initialContext, onSubmit, onBack }: ContextFormProps) => {
  const [context, setContext] = useState<ContextData>(initialContext)
  const [showTemplate, setShowTemplate] = useState(false)

  const loadTemplate = async () => {
    try {
      const template = await api.getContextTemplate()
      setContext(template)
      setShowTemplate(false)
    } catch (error) {
      console.error('Failed to load template:', error)
    }
  }

  const addItem = (field: keyof ContextData) => {
    setContext(prev => ({
      ...prev,
      [field]: [...(prev[field] || []), '']
    }))
  }

  const removeItem = (field: keyof ContextData, index: number) => {
    setContext(prev => ({
      ...prev,
      [field]: prev[field]?.filter((_, i) => i !== index) || []
    }))
  }

  const updateItem = (field: keyof ContextData, index: number, value: string) => {
    setContext(prev => ({
      ...prev,
      [field]: prev[field]?.map((item, i) => i === index ? value : item) || []
    }))
  }

  const handleSubmit = () => {
    // Filter out empty strings
    const cleanedContext: ContextData = {
      erfarenheter: context.erfarenheter?.filter(e => e.trim()) || [],
      referenser: context.referenser?.filter(r => r.trim()) || [],
      prioriterade_forslag: context.prioriterade_forslag?.filter(p => p.trim()) || [],
      regionala_exempel: context.regionala_exempel?.filter(r => r.trim()) || []
    }
    onSubmit(cleanedContext)
  }

  const renderInputList = (
    field: keyof ContextData,
    label: string,
    placeholder: string,
    helperText: string
  ) => {
    const items = context[field] || []

    return (
      <div className="form-group">
        <label>{label}</label>
        <p className="helper-text">{helperText}</p>

        <div className="input-list">
          {items.map((item, index) => (
            <div key={index} className="input-list-item">
              <input
                type="text"
                value={item}
                onChange={(e) => updateItem(field, index, e.target.value)}
                placeholder={placeholder}
              />
              <button
                onClick={() => removeItem(field, index)}
                style={{ backgroundColor: 'var(--error)', color: 'white' }}
                title="Ta bort"
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))}

          <button
            className="add-button"
            onClick={() => addItem(field)}
          >
            <Plus size={16} style={{ marginRight: '4px', display: 'inline-block', verticalAlign: 'middle' }} />
            Lägg till
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '24px' }}>
        <div>
          <h2>Lägg till kontext</h2>
          <p style={{ color: 'var(--text-light)', marginTop: '8px' }}>
            Lägg till Länsstyrelsens erfarenheter, referenser och prioriteringar för att förbättra remissvaret.
          </p>
        </div>
        <button
          className="btn-outline"
          onClick={loadTemplate}
          style={{ marginLeft: '16px' }}
        >
          Ladda mall
        </button>
      </div>

      <div className="alert" style={{
        marginBottom: '24px',
        backgroundColor: '#fff9e6',
        borderLeft: '4px solid var(--accent)',
        color: 'var(--text)'
      }}>
        <Info size={20} style={{ marginRight: '8px', display: 'inline-block', verticalAlign: 'middle' }} />
        Kontext är valfritt men rekommenderas för att ge AI:n specifik information om Länsstyrelsens arbete.
      </div>

      {renderInputList(
        'erfarenheter',
        'Länsstyrelsens erfarenheter',
        't.ex. "Tidiga för-samråd sedan 2020 med goda resultat"',
        'Konkreta erfarenheter från verksamheten som är relevanta för utredningen'
      )}

      {renderInputList(
        'referenser',
        'Referenser och dokument',
        't.ex. "Landshövding Stens skrivelse om kompensatoriska åtgärder"',
        'Dokument, skrivelser eller underlag att referera till'
      )}

      {renderInputList(
        'prioriterade_forslag',
        'Prioriterade förslag',
        't.ex. "Förslag 7.4.4 - Stärkt länsstyrelseroll"',
        'Specifika förslag i utredningen som är särskilt viktiga att kommentera'
      )}

      {renderInputList(
        'regionala_exempel',
        'Regionala exempel',
        't.ex. "Järnvägen Göteborg-Borås"',
        'Regionspecifika projekt eller exempel från Västra Götaland'
      )}

      <div className="button-group space-between" style={{ marginTop: '32px' }}>
        <button
          className="btn-outline"
          onClick={onBack}
        >
          Tillbaka
        </button>
        <button
          className="btn-primary"
          onClick={handleSubmit}
        >
          Fortsätt till generering
        </button>
      </div>
    </div>
  )
}

export default ContextForm
