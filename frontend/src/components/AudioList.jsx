import React from 'react';

function AudioList({ files, onSelect }) {
    return (
        <div className="audio-list">
            <h2>Audio Files</h2>
            {files.length === 0 ? (
                <p>No files found.</p>
            ) : (
                <ul style={{ listStyle: 'none', padding: 0 }}>
                    {files.map((file, index) => (
                        <li
                            key={index}
                            onClick={() => onSelect(file)}
                            style={{
                                padding: '10px',
                                borderBottom: '1px solid #eee',
                                cursor: 'pointer',
                                textAlign: 'left'
                            }}
                        >
                            <div style={{ fontWeight: 'bold' }}>{file.name}</div>
                            <div style={{ fontSize: '0.8em', color: '#888' }}>{file.folder}</div>
                        </li>
                    ))}
                </ul>
            )}
        </div>
    );
}

export default AudioList;
