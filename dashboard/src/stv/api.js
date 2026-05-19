import { getApiUrl } from '../config';

const STV_BASE = '/stv';

const buildHeaders = (config = {}) => ({
  'Content-Type': 'application/json',
  'X-Gemini-Key': config.geminiKey || '',
  'X-Openai-Key': config.openaiKey || '',
  'X-Openai-Base-Url': config.openaiBaseUrl || 'https://api.openai.com/v1',
  'X-Elevenlabs-Key': config.elevenLabsKey || '',
  'X-Elevenlabs-Base-Url': config.elevenLabsBaseUrl || 'https://api.elevenlabs.io',
  'X-Unsplash-Key': config.unsplashKey || '',
  'X-Unsplash-Base-Url': config.unsplashBaseUrl || 'https://api.unsplash.com',
  'X-Pexels-Key': config.pexelsKey || '',
  'X-Pexels-Base-Url': config.pexelsBaseUrl || 'https://api.pexels.com',
});

export const createVideo = async (data, config) => {
  const res = await fetch(getApiUrl(`${STV_BASE}/create`), {
    method: 'POST',
    headers: buildHeaders(config),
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

export const generateImage = async (prompt, style, aspectRatio, config) => {
  const res = await fetch(getApiUrl(`${STV_BASE}/generate-image`), {
    method: 'POST',
    headers: buildHeaders(config),
    body: JSON.stringify({ prompt, style, aspect_ratio: aspectRatio }),
  });
  if (!res.ok) throw new Error(`Image gen failed: ${res.status}`);
  return res.json();
};

export const searchStock = async (query, provider = 'unsplash', config = {}) => {
  const res = await fetch(
    getApiUrl(`${STV_BASE}/stock-search?q=${encodeURIComponent(query)}&provider=${provider}`),
    { headers: buildHeaders(config) }
  );
  if (!res.ok) throw new Error(`Stock search failed: ${res.status}`);
  return res.json();
};

export const listVoices = async (provider = 'elevenlabs', config = {}) => {
  const res = await fetch(
    getApiUrl(`${STV_BASE}/voices?provider=${provider}`),
    { headers: buildHeaders(config) }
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
