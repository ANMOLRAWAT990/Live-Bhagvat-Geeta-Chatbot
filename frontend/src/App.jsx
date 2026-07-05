import { useState, useRef, useEffect } from 'react';
import { Send, Sparkles } from 'lucide-react';
import './index.css';

function App() {
  const [messages, setMessages] = useState([
    {
      role: 'krishna',
      content: 'Welcome, dear seeker. What troubles your mind today? Speak freely, and let the timeless wisdom of the Bhagavad Gita guide you.',
      verses: []
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMsg = input.trim();
    setInput('');
    
    // Add user message to UI
    const newMessages = [...messages, { role: 'user', content: userMsg }];
    setMessages(newMessages);
    setIsLoading(true);

    try {
      // Create empty model response that will be filled by stream
      setMessages(prev => [...prev, { role: 'krishna', content: '', verses: [] }]);

      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          messages: newMessages.map(m => ({ role: m.role, content: m.content }))
        })
      });

      if (!response.ok) throw new Error("Network response was not ok");

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split('\n\n');
        
        // Process all complete chunks
        for (let i = 0; i < parts.length - 1; i++) {
          const part = parts[i];
          if (part.trim()) {
            try {
              const data = JSON.parse(part);
              
              setMessages(prev => {
                const current = [...prev];
                const lastMsg = { ...current[current.length - 1] };
                
                if (data.type === 'verses') {
                  lastMsg.verses = data.data;
                } else if (data.type === 'chunk') {
                  // If content is undefined, make it empty string
                  lastMsg.content = (lastMsg.content || '') + data.data;
                }
                
                current[current.length - 1] = lastMsg;
                return current;
              });
            } catch(e) {
              console.error("Error parsing chunk", part, e);
            }
          }
        }
        // Keep the last incomplete part in the buffer
        buffer = parts[parts.length - 1];
      }
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => {
        const current = [...prev];
        const lastMsg = current[current.length - 1];
        lastMsg.content = "My apologies, my friend. Something clouded our connection. Please try again.";
        return current;
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend(e);
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <Sparkles className="gold-icon" style={{ color: 'var(--gold-primary)' }} size={28} />
        <h1 className="title divine-font">Shree Krishna</h1>
      </header>
      
      <div className="chat-container">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            <div className="bubble">
              {msg.role === 'krishna' ? (
                <div style={{ whiteSpace: 'pre-wrap' }}>{msg.content || (isLoading && idx === messages.length - 1 ? <div className="typing-indicator"><div className="dot"></div><div className="dot"></div><div className="dot"></div></div> : '')}</div>
              ) : (
                msg.content
              )}
            </div>
            
            {msg.role === 'krishna' && msg.verses && msg.verses.length > 0 && (
              <div className="reference-card">
                <h4>Guided by:</h4>
                {msg.verses.map((v, vIdx) => (
                  <div key={vIdx} style={{ marginBottom: '1rem' }}>
                    <div style={{ fontWeight: 'bold', color: 'var(--gold-primary)', marginBottom: '4px' }}>
                      Chapter {v.chapter}, Verse {v.verse}
                    </div>
                    <div className="shloka">{v.shloka}</div>
                    <div className="translation">{v.eng_meaning}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <div className="input-container">
        <form className="input-form" onSubmit={handleSend}>
          <textarea
            className="input-field"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask your doubts..."
            disabled={isLoading}
            rows={1}
          />
          <button 
            type="submit" 
            className="send-button"
            disabled={!input.trim() || isLoading}
          >
            <Send size={24} />
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
