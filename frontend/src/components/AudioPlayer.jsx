import React, { useEffect, useRef } from 'react';

function AudioPlayer({ file }) {
    const audioRef = useRef(null);

    const [transcription, setTranscription] = React.useState("");
    const [isTranscribing, setIsTranscribing] = React.useState(false);
    const [sfxTags, setSfxTags] = React.useState("");
    const [isAnalyzing, setIsAnalyzing] = React.useState(false);

    useEffect(() => {
        setTranscription(""); // Reset on file change
        setSfxTags("");
        if (file) {
            setTranscription(file.transcription || "");
            setSfxTags(file.sfx_tags || "");
        }

        if (audioRef.current) {
            audioRef.current.load();
            audioRef.current.play().catch(e => console.log("Auto-play prevented:", e));
        }
    }, [file]);

    const handleTranscribe = async () => {
        if (!file) return;
        setIsTranscribing(true);
        try {
            const res = await fetch(`http://localhost:8000/transcribe?path=${encodeURIComponent(file.path)}`, {
                method: 'POST'
            });
            const data = await res.json();
            console.log("Received transcription data:", data);
            setTranscription(data.text || "(No text returned)");
        } catch (err) {
            console.error("Transcription error:", err);
            setTranscription("Error during transcription.");
        } finally {
            setIsTranscribing(false);
        }
    };

    const handleAnalyzeSfx = async () => {
        if (!file) return;
        setIsAnalyzing(true);
        try {
            const res = await fetch(`http://localhost:8000/analyze_sfx?path=${encodeURIComponent(file.path)}`, {
                method: 'POST'
            });
            const data = await res.json();
            console.log("Received SFX data:", data);
            setSfxTags(data.tags || "(No tags returned)");
        } catch (err) {
            console.error("SFX Analysis error:", err);
            setSfxTags("Error during analysis.");
        } finally {
            setIsAnalyzing(false);
        }
    };

    if (!file) {
        return <div className="audio-player">Select a file to play</div>;
    }

    // Construct the URL. In a real app, use a proper URL builder.
    // We need to encode the path parameter.
    const audioUrl = `http://localhost:8000/audio?path=${encodeURIComponent(file.path)}`;

    return (
        <div className="audio-player" style={{ padding: '20px', background: '#f0f0f0', marginTop: '20px' }}>
            <h3>Now Playing: {file.name}</h3>
            <audio ref={audioRef} controls>
                <source src={audioUrl} />
                Your browser does not support the audio element.
            </audio>
            <div style={{ marginTop: '10px', display: 'flex', gap: '10px' }}>
                {file.category === 'voice' && (
                    <button onClick={handleTranscribe} disabled={isTranscribing}>
                        {isTranscribing ? "Transcribing..." : "Transcribe (Voice)"}
                    </button>
                )}
                {file.category === 'sfx' && (
                    <button onClick={handleAnalyzeSfx} disabled={isAnalyzing}>
                        {isAnalyzing ? "Analyzing..." : "Analyze SFX"}
                    </button>
                )}
            </div>
            {transcription && (
                <div style={{ marginTop: '10px', padding: '10px', background: 'white', border: '1px solid #ccc', color: 'black' }}>
                    <strong>Transcription:</strong>
                    <p>{transcription}</p>
                </div>
            )}
            {sfxTags && (
                <div style={{ marginTop: '10px', padding: '10px', background: '#e6f7ff', border: '1px solid #91d5ff', color: 'black' }}>
                    <strong>SFX Tags (AI):</strong>
                    <p>{sfxTags}</p>
                </div>
            )}
        </div>
    );
}

export default AudioPlayer;
