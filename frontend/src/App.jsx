import React, {useEffect, useState, useRef} from 'react';

function App(){
  const [feed, setFeed] = useState([]);
  const [rate, setRate] = useState(0);
  const [anomaly, setAnomaly] = useState(false);
  const wsRef = useRef(null);

  useEffect(()=>{
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const host = (process.env.REACT_APP_BACKEND ?? 'localhost:8000');
    const wsUrl = `${protocol}://${host}/ws`;
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;
    ws.onmessage = (ev)=>{
      const msg = JSON.parse(ev.data);
      if(msg.type === 'new_post'){
        setFeed(prev => [msg.post, ...prev].slice(0,100));
        setRate(msg.rate_per_min);
        setAnomaly(msg.anomaly);
      }
    }
    return ()=> ws.close();
  },[]);

  const postSample = async () => {
    const sample = {
      platform: 'twitter',
      author: '@demo',
      text: 'The app update broke notifications — so frustrated!',
    };
    await fetch((process.env.REACT_APP_BACKEND ? `http://${process.env.REACT_APP_BACKEND}` : 'http://localhost:8000') + '/ingest',{
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify(sample),
    });
  }

  return (
    <div style={{padding:20,fontFamily:'Inter, sans-serif'}}>
      <h1>BrandPulse — Live Dashboard</h1>
      <button onClick={postSample}>Send sample negative post</button>
      <div>Rate: {rate.toFixed(2)} {anomaly && <span style={{color:'red'}}>⚠️ Anomaly</span>}</div>
      <div>
        {feed.map((p,i)=> (
          <div key={i}>
            <b>{p.platform}</b> — {p.author} — <i>{p.sentiment} ({p.score.toFixed(2)})</i>
            <div>{p.text}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
