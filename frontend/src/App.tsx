import { useState } from 'react'
import RemissvarGenerator from './components/RemissvarGenerator'
import './App.css'

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <div className="container">
          <h1>Remissanalys</h1>
          <p className="subtitle">Länsstyrelsen Västra Götaland - AI-stödd remissvar-generering</p>
        </div>
      </header>

      <main className="container">
        <RemissvarGenerator />
      </main>

      <footer className="app-footer">
        <div className="container">
          <p>Använder 28-perspektivsmodellen med Anthropic Claude AI</p>
        </div>
      </footer>
    </div>
  )
}

export default App
