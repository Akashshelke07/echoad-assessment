import React, { useEffect, useState } from 'react';

interface AdRequest {
  ad_id: string;
  timestamp: string;
  site_category: string;
  device_type: string;
  user_region: string;
  user_age: number;
  bid_price: number;
  ad_position: string;
  predicted_ctr: number;
}

const WS_URL = 'ws://localhost:8000/ws';
const MAX_ROWS = 200;

const Dashboard = () => {
  const [logs, setLogs] = useState<AdRequest[]>([]);
  const [status, setStatus] = useState<'Connecting' | 'Connected' | 'Disconnected'>('Connecting');

  useEffect(() => {
    let ws: WebSocket;
    let reconnectTimeout: ReturnType<typeof setTimeout>;

    const connect = () => {
      ws = new WebSocket(WS_URL);
      ws.onopen = () => setStatus('Connected');
      ws.onmessage = (event) => {
        try {
          const data: AdRequest = JSON.parse(event.data);
          setLogs((prev) => [data, ...prev].slice(0, MAX_ROWS));
        } catch (e) {
          console.error('Failed to parse message', e);
        }
      };
      ws.onclose = () => {
        setStatus('Disconnected');
        reconnectTimeout = setTimeout(connect, 2000);
      };
      ws.onerror = () => ws.close();
    };

    connect();
    return () => {
      clearTimeout(reconnectTimeout);
      ws?.close();
    };
  }, []);

  const highValueCount = logs.filter(l => l.predicted_ctr > 0.70).length;

  const getRowStyle = (ctr: number) => {
    if (ctr > 0.70) return { backgroundColor: '#0f2d1f' };
    if (ctr < 0.30) return { backgroundColor: '#2d0f0f' };
    return { backgroundColor: '#1a1a2e' };
  };

  const getCtrStyle = (ctr: number) => {
    if (ctr > 0.70) return { color: '#00ff88', fontWeight: 700 };
    if (ctr < 0.30) return { color: '#ff4444', fontWeight: 700 };
    return { color: '#aaaaaa', fontWeight: 700 };
  };

  const getCtrLabel = (ctr: number) => {
    if (ctr > 0.70) return 'High Value';
    if (ctr < 0.30) return 'Low Value';
    return 'Average';
  };

  return (
    <div style={{ backgroundColor: '#0d0d1a', minHeight: '100vh', padding: '24px', fontFamily: 'monospace' }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
        <h1 style={{ color: '#00cfff', fontSize: '22px', fontWeight: 700, letterSpacing: '2px', margin: 0 }}>
          ECHO-AD DASHBOARD
        </h1>
        <div style={{ display: 'flex', gap: '12px' }}>
          <span style={{ display: 'flex', alignItems: 'center', gap: '6px', backgroundColor: '#1a1a2e', border: '1px solid #333', borderRadius: '20px', padding: '4px 12px', fontSize: '11px', color: '#00ff88' }}>
            <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: status === 'Connected' ? '#00ff88' : '#ff4444', display: 'inline-block' }}></span>
            LIVE STREAMING
          </span>
          <span style={{ display: 'flex', alignItems: 'center', gap: '6px', backgroundColor: '#1a1a2e', border: '1px solid #333', borderRadius: '20px', padding: '4px 12px', fontSize: '11px', color: '#00cfff' }}>
            <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#00cfff', display: 'inline-block' }}></span>
            PIPELINE ACTIVE
          </span>
        </div>
      </div>

      {/* Stat Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '24px' }}>
        <div style={{ backgroundColor: '#1a1a2e', border: '1px solid #2a2a4a', borderRadius: '8px', padding: '20px', textAlign: 'center' }}>
          <div style={{ color: '#666', fontSize: '11px', letterSpacing: '1px', marginBottom: '8px' }}>TOTAL ADS PROCESSED</div>
          <div style={{ color: '#ffffff', fontSize: '36px', fontWeight: 700 }}>{logs.length.toLocaleString()}</div>
        </div>
        <div style={{ backgroundColor: '#1a1a2e', border: '1px solid #2a2a4a', borderRadius: '8px', padding: '20px', textAlign: 'center' }}>
          <div style={{ color: '#666', fontSize: '11px', letterSpacing: '1px', marginBottom: '8px' }}>HIGH VALUE ADS (&gt;0.70)</div>
          <div style={{ color: '#00ff88', fontSize: '36px', fontWeight: 700 }}>{highValueCount}</div>
        </div>
      </div>

      {/* Table */}
      <div style={{ backgroundColor: '#1a1a2e', border: '1px solid #2a2a4a', borderRadius: '8px', overflow: 'hidden' }}>
        <div style={{ padding: '14px 20px', borderBottom: '1px solid #2a2a4a', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ width: '10px', height: '10px', borderRadius: '50%', backgroundColor: '#ff4444', display: 'inline-block' }}></span>
          <span style={{ color: '#ffffff', fontSize: '13px', fontWeight: 600, letterSpacing: '1px' }}>LIVE AD AUCTION FEED</span>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ backgroundColor: '#12122a' }}>
                {['TIMESTAMP', 'AD ID', 'CATEGORY', 'DEVICE', 'AGE', 'BID', 'POSITION', 'PREDICTION SCORE'].map(h => (
                  <th key={h} style={{ padding: '10px 16px', textAlign: 'left', fontSize: '10px', color: '#666', letterSpacing: '1px', fontWeight: 600, borderBottom: '1px solid #2a2a4a' }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {logs.length === 0 ? (
                <tr>
                  <td colSpan={8} style={{ padding: '40px', textAlign: 'center', color: '#555', fontSize: '13px' }}>
                    Waiting for live stream...
                  </td>
                </tr>
              ) : (
                logs.map((log) => (
                  <tr key={log.ad_id} style={{ ...getRowStyle(log.predicted_ctr), borderBottom: '1px solid #22223a', transition: 'background 0.2s' }}>
                    <td style={{ padding: '12px 16px', fontSize: '12px', color: '#888' }}>
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </td>
                    <td style={{ padding: '12px 16px', fontSize: '12px', color: '#ccc', fontFamily: 'monospace' }}>
                      #{log.ad_id.substring(0, 6).toUpperCase()}
                    </td>
                    <td style={{ padding: '12px 16px', fontSize: '12px', color: '#ccc', textTransform: 'capitalize' }}>
                      {log.site_category}
                    </td>
                    <td style={{ padding: '12px 16px', fontSize: '12px', color: '#ccc', textTransform: 'capitalize' }}>
                      {log.device_type}
                    </td>
                    <td style={{ padding: '12px 16px', fontSize: '12px', color: '#ccc' }}>
                      {log.user_age}
                    </td>
                    <td style={{ padding: '12px 16px', fontSize: '12px', color: '#ccc' }}>
                      ${log.bid_price.toFixed(2)}
                    </td>
                    <td style={{ padding: '12px 16px', fontSize: '12px', color: '#ccc', textTransform: 'capitalize' }}>
                      {log.ad_position}
                    </td>
                    <td style={{ padding: '12px 16px', fontSize: '13px' }}>
                      <span style={getCtrStyle(log.predicted_ctr)}>
                        {(log.predicted_ctr * 100).toFixed(2)}% ({getCtrLabel(log.predicted_ctr)})
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;