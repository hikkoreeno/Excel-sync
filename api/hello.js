export default function handler(req, res) {
  // CORS ヘッダーを設定
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  
  // OPTIONSリクエストの処理
  if (req.method === 'OPTIONS') {
    res.status(200).end();
    return;
  }
  
  // レスポンスを返す
  res.status(200).json({
    success: true,
    message: 'Hello from Vercel JavaScript function!',
    timestamp: new Date().toISOString(),
    url: req.url,
    method: req.method
  });
}