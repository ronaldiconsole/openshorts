import React, { useState, useEffect } from 'react';
import { Volume2, Loader2 } from 'lucide-react';
import { listVoices } from './api';

const VoiceSelector = ({ voiceProvider, voiceId, onProviderChange, onVoiceChange, geminiKey }) => {
  const [voices, setVoices] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadVoices();
  }, [voiceProvider]);

  const loadVoices = async () => {
    setLoading(true);
    try {
      const result = await listVoices(voiceProvider, geminiKey);
      setVoices(result.voices || []);
      if (!voiceId && result.voices?.length > 0) {
        onVoiceChange(result.voices[0].id);
      }
    } catch (e) {
      console.error('Failed to load voices:', e);
      setVoices([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-2">
        <Volume2 size={14} className="text-zinc-400" />
        <span className="text-xs text-zinc-400">Voice:</span>
      </div>
      <div className="flex gap-2">
        <select
          value={voiceProvider}
          onChange={(e) => onProviderChange(e.target.value)}
          className="bg-white/5 border border-white/10 rounded-lg px-2 py-1.5 text-sm text-white focus:outline-none"
        >
          <option value="elevenlabs">ElevenLabs</option>
          <option value="openai">OpenAI TTS</option>
        </select>
        <select
          value={voiceId}
          onChange={(e) => onVoiceChange(e.target.value)}
          disabled={loading}
          className="flex-1 bg-white/5 border border-white/10 rounded-lg px-2 py-1.5 text-sm text-white focus:outline-none disabled:opacity-50"
        >
          {loading ? (
            <option>Loading...</option>
          ) : (
            voices.map((v) => (
              <option key={v.id} value={v.id}>{v.name}</option>
            ))
          )}
        </select>
        {loading && <Loader2 size={14} className="animate-spin text-zinc-400" />}
      </div>
    </div>
  );
};

export default VoiceSelector;
