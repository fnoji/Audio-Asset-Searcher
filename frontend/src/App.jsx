import { useState, useEffect } from 'react'
import './App.css'
import AudioList from './components/AudioList'
import AudioPlayer from './components/AudioPlayer'

function App() {
  const [files, setFiles] = useState([])
  const [selectedFile, setSelectedFile] = useState(null)
  const [searchQuery, setSearchQuery] = useState("")
  const [activeTab, setActiveTab] = useState("voice") // "voice" or "sfx"
  const [sortOrder, setSortOrder] = useState("desc") // "desc" or "asc"

  const [isBatchProcessing, setIsBatchProcessing] = useState(false)

  const fetchFiles = () => {
    fetch('http://localhost:8000/files')
      .then(res => res.json())
      .then(data => setFiles(data))
      .catch(err => console.error("Error fetching files:", err))
  }

  useEffect(() => {
    fetchFiles()
  }, [])

  useEffect(() => {
    setSelectedFile(null)
  }, [activeTab])

  const handleBatchProcess = async () => {
    setIsBatchProcessing(true)
    const endpoint = activeTab === 'voice' ? '/transcribe_voices' : '/analyze_sfx_batch';
    try {
      await fetch(`http://localhost:8000${endpoint}`, { method: 'POST' })
      fetchFiles() // Refresh list to get new metadata
    } catch (err) {
      console.error("Batch processing error:", err)
    } finally {
      setIsBatchProcessing(false)
    }
  }

  // Helper to extract max score for a query from sfx_tags
  const getSfxScore = (file, query) => {
    if (!file.sfx_tags || !query) return 0;
    const tags = file.sfx_tags.split(', ');
    let maxScore = 0;
    tags.forEach(tagStr => {
      // Format: "label (0.84)"
      const match = tagStr.match(/^(.*)\s\((\d+\.\d+)\)$/);
      if (match) {
        const tagName = match[1];
        const score = parseFloat(match[2]);
        if (tagName.toLowerCase().includes(query.toLowerCase())) {
          if (score > maxScore) maxScore = score;
        }
      }
    });
    return maxScore;
  }

  const filteredFiles = files.filter(file => {
    // Tab filter
    if (activeTab !== 'all' && file.category !== activeTab) return false;

    // Search filter
    const lowerQuery = searchQuery.toLowerCase()
    const nameMatch = file.name.toLowerCase().includes(lowerQuery)
    const transcriptionMatch = file.transcription && file.transcription.toLowerCase().includes(lowerQuery)
    const sfxMatch = file.sfx_tags && file.sfx_tags.toLowerCase().includes(lowerQuery)
    return nameMatch || transcriptionMatch || sfxMatch
  }).sort((a, b) => {
    // Only sort by score if we are in SFX tab and have a search query
    if (activeTab === 'sfx' && searchQuery) {
      const scoreA = getSfxScore(a, searchQuery);
      const scoreB = getSfxScore(b, searchQuery);
      // If both have 0 score (matched by name, not tag), fallback to name sort? 
      // Or just keep them together.
      // Sort by score
      return sortOrder === 'asc' ? scoreA - scoreB : scoreB - scoreA;
    }
    return 0; // No sort otherwise (or keep default order)
  })

  return (
    <div className="App">
      <div className="main-container">
        <h1>Audio Asset Searcher</h1>

        {/* Tabs */}
        <div className="controls">
          <button
            onClick={() => setActiveTab("voice")}
            style={{
              background: activeTab === 'voice' ? '#646cff' : '#444',
              color: 'white',
            }}
          >
            Voice Assets
          </button>
          <button
            onClick={() => setActiveTab("sfx")}
            style={{
              background: activeTab === 'sfx' ? '#646cff' : '#444',
              color: 'white',
            }}
          >
            SFX Assets
          </button>
        </div>

        <div className="controls">
          <input
            type="text"
            placeholder="Search files..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />

          {activeTab === 'sfx' && searchQuery && (
            <button
              onClick={() => setSortOrder(prev => prev === 'desc' ? 'asc' : 'desc')}
              style={{ background: '#555', color: 'white' }}
              title="Sort by Confidence"
            >
              {sortOrder === 'desc' ? "Confidence ⬇" : "Confidence ⬆"}
            </button>
          )}

          <button
            onClick={handleBatchProcess}
            disabled={isBatchProcessing}
            style={{ backgroundColor: '#28a745', color: 'white' }}
          >
            {isBatchProcessing ? "Processing..." : (activeTab === 'voice' ? "Transcribe All Voices" : "Analyze All SFX")}
          </button>
        </div>

        <div className="content-area">
          <div className="list-section">
            <AudioList files={filteredFiles} onSelect={setSelectedFile} />
          </div>
          <div className="player-section">
            <AudioPlayer file={selectedFile} />
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
