import React, { useState } from "react";
import "./App.css";

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!input && !file) return;

    setLoading(true);

    // Show user message immediately
    setMessages((prev) => [
      ...prev,
      { sender: "user", text: input, file: file ? file.name : null },
    ]);

    try {
      let response;

      // If file exists → ingest endpoint
      if (file) {
        const formData = new FormData();
        formData.append("file", file);

        response = await fetch("http://localhost:8000/ingest", {
          method: "POST",
          body: formData,
        });

        const res = await response.json();

        setMessages((prev) => [
          ...prev,
          { sender: "bot", text: `📄 Document stored: ${file.name}` },
        ]);
      } 
      // Otherwise → chat endpoint
      else {
        response = await fetch("http://localhost:8000/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query: input }),
        });

        const res = await response.json();

        setMessages((prev) => [
          ...prev,
          { sender: "bot", text: res.answer },
        ]);
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: "❌ Error communicating with backend" },
      ]);
    }

    setInput("");
    setFile(null);
    setLoading(false);
  };

  return (
    <div className="chat-wrapper">
      <div className="chat-header">Modern Chat</div>

      <div className="messages">
        {messages.map((msg, i) => (
          <div
            className={`bubble ${msg.sender === "user" ? "right" : "left"}`}
            key={i}
          >
            {msg.text && <p>{msg.text}</p>}
            {msg.file && <span className="file-tag">📎 {msg.file}</span>}
          </div>
        ))}

        {loading && <div className="loading">Thinking...</div>}
      </div>

      <div className="input-box">
        <label className="upload-btn">
          📁
          <input
            type="file"
            className="file-input"
            onChange={(e) => setFile(e.target.files[0])}
          />
        </label>

        <input
          className="text-input"
          placeholder="Send a message..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />

        <button className="send-btn" onClick={sendMessage}>
          ➤
        </button>
      </div>
    </div>
  );
}
