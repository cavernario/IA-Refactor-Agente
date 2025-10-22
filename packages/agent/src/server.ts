import express from 'express';
import fetch from 'node-fetch';
import { generateReport } from './tools/generateReport.js';

const app = express();
app.use(express.json());

const PARSER_URL = process.env.PARSER_URL;
if (!PARSER_URL) {
  console.warn('PARSER_URL no está definido. Configúralo en .env o variable de entorno.');
}

app.post('/ae/explain', async (req, res) => {
  try {
    const { repo_url } = req.body || {};
    if (!repo_url) return res.status(400).json({ error: 'repo_url requerido' });
    const r = await fetch(`${PARSER_URL}/analyze`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ repo_url })
    });
    const analysis = await r.json();
    const report = await generateReport({ analysis, repo_url });
    res.json(report);
  } catch (e) {
    console.error(e);
    res.status(500).json({ error: 'internal_error', detail: String(e) });
  }
});

app.post('/ae/refactor/plan', async (req, res) => {
  try {
    const { repo_url } = req.body || {};
    if (!repo_url) return res.status(400).json({ error: 'repo_url requerido' });
    const r = await fetch(`${PARSER_URL}/analyze`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ repo_url })
    });
    const analysis = await r.json();
    const report = await generateReport({ analysis, repo_url, mode: 'refactor' });
    res.json(report);
  } catch (e) {
    console.error(e);
    res.status(500).json({ error: 'internal_error', detail: String(e) });
  }
});

const port = process.env.PORT || 8080;
app.listen(port, () => console.log(`agent server listening on :${port}`));
