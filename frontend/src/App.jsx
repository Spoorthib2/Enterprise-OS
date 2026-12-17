import React, { useRef, useState } from 'react'

function App() {
  const [activeSection, setActiveSection] = useState('Home')
  const [selectedFile, setSelectedFile] = useState(null)
  const [question, setQuestion] = useState('')
  const [uploadStatus, setUploadStatus] = useState('')
  const [uploadResult, setUploadResult] = useState(null)

  const fileInputRef = useRef(null)

  const scrollToSection = (sectionId, sectionName) => {
    const element = document.getElementById(sectionId)

    if (element) {
      element.scrollIntoView({
        behavior: 'smooth',
        block: 'start',
      })
    }

    setActiveSection(sectionName)
  }

  const handleUploadClick = () => {
    fileInputRef.current?.click()
  }

  // Upload PDF to FastAPI backend
  const handleFileChange = async (event) => {
    const file = event.target.files?.[0]

    if (!file) {
      return
    }

    if (file.type !== 'application/pdf') {
      alert('Please select a PDF file.')
      event.target.value = ''
      return
    }

    setSelectedFile(file)
    setUploadStatus('Uploading and processing...')
    setUploadResult(null)

    try {
      const formData = new FormData()

      formData.append('file', file)

      const response = await fetch(
       'http://127.0.0.1:8000/api/v1/documents/upload',
        {
          method: 'POST',
          body: formData,
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Unable to upload the document.'
        )
      }

      setUploadResult(data)
      setUploadStatus('success')

      console.log('EnterpriseOS upload result:', data)
    } catch (error) {
      console.error('Upload error:', error)

      setUploadStatus(
        error.message || 'Something went wrong while uploading.'
      )
    }

    event.target.value = ''
  }

  const handleAskQuestion = () => {
    if (!question.trim()) {
      return
    }

    alert(`Your question is ready: ${question}`)
    setQuestion('')
  }

  return (
    <div className="app">
      {/* Animated background */}
      <div className="background-glow glow-one" />
      <div className="background-glow glow-two" />
      <div className="background-grid" />

      {/* Hidden PDF input */}
      <input
        ref={fileInputRef}
        type="file"
        accept="application/pdf,.pdf"
        hidden
        onChange={handleFileChange}
      />

      {/* Navigation */}
      <header className="navbar">
        <button
          className="brand"
          onClick={() => scrollToSection('home', 'Home')}
          aria-label="Go to home"
        >
          <div className="brand-icon">✦</div>

          <span>
            Enterprise<span>OS</span>
          </span>
        </button>

        <nav>
          <button
            className={
              activeSection === 'Home'
                ? 'nav-link active'
                : 'nav-link'
            }
            onClick={() => scrollToSection('home', 'Home')}
          >
            Home
          </button>

          <button
            className={
              activeSection === 'Features'
                ? 'nav-link active'
                : 'nav-link'
            }
            onClick={() =>
              scrollToSection('features', 'Features')
            }
          >
            Features
          </button>

          <button
            className={
              activeSection === 'How it works'
                ? 'nav-link active'
                : 'nav-link'
            }
            onClick={() =>
              scrollToSection('workflow', 'How it works')
            }
          >
            How it works
          </button>
        </nav>

        <button
          className="nav-cta"
          onClick={() =>
            scrollToSection('workspace', 'Workspace')
          }
        >
          Open Workspace
          <span>→</span>
        </button>
      </header>

      <main>
        {/* HERO */}
        <section className="hero" id="home">
          <div className="hero-content">
            <div className="status-pill">
              <span className="pulse-dot" />
              AI document intelligence
            </div>

            <h1>
              Your documents.
              <br />

              <span className="gradient-text">
                Your knowledge.
              </span>

              <br />

              One AI.
            </h1>

            <p className="hero-description">
              Upload your documents, search through them
              intelligently, and ask questions using a private
              AI-powered knowledge system.
            </p>

            <div className="hero-actions">
              <button
                className="primary-button"
                onClick={handleUploadClick}
              >
                Upload a document
                <span>↗</span>
              </button>

              <button
                className="secondary-button"
                onClick={() =>
                  scrollToSection('features', 'Features')
                }
              >
                Explore EnterpriseOS
                <span>↓</span>
              </button>
            </div>

            {/* Selected file */}
            {selectedFile && (
              <div className="selected-file">
                <span>📄</span>

                <span>
                  Selected:{' '}
                  <strong>{selectedFile.name}</strong>
                </span>
              </div>
            )}

            {/* Upload processing */}
            {uploadStatus === 'Uploading and processing...' && (
              <div className="selected-file">
                <span>⏳</span>

                <span>
                  Processing document...
                </span>
              </div>
            )}

            {/* Upload success */}
            {uploadStatus === 'success' && uploadResult && (
              <div className="selected-file">
                <span>✅</span>

                <span>
                  Indexed successfully —{' '}
                  <strong>
                    {uploadResult.chunks_stored} chunks
                  </strong>{' '}
                  from{' '}
                  <strong>
                    {uploadResult.pages_processed} pages
                  </strong>
                </span>
              </div>
            )}

            {/* Upload error */}
            {uploadStatus &&
              uploadStatus !== 'Uploading and processing...' &&
              uploadStatus !== 'success' &&
              !uploadResult && (
                <div className="selected-file">
                  <span>❌</span>

                  <span>{uploadStatus}</span>
                </div>
              )}

            <div className="trust-row">
              <span>✓ Private documents</span>
              <span>✓ Semantic search</span>
              <span>✓ Local AI</span>
            </div>
          </div>

          {/* AI VISUAL */}
          <div className="hero-visual">
            <div className="orbit orbit-one" />
            <div className="orbit orbit-two" />

            <div className="ai-card" id="workspace">
              <div className="ai-card-header">
                <div className="ai-avatar">✦</div>

                <div>
                  <strong>EnterpriseOS AI</strong>
                  <small>Document assistant</small>
                </div>

                <div className="online-dot" />
              </div>

              <div className="question-bubble">
                What is EnterpriseOS?
              </div>

              <div className="answer-card">
                <div className="answer-icon">
                  AI
                </div>

                <div>
                  <p>
                    EnterpriseOS is an intelligent document
                    management system designed to help
                    organizations find information quickly.
                  </p>

                  <div className="source-tag">
                    📄 enterpriseos_sample.pdf
                  </div>
                </div>
              </div>

              <div className="chat-input">
                <input
                  type="text"
                  value={question}
                  placeholder="Ask anything about your documents..."
                  onChange={(event) =>
                    setQuestion(event.target.value)
                  }
                  onKeyDown={(event) => {
                    if (event.key === 'Enter') {
                      handleAskQuestion()
                    }
                  }}
                />

                <button
                  type="button"
                  onClick={handleAskQuestion}
                  aria-label="Send question"
                >
                  ↑
                </button>
              </div>
            </div>

            <button
              className="floating-chip chip-one"
              onClick={() =>
                scrollToSection('features', 'Features')
              }
            >
              <span>✦</span>
              Semantic Search
            </button>

            <button
              className="floating-chip chip-two"
              onClick={handleUploadClick}
            >
              <span>⚡</span>
              Local AI
            </button>

            <button
              className="floating-chip chip-three"
              onClick={() =>
                scrollToSection('workflow', 'How it works')
              }
            >
              <span>📚</span>
              Your Knowledge
            </button>
          </div>
        </section>

        {/* FEATURES */}
        <section
          className="features-section"
          id="features"
        >
          <div className="section-heading">
            <p className="section-label">
              BUILT FOR KNOWLEDGE
            </p>

            <h2>
              Everything your documents need.
            </h2>

            <p>
              A complete AI workflow from document upload
              to intelligent answers.
            </p>
          </div>

          <div className="feature-grid">
            <button
              className="feature-card"
              onClick={handleUploadClick}
            >
              <div className="feature-icon">
                📄
              </div>

              <div className="feature-number">
                01
              </div>

              <h3>Upload Documents</h3>

              <p>
                Add your PDFs and build your private
                knowledge base.
              </p>

              <span className="feature-arrow">
                ↗
              </span>
            </button>

            <button
              className="feature-card"
              onClick={() =>
                scrollToSection(
                  'workspace',
                  'Workspace'
                )
              }
            >
              <div className="feature-icon">
                🧠
              </div>

              <div className="feature-number">
                02
              </div>

              <h3>AI-Powered Search</h3>

              <p>
                Find relevant information using
                semantic search.
              </p>

              <span className="feature-arrow">
                ↗
              </span>
            </button>

            <button
              className="feature-card"
              onClick={() =>
                document
                  .getElementById('workspace')
                  ?.scrollIntoView({
                    behavior: 'smooth',
                  })
              }
            >
              <div className="feature-icon">
                ⚡
              </div>

              <div className="feature-number">
                03
              </div>

              <h3>Instant Answers</h3>

              <p>
                Ask questions and get answers grounded
                in your documents.
              </p>

              <span className="feature-arrow">
                ↗
              </span>
            </button>
          </div>
        </section>

        {/* WORKFLOW */}
        <section
          className="workflow-section"
          id="workflow"
        >
          <div className="section-heading">
            <p className="section-label">
              HOW IT WORKS
            </p>

            <h2>From PDF to answer.</h2>
          </div>

          <div className="workflow">
            <button
              className="workflow-step"
              onClick={handleUploadClick}
            >
              <div className="step-number">
                01
              </div>

              <div>
                <h3>Upload</h3>
                <p>
                  Add your PDF documents.
                </p>
              </div>
            </button>

            <button
              className="workflow-step"
              onClick={() =>
                scrollToSection(
                  'workflow',
                  'How it works'
                )
              }
            >
              <div className="step-number">
                02
              </div>

              <div>
                <h3>Process</h3>
                <p>
                  Extract and split the content.
                </p>
              </div>
            </button>

            <button
              className="workflow-step"
              onClick={() =>
                scrollToSection(
                  'workflow',
                  'How it works'
                )
              }
            >
              <div className="step-number">
                03
              </div>

              <div>
                <h3>Understand</h3>
                <p>
                  Generate semantic embeddings.
                </p>
              </div>
            </button>

            <button
              className="workflow-step"
              onClick={() =>
                scrollToSection(
                  'workspace',
                  'Workspace'
                )
              }
            >
              <div className="step-number">
                04
              </div>

              <div>
                <h3>Ask</h3>
                <p>
                  Chat with your knowledge base.
                </p>
              </div>
            </button>
          </div>
        </section>
      </main>

      <footer>
        <button
          className="brand"
          onClick={() =>
            scrollToSection('home', 'Home')
          }
        >
          <div className="brand-icon">
            ✦
          </div>

          <span>
            Enterprise<span>OS</span>
          </span>
        </button>

        <p>
          Intelligent document management.
        </p>
      </footer>
    </div>
  )
}

export default App