import { useState } from 'react'
import { Download, FileText, FileType, Copy, CheckCircle } from 'lucide-react'
import { api } from '../services/api'

interface ExportOptionsProps {
  remissvarText: string
  metadata: any
  onBack: () => void
}

const ExportOptions = ({ remissvarText, metadata, onBack }: ExportOptionsProps) => {
  const [copied, setCopied] = useState(false)
  const [isExportingWord, setIsExportingWord] = useState(false)

  const handleCopyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(remissvarText)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (error) {
      console.error('Failed to copy:', error)
    }
  }

  const handleDownloadMarkdown = () => {
    const blob = new Blob([remissvarText], { type: 'text/markdown;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `remissvar_${new Date().toISOString().split('T')[0]}.md`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  const handleDownloadTxt = () => {
    const blob = new Blob([remissvarText], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `remissvar_${new Date().toISOString().split('T')[0]}.txt`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  const handleDownloadWord = async () => {
    try {
      setIsExportingWord(true)

      // Extrahera SOU-information från metadata
      const souTitle = metadata?.title || metadata?.sou_title || 'SOU-utredning'
      const souNumber = metadata?.sou_number || 'SOU 20XX:XX'

      // Anropa API för DOCX-export
      const blob = await api.exportDOCX({
        remissvar_text: remissvarText,
        sou_title: souTitle,
        sou_number: souNumber,
        department: 'Justitiedepartementet',
        department_email: 'ju.remissvar@regeringskansliet.se',
        datum: new Date().toISOString().split('T')[0],
      })

      // Ladda ner filen
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `remissvar_${new Date().toISOString().split('T')[0]}.docx`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Word export failed:', error)
      alert('Fel vid Word-export. Försök igen eller kontakta support.')
    } finally {
      setIsExportingWord(false)
    }
  }

  const wordCount = remissvarText.split(/\s+/).filter(w => w.length > 0).length
  const charCount = remissvarText.length
  const generatedAt = metadata?.generated_at
    ? new Date(metadata.generated_at).toLocaleString('sv-SE')
    : 'N/A'

  return (
    <div className="card">
      <h2>Exportera remissvar</h2>
      <p style={{ color: 'var(--text-light)', marginBottom: '24px' }}>
        Ditt remissvar är klart! Välj hur du vill exportera det.
      </p>

      <div className="alert alert-success" style={{ marginBottom: '24px' }}>
        <CheckCircle size={20} style={{ marginRight: '8px', display: 'inline-block', verticalAlign: 'middle' }} />
        <strong>Klart!</strong> Remissvaret är genererat och validerat.
      </div>

      <div className="stats-grid" style={{ marginBottom: '32px' }}>
        <div className="stat-card">
          <div className="stat-value">{wordCount.toLocaleString('sv-SE')}</div>
          <div className="stat-label">Ord</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{charCount.toLocaleString('sv-SE')}</div>
          <div className="stat-label">Tecken</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{metadata?.model || 'Claude'}</div>
          <div className="stat-label">AI-modell</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ fontSize: '14px' }}>{generatedAt}</div>
          <div className="stat-label">Genererad</div>
        </div>
      </div>

      <h3 style={{ marginBottom: '16px' }}>Exportalternativ</h3>

      <div style={{ display: 'grid', gap: '16px', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))' }}>
        {/* Word export - Primary option with template formatting */}
        <button
          onClick={handleDownloadWord}
          disabled={isExportingWord}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            padding: '20px',
            backgroundColor: isExportingWord ? '#ccc' : 'var(--primary)',
            color: 'white',
            borderRadius: '8px',
            textAlign: 'left',
            cursor: isExportingWord ? 'not-allowed' : 'pointer',
            opacity: isExportingWord ? 0.7 : 1,
            transition: 'all 0.3s',
            gridColumn: '1 / -1', // Make it span full width as primary option
          }}
        >
          <Download size={28} />
          <div style={{ flex: 1 }}>
            <div style={{ fontWeight: 700, marginBottom: '4px', fontSize: '15px' }}>
              {isExportingWord ? 'Skapar Word-dokument...' : 'Ladda ner Word (rekommenderat)'}
            </div>
            <div style={{ fontSize: '13px', opacity: 0.95 }}>
              Formaterat enligt Länsstyrelsens officiella mall
            </div>
          </div>
        </button>

        <button
          onClick={handleCopyToClipboard}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            padding: '20px',
            backgroundColor: copied ? 'var(--success)' : 'var(--primary)',
            color: 'white',
            borderRadius: '8px',
            textAlign: 'left',
            transition: 'all 0.3s'
          }}
        >
          {copied ? <CheckCircle size={24} /> : <Copy size={24} />}
          <div>
            <div style={{ fontWeight: 600, marginBottom: '4px' }}>
              {copied ? 'Kopierat!' : 'Kopiera till urklipp'}
            </div>
            <div style={{ fontSize: '13px', opacity: 0.9 }}>
              {copied ? 'Texten är kopierad' : 'Klistra in i Word eller annat program'}
            </div>
          </div>
        </button>

        <button
          onClick={handleDownloadMarkdown}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            padding: '20px',
            backgroundColor: 'var(--secondary)',
            color: 'white',
            borderRadius: '8px',
            textAlign: 'left'
          }}
        >
          <FileText size={24} />
          <div>
            <div style={{ fontWeight: 600, marginBottom: '4px' }}>
              Ladda ner Markdown
            </div>
            <div style={{ fontSize: '13px', opacity: 0.9 }}>
              .md-fil för versionshantering
            </div>
          </div>
        </button>

        <button
          onClick={handleDownloadTxt}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            padding: '20px',
            backgroundColor: 'var(--text)',
            color: 'white',
            borderRadius: '8px',
            textAlign: 'left'
          }}
        >
          <FileType size={24} />
          <div>
            <div style={{ fontWeight: 600, marginBottom: '4px' }}>
              Ladda ner textfil
            </div>
            <div style={{ fontSize: '13px', opacity: 0.9 }}>
              .txt-fil för maximal kompatibilitet
            </div>
          </div>
        </button>
      </div>

      <div className="alert" style={{
        marginTop: '32px',
        backgroundColor: '#fff9e6',
        borderLeft: '4px solid var(--accent)',
        color: 'var(--text)'
      }}>
        <strong>Nästa steg:</strong>
        <ol style={{ marginTop: '8px', marginLeft: '20px', marginBottom: 0 }}>
          <li>Öppna Word-filen och granska innehållet noggrant</li>
          <li>Komplettera med specifika exempel från verksamheten</li>
          <li>Lägg till referenser till interna dokument</li>
          <li>Fyll i "De som medverkat i beslutet" med rätt namn</li>
          <li>Låt handläggare och expert granska innan inskickning</li>
        </ol>
      </div>

      <div className="button-group space-between" style={{ marginTop: '32px' }}>
        <button
          className="btn-outline"
          onClick={onBack}
        >
          Tillbaka
        </button>
        <button
          className="btn-primary"
          onClick={() => window.location.reload()}
        >
          Börja om
        </button>
      </div>
    </div>
  )
}

export default ExportOptions
