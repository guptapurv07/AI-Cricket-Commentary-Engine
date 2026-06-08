import React, { useState } from 'react';

export default function App() {
  const [file, setFile] = useState(null);
  const [persona, setPersona] = useState('Harsha Bhogle');
  const [isStreaming, setIsStreaming] = useState(false);
  const [matchState, setMatchState] = useState({
    score: '0/0',
    over: '0.0',
    batsman: '-',
    bowler: '-',
    lastEvent: '-'
  });
  const [commentaryFeed, setCommentaryFeed] = useState([]);

  const handleFileChange = (e) => {
    if (e.target.files[0]) setFile(e.target.files[0]);
  };

  const startMatchStream = async (e) => {
    e.preventDefault();
    if (!file) return alert("Please upload the sample_match.json file first!");

    setIsStreaming(true);
    setCommentaryFeed([]); // Clear previous feed

    const formData = new FormData();
    formData.append('file', file);
    formData.append('persona', persona);

    try {
      const response = await fetch('http://localhost:8000/stream_match', {
        method: 'POST',
        body: formData,
      });

      if (!response.body) throw new Error("No readable stream response from backend.");
      
      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let partialChunk = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        // Decode the binary data chunk to a raw text string
        const textChunk = decoder.decode(value, { stream: true });
        const combinedText = partialChunk + textChunk;
        
        // SSE streams are separated by double newlines (\n\n)
        const lines = combinedText.split('\n\n');
        partialChunk = lines.pop() || ''; // Keep any incomplete lines for the next pass

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const rawJson = line.replace('data: ', '').trim();
            if (!rawJson) continue;

            try {
              const data = JSON.parse(rawJson);
              
              // Update the live numeric scoreboard
              setMatchState({
                score: `${data.current_score}/${data.wickets_down}`,
                over: data.over_ball,
                batsman: data.batter,
                bowler: data.bowler,
                lastEvent: data.is_wicket ? "WICKET!" : `${data.runs} Run(s)`
              });

              // Add the new live commentary to the top of the feed
              setCommentaryFeed((prev) => [data, ...prev]);
            } catch (err) {
              console.error("Failed to parse stream event:", err);
            }
          }
        }
      }
    } catch (error) {
      console.error("Stream error:", error);
      alert("Lost connection to the backend AI brain.");
    } finally {
      setIsStreaming(false);
    }
  };

  return (
    <div style={{ padding: '30px', fontFamily: 'system-ui, sans-serif', maxWidth: '800px', margin: '0 auto', color: '#333' }}>
      <header style={{ borderBottom: '2px solid #eee', paddingBottom: '10px', marginBottom: '20px' }}>
        <h1 style={{ margin: 0, color: '#1a73e8' }}>🎙️ AI Cricket Commentary Live</h1>
        <p style={{ margin: '5px 0 0 0', color: '#666' }}>Powered by fine-tuned T5 Sequence Generation</p>
      </header>

      {/* Control Panel */}
      <section style={{ backgroundColor: '#f8f9fa', padding: '20px', borderRadius: '8px', marginBottom: '25px' }}>
        <form onSubmit={startMatchStream} style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
          <div>
            <label style={{ display: 'block', fontWeight: 'bold', marginBottom: '5px' }}>1. Upload Match Data (.json):</label>
            <input type="file" accept=".json" onChange={handleFileChange} disabled={isStreaming} />
          </div>
          
          <div>
            <label style={{ display: 'block', fontWeight: 'bold', marginBottom: '5px' }}>2. Select Commentator Persona:</label>
            <select value={persona} onChange={(e) => setPersona(e.target.value)} disabled={isStreaming} style={{ padding: '8px', width: '250px', borderRadius: '4px' }}>
              <option value="Harsha Bhogle">Harsha Bhogle (Analytical & Elegant)</option>
              <option value="Ravi Shastri">Ravi Shastri (High Energy Tracer Bullet)</option>
            </select>
          </div>

          <button type="submit" disabled={isStreaming} style={{ backgroundColor: isStreaming ? '#ccc' : '#1a73e8', color: '#fff', border: 'none', padding: '12px', borderRadius: '6px', cursor: isStreaming ? 'not-allowed' : 'pointer', fontWeight: 'bold', fontSize: '16px' }}>
            {isStreaming ? '⚡ BROADCASTING LIVE MATCH...' : '▶️ START LIVE STREAM'}
          </button>
        </form>
      </section>

      {/* Live Scoreboard */}
      <section style={{ border: '2px solid #1a73e8', borderRadius: '8px', padding: '20px', marginBottom: '25px', backgroundColor: '#fff' }}>
        <h2 style={{ margin: '0 0 15px 0', fontSize: '18px', color: '#1a73e8' }}>🏟️ LIVE TICKER</h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '15px', textAlign: 'center' }}>
          <div style={{ background: '#f1f3f4', padding: '10px', borderRadius: '6px' }}>
            <div style={{ fontSize: '12px', color: '#666' }}>SCORE</div>
            <div style={{ fontSize: '24px', fontWeight: 'bold' }}>{matchState.score}</div>
          </div>
          <div style={{ background: '#f1f3f4', padding: '10px', borderRadius: '6px' }}>
            <div style={{ fontSize: '12px', color: '#666' }}>OVER</div>
            <div style={{ fontSize: '24px', fontWeight: 'bold' }}>{matchState.over}</div>
          </div>
          <div style={{ background: '#f1f3f4', padding: '10px', borderRadius: '6px' }}>
            <div style={{ fontSize: '12px', color: '#666' }}>BATTER</div>
            <div style={{ fontSize: '16px', fontWeight: 'bold', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{matchState.batsman}</div>
          </div>
          <div style={{ background: '#f1f3f4', padding: '10px', borderRadius: '6px' }}>
            <div style={{ fontSize: '12px', color: '#666' }}>BOWLER</div>
            <div style={{ fontSize: '16px', fontWeight: 'bold', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{matchState.bowler}</div>
          </div>
        </div>
      </section>

      {/* Live Commentary Feed */}
      <section>
        <h3 style={{ borderBottom: '1px solid #ccc', paddingBottom: '5px' }}>🎤 COMMENTARY FEED</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginTop: '15px' }}>
          {commentaryFeed.length === 0 ? (
            <p style={{ color: '#999', fontStyle: 'italic' }}>Waiting for match to start...</p>
          ) : (
            commentaryFeed.map((ball, index) => (
              <div key={index} style={{ padding: '12px', borderRadius: '6px', borderLeft: ball.is_wicket ? '5px solid #d93025' : ball.runs >= 4 ? '5px solid #188038' : '5px solid #bdc1c6', backgroundColor: ball.is_wicket ? '#fce8e6' : ball.runs >= 4 ? '#e6f4ea' : '#f8f9fa' }}>
                <strong style={{ color: '#5f6368' }}>[{ball.over_ball}]</strong> <span style={{ fontWeight: '600' }}>{ball.bowler} to {ball.batter}:</span>
                <p style={{ margin: '5px 0 0 0', fontSize: '16px', lineHeight: '1.4' }}>{ball.commentary}</p>
              </div>
            ))
          )}
        </div>
      </section>
    </div>
  );
}