export default function handler(req, res) {
  if (req.url === '/health') {
    res.status(200).json({
      status: 'ok',
      message: 'JavaScript function is working!',
      timestamp: new Date().toISOString()
    });
  } else {
    res.status(200).json({
      message: 'Hello from Vercel JavaScript function!',
      url: req.url,
      method: req.method
    });
  }
}