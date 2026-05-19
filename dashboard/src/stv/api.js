import { getApiUrl } from '../config';

const STV_BASE = '/stv';

const headers = (geminiKey, extra = {}) => ({
  'Content-Type': 'application/json',
  'X-Gemini-Key': geminiKey || '',
  ...extra,
});

export const createVideo = async (data, geminiKey) => {
  const res = await fetch(getApiUrl(`${STV_BASE}/create`), {
    method: 'POST',
    headers: headers(geminiKey),
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(`Create failed: ${res.status}`);
  return res.json();
};

export const getStatus = async (jobId) => {
  const res = await fetch(getApiUrl(`${STV_BASE}/status/${jobId}`));
  if (!res.ok) throw new Error(`Status failed: ${res.status}`);
  return res.json();
};

export const generateImage = async (prompt, style, aspectRatio, geminiKey) => {
  const res = await fetch(getApiUrl(`${STV_BASE}/generate-image`), {
    method: 'POST',
    headers: headers(geminiKey),
    body: JSON.stringify({ prompt, style, aspect_ratio: aspectRatio }),
  });
  if (!res.ok) throw new Error(`Image gen failed: ${res.status}`);
  return res.json();
};

export const searchStock = async (query, provider = 'unsplash', geminiKey = '') => {
  const res = await fetch(
    getApiUrl(`${STV_BASE}/stock-search?q=${encodeURIComponent(query)}&provider=${provider}`),
    { headers: headers(geminiKey) }
  );
  if (!res.ok) throw new Error(`Stock search failed: ${res.status}`);
  return res.json();
};

export const listVoices = async (provider = 'elevenlabs', geminiKey = '') => {
  const res = await fetch(
    getApiUrl(`${STV_BASE}/voices?provider=${provider}`),
    { headers: headers(geminiKey) }
  );
  if (!res.ok) throw new Error(`Voices failed: ${res.status}`);
  return res.json();
};

export const uploadImage = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(getApiUrl(`${STV_BASE}/upload-image`), {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) throw new Error(`Upload failed: ${res.status}`);
  return res.json();
};
