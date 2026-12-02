// Weather lookup. Set OPENWEATHER_API_KEY to use the real OpenWeatherMap API.
// Without a key the server falls back to sample data so the app can still be demonstrated.
const express = require('express');
const path = require('path');
const app = express();
const API_KEY = process.env.OPENWEATHER_API_KEY;

const sample = {
  london:   { temp: 12.4, description: 'light rain' },
  karachi:  { temp: 31.0, description: 'clear sky' },
  'new york': { temp: 8.7, description: 'overcast clouds' },
  tokyo:    { temp: 15.2, description: 'few clouds' }
};

app.use(express.static(path.join(__dirname, 'public')));
app.get('/jquery.js', (req, res) =>
  res.sendFile(path.join(__dirname, '..', 'node_modules/jquery/dist/jquery.min.js')));

app.get('/api/weather', async (req, res) => {
  const city = (req.query.city || '').trim();
  if (!city) return res.status(400).json({ error: 'City is required' });

  if (!API_KEY) {
    const s = sample[city.toLowerCase()];
    if (!s) return res.status(404).json({ error: 'City not found (sample mode)' });
    return res.json({ city, temp: s.temp, description: s.description, source: 'sample data' });
  }
  try {
    const url = 'https://api.openweathermap.org/data/2.5/weather?q=' +
      encodeURIComponent(city) + '&units=metric&appid=' + API_KEY;
    const r = await fetch(url);
    const d = await r.json();
    if (!r.ok) return res.status(r.status).json({ error: d.message || 'Lookup failed' });
    res.json({ city: d.name, temp: d.main.temp, description: d.weather[0].description, source: 'OpenWeatherMap' });
  } catch (e) {
    res.status(502).json({ error: 'Could not reach weather service' });
  }
});

app.listen(3003, () => console.log('Problem 3 running on http://localhost:3003'));
