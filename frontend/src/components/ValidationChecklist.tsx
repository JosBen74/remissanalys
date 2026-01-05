import { useState, useEffect } from 'react'
import { CheckSquare, Square, AlertCircle } from 'lucide-react'
import { api } from '../services/api'
import type { ChecklistSection } from '../types'

interface ValidationChecklistProps {
  remissvarText: string
  onComplete: () => void
  onBack: () => void
}

const ValidationChecklist = ({ remissvarText, onComplete, onBack }: ValidationChecklistProps) => {
  const [sections, setSections] = useState<ChecklistSection[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [expandedSections, setExpandedSections] = useState<Set<number>>(new Set([0]))

  useEffect(() => {
    loadChecklist()
  }, [])

  const loadChecklist = async () => {
    try {
      const response = await api.getChecklist()
      setSections(response.sections)
      setIsLoading(false)
    } catch (error) {
      console.error('Failed to load checklist:', error)
      setIsLoading(false)
    }
  }

  const toggleSection = (index: number) => {
    setExpandedSections(prev => {
      const newSet = new Set(prev)
      if (newSet.has(index)) {
        newSet.delete(index)
      } else {
        newSet.add(index)
      }
      return newSet
    })
  }

  const toggleItem = (sectionIndex: number, itemIndex: number) => {
    setSections(prev => prev.map((section, si) => {
      if (si === sectionIndex) {
        return {
          ...section,
          items: section.items.map((item, ii) => {
            if (ii === itemIndex) {
              return { ...item, checked: !item.checked }
            }
            return item
          })
        }
      }
      return section
    }))
  }

  const toggleAllInSection = (sectionIndex: number, checked: boolean) => {
    setSections(prev => prev.map((section, si) => {
      if (si === sectionIndex) {
        return {
          ...section,
          items: section.items.map(item => ({ ...item, checked }))
        }
      }
      return section
    }))
  }

  const totalItems = sections.reduce((sum, section) => sum + section.items.length, 0)
  const checkedItems = sections.reduce(
    (sum, section) => sum + section.items.filter(item => item.checked).length,
    0
  )
  const completionRate = totalItems > 0 ? Math.round((checkedItems / totalItems) * 100) : 0

  if (isLoading) {
    return (
      <div className="card">
        <div style={{ textAlign: 'center', padding: '48px' }}>
          <div className="spinner" style={{ width: '48px', height: '48px', margin: '0 auto 24px' }} />
          <p>Laddar checklista...</p>
        </div>
      </div>
    )
  }

  return (
    <div>
      {/* Remissvar Preview */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <h3 style={{ marginBottom: '16px' }}>📄 Genererat remissvar</h3>
        <details>
          <summary style={{ cursor: 'pointer', padding: '8px', backgroundColor: 'var(--bg)', borderRadius: '4px' }}>
            Visa/dölj remissvar ({remissvarText.length} tecken)
          </summary>
          <div style={{
            backgroundColor: 'var(--bg)',
            border: '1px solid var(--border)',
            borderRadius: '8px',
            padding: '16px',
            marginTop: '12px',
            maxHeight: '400px',
            overflowY: 'auto'
          }}>
            <pre style={{
              whiteSpace: 'pre-wrap',
              fontFamily: 'var(--font-mono)',
              fontSize: '13px',
              lineHeight: '1.5',
              margin: 0
            }}>
              {remissvarText}
            </pre>
          </div>
        </details>
      </div>

      {/* Validation Checklist */}
      <div className="card">
        <h2>Validera remissvar</h2>
        <p style={{ color: 'var(--text-light)', marginBottom: '24px' }}>
          Gå igenom checklistan för att säkerställa kvalitet innan export.
        </p>

        <div className="stats-grid" style={{ marginBottom: '24px' }}>
        <div className="stat-card">
          <div className="stat-value">{completionRate}%</div>
          <div className="stat-label">Komplett</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{checkedItems}/{totalItems}</div>
          <div className="stat-label">Checkade punkter</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{sections.length}</div>
          <div className="stat-label">Sektioner</div>
        </div>
      </div>

      {completionRate < 80 && (
        <div className="alert alert-warning" style={{ marginBottom: '24px' }}>
          <AlertCircle size={20} style={{ marginRight: '8px', display: 'inline-block', verticalAlign: 'middle' }} />
          <strong>Varning:</strong> Färre än 80% av checkpunkterna är bockat. Granska remissvaret noggrant innan export.
        </div>
      )}

      <div style={{ marginBottom: '24px' }}>
        {sections.map((section, sectionIndex) => {
          const isExpanded = expandedSections.has(sectionIndex)
          const sectionChecked = section.items.filter(item => item.checked).length
          const sectionTotal = section.items.length
          const sectionRate = Math.round((sectionChecked / sectionTotal) * 100)

          return (
            <div
              key={sectionIndex}
              style={{
                border: '1px solid var(--border)',
                borderRadius: '8px',
                marginBottom: '12px',
                overflow: 'hidden'
              }}
            >
              <div
                onClick={() => toggleSection(sectionIndex)}
                style={{
                  padding: '16px',
                  cursor: 'pointer',
                  backgroundColor: isExpanded ? 'var(--bg)' : 'white',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  borderBottom: isExpanded ? '1px solid var(--border)' : 'none'
                }}
              >
                <div style={{ flex: 1 }}>
                  <h3 style={{ fontSize: '16px', marginBottom: '4px' }}>{section.name}</h3>
                  <p style={{ fontSize: '13px', color: 'var(--text-light)' }}>
                    {sectionChecked}/{sectionTotal} punkter ({sectionRate}%)
                  </p>
                </div>
                <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                  {sectionRate === 100 && (
                    <span style={{ color: 'var(--success)', fontSize: '20px' }}>✓</span>
                  )}
                  <span style={{ fontSize: '20px', color: 'var(--text-light)' }}>
                    {isExpanded ? '▼' : '▶'}
                  </span>
                </div>
              </div>

              {isExpanded && (
                <div style={{ padding: '16px', backgroundColor: 'white' }}>
                  <div style={{ marginBottom: '12px', display: 'flex', gap: '8px' }}>
                    <button
                      className="btn-outline"
                      onClick={() => toggleAllInSection(sectionIndex, true)}
                      style={{ fontSize: '13px', padding: '6px 12px' }}
                    >
                      Markera alla
                    </button>
                    <button
                      className="btn-outline"
                      onClick={() => toggleAllInSection(sectionIndex, false)}
                      style={{ fontSize: '13px', padding: '6px 12px' }}
                    >
                      Avmarkera alla
                    </button>
                  </div>

                  {section.items.map((item, itemIndex) => (
                    <div
                      key={itemIndex}
                      onClick={() => toggleItem(sectionIndex, itemIndex)}
                      style={{
                        padding: '12px',
                        cursor: 'pointer',
                        borderRadius: '4px',
                        marginBottom: '8px',
                        backgroundColor: item.checked ? '#e8f5e9' : 'var(--bg)',
                        border: '1px solid',
                        borderColor: item.checked ? 'var(--success)' : 'var(--border)',
                        display: 'flex',
                        alignItems: 'start',
                        gap: '12px',
                        transition: 'all 0.2s'
                      }}
                    >
                      {item.checked ? (
                        <CheckSquare size={20} color="var(--success)" style={{ flexShrink: 0, marginTop: '2px' }} />
                      ) : (
                        <Square size={20} color="var(--text-light)" style={{ flexShrink: 0, marginTop: '2px' }} />
                      )}
                      <span style={{
                        flex: 1,
                        fontSize: '14px',
                        color: item.checked ? 'var(--text)' : 'var(--text-light)',
                        textDecoration: item.checked ? 'line-through' : 'none'
                      }}>
                        {item.text}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )
        })}
      </div>

      <div className="button-group space-between">
        <button
          className="btn-outline"
          onClick={onBack}
        >
          Tillbaka
        </button>
        <button
          className="btn-primary"
          onClick={onComplete}
        >
          Fortsätt till export
        </button>
      </div>
      </div>
    </div>
  )
}

export default ValidationChecklist
