const express = require('express');
const path = require('path');
const app = express();
const apiKey = process.env.OPENWEATHER_API_KEY;

app.use(express.static(path.join(__dirname, 'public')));
app.use('/lib', express.static(path.join(__dirname, '../node_modules/jquery/dist')));

app.get('/api/weather', async (req, res) => {
  const city = req.query.city;
  if (!city) {
    return res.status(400).json({ error: 'City is required' });
  }
  try {
    const url = 'https://api.openweathermap.org/data/2.5/weather?q=' + encodeURIComponent(city) + '&units=metric&appid=' + apiKey;
    const response = await fetch(url);
    const data = await response.json();
    if (!response.ok) {
      return res.status(response.status).json({ error: data.message });
    }
    res.json({ city: data.name, temp: data.main.temp, description: data.weather[0].description });
  } catch (err) {
    res.status(500).json({ error: 'Could not reach the weather service' });
  }
});

app.listen(3003, () => console.log('Problem 3 running on http://localhost:3003'));
