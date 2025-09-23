// 最もシンプルなVercel関数
module.exports = (req, res) => {
  res.json({
    message: "Simple test function working!",
    time: new Date().toISOString()
  });
};