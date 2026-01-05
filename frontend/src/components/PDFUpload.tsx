import { useState, useRef } from 'react'
import { Upload, FileText, Loader, Link as LinkIcon } from 'lucide-react'
import { api } from '../services/api'

interface PDFUploadProps {
  onPDFUploaded: (text: string, metadata: any) => void
  onError: (error: string) => void
}

type UploadMode = 'pdf' | 'url'

const PDFUpload = ({ onPDFUploaded, onError }: PDFUploadProps) => {
  const [mode, setMode] = useState<UploadMode>('url')
  const [isDragging, setIsDragging] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState<{
    filename?: string
    charCount?: number
    sourceType?: string
  }>({})
  const [url, setUrl] = useState('')
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = () => {
    setIsDragging(false)
  }

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)

    const files = Array.from(e.dataTransfer.files)
    const pdfFile = files.find(f => f.name.toLowerCase().endsWith('.pdf'))

    if (pdfFile) {
      await handleFileUpload(pdfFile)
    } else {
      onError('Endast PDF-filer är tillåtna')
    }
  }

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      await handleFileUpload(file)
    }
  }

  const handleFileUpload = async (file: File) => {
    // Check file size (warn if > 5MB)
    const fileSizeMB = file.size / (1024 * 1024)
    if (fileSizeMB > 50) {
      onError(`Filen är för stor (${fileSizeMB.toFixed(1)} MB). Max 50 MB tillåtet.`)
      return
    }

    if (fileSizeMB > 5) {
      const proceed = window.confirm(
        `Filen är stor (${fileSizeMB.toFixed(1)} MB) och kan ta flera minuter att bearbeta. ` +
        `Rekommendation: Använd URL-metoden istället för snabbare bearbetning.\n\n` +
        `Vill du fortsätta ändå?`
      )
      if (!proceed) return
    }

    setIsLoading(true)
    setUploadProgress({ filename: file.name })

    try {
      const response = await api.uploadPDF(file)
      setUploadProgress({
        filename: response.filename || file.name,
        charCount: response.char_count,
        sourceType: 'pdf'
      })

      // Wait a moment to show stats
      setTimeout(() => {
        onPDFUploaded(response.text, response.metadata)
      }, 1000)

    } catch (error: any) {
      console.error('PDF upload error:', error)
      onError(error.response?.data?.detail || 'Fel vid PDF-uppladdning. För stora filer, prova URL-metoden istället.')
      setIsLoading(false)
      setUploadProgress({})
    }
  }

  const handleURLSubmit = async () => {
    if (!url.trim()) {
      onError('Vänligen ange en URL')
      return
    }

    // Validera att det är regeringen.se
    if (!url.includes('regeringen.se')) {
      onError('Endast URL:er från regeringen.se är tillåtna')
      return
    }

    setIsLoading(true)
    setUploadProgress({ filename: url })

    try {
      const response = await api.fetchFromURL(url)
      setUploadProgress({
        filename: response.metadata?.title || url,
        charCount: response.char_count,
        sourceType: response.source_type
      })

      // Wait a moment to show stats
      setTimeout(() => {
        onPDFUploaded(response.text, response.metadata)
      }, 1000)

    } catch (error: any) {
      console.error('URL fetch error:', error)
      onError(error.response?.data?.detail || 'Fel vid hämtning från URL')
      setIsLoading(false)
      setUploadProgress({})
    }
  }

  return (
    <div className="card">
      <h2>Hämta SOU-utredning</h2>
      <p style={{ color: 'var(--text-light)', marginBottom: '24px' }}>
        Hämta betänkandet från regeringen.se eller ladda upp en PDF.
      </p>

      {/* Mode toggle */}
      <div style={{ display: 'flex', gap: '8px', marginBottom: '24px' }}>
        <button
          className={mode === 'url' ? 'btn-primary' : 'btn-outline'}
          onClick={() => setMode('url')}
          disabled={isLoading}
        >
          <LinkIcon size={16} style={{ marginRight: '8px', display: 'inline-block', verticalAlign: 'middle' }} />
          Från URL
        </button>
        <button
          className={mode === 'pdf' ? 'btn-primary' : 'btn-outline'}
          onClick={() => setMode('pdf')}
          disabled={isLoading}
        >
          <Upload size={16} style={{ marginRight: '8px', display: 'inline-block', verticalAlign: 'middle' }} />
          Ladda upp PDF
        </button>
      </div>

      {/* URL mode */}
      {mode === 'url' && !isLoading && (
        <div>
          <div className="form-group">
            <label>URL till remiss på regeringen.se</label>
            <input
              type="text"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://www.regeringen.se/remisser/..."
              onKeyDown={(e) => e.key === 'Enter' && handleURLSubmit()}
              style={{ marginBottom: '12px' }}
            />
            <p className="helper-text">
              Exempel: https://www.regeringen.se/remisser/2025/10/remiss-av-sou-202429-goda-mojligheter-till-okat-valstand...
            </p>
          </div>

          <button
            className="btn-primary"
            onClick={handleURLSubmit}
            disabled={!url.trim()}
            style={{ width: '100%', padding: '12px' }}
          >
            <LinkIcon size={20} style={{ marginRight: '8px', display: 'inline-block', verticalAlign: 'middle' }} />
            Hämta från URL
          </button>
        </div>
      )}

      {/* PDF upload mode */}
      {mode === 'pdf' && !isLoading && (
        <div
          className={`file-upload-area ${isDragging ? 'drag-active' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf"
            onChange={handleFileSelect}
            style={{ display: 'none' }}
          />

          <Upload size={48} color="var(--primary)" style={{ marginBottom: '16px' }} />
          <h3>Dra och släpp PDF här</h3>
          <p style={{ color: 'var(--text-light)', marginTop: '8px' }}>
            eller klicka för att välja fil
          </p>
        </div>
      )}

      {/* Loading state */}
      {isLoading && (
        <div style={{ textAlign: 'center', padding: '48px' }}>
          <Loader size={48} color="var(--primary)" className="spinner" style={{ marginBottom: '16px' }} />
          <h3>{mode === 'url' ? 'Hämtar från URL...' : 'Bearbetar PDF...'}</h3>
          {uploadProgress.filename && (
            <p style={{ color: 'var(--text-light)', marginTop: '8px', wordBreak: 'break-all' }}>
              {uploadProgress.filename}
            </p>
          )}
          {uploadProgress.charCount && (
            <p style={{ color: 'var(--success)', marginTop: '8px', fontWeight: 500 }}>
              ✓ {uploadProgress.charCount.toLocaleString('sv-SE')} tecken extraherade
              {uploadProgress.sourceType && ` (${uploadProgress.sourceType === 'pdf' ? 'PDF' : 'HTML'})`}
            </p>
          )}
        </div>
      )}

      {/* Info alert */}
      {!isLoading && (
        <div className="alert" style={{
          marginTop: '24px',
          backgroundColor: '#e3f2fd',
          borderLeft: '4px solid var(--primary)',
          color: 'var(--text)'
        }}>
          <FileText size={20} style={{ marginRight: '8px', display: 'inline-block', verticalAlign: 'middle' }} />
          <strong>Tips:</strong> Innehållet kommer att analyseras enligt Länsstyrelsens 28-perspektivsmodell.
          {mode === 'url' && ' Systemet hittar automatiskt PDF:er på sidan eller extraherar HTML-text.'}
        </div>
      )}
    </div>
  )
}

export default PDFUpload
