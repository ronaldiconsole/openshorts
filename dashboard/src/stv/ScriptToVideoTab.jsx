import React, { useState, useEffect, useRef } from 'react';
import { Play, Loader2, Sparkles } from 'lucide-react';
import ScriptEditor from './ScriptEditor';
import VoiceSelector from './VoiceSelector';
import AspectRatioSelector from './AspectRatioSelector';
import VideoPreview from './VideoPreview';
import { createVideo, getStatus } from './api';

const DEFAULT_SCENE = {
  text: '',
  image_source: 'ai_generate',
  image_prompt: '',
  image_style: 'realistic',
  image_url: '',
  image_file_id: '',
  duration: 5,
};

const ScriptToVideoTab = ({ config }) => {
  const geminiKey = config?.geminiKey || '';

  const [title, setTitle] = useState('');
  const [scenes, setScenes] = useState([{ ...DEFAULT_SCENE }]);
  const [voiceProvider, setVoiceProvider] = useState('elevenlabs');
  const [voiceId, setVoiceId] = useState('');
  const [aspectRatio, setAspectRatio] = useState('9:16');
  const [subtitleStyle, setSubtitleStyle] = useState('default');

  const [jobId, setJobId] = useState(null);
  const [jobStatus, setJobStatus] = useState(null);
  const [generating, setGenerating] = useState(false);

  const pollRef = useRef(null);

  // Poll job status
  useEffect(() => {
    if (!jobId || !generating) return;

    const poll = async () => {
      try {
        const status = await getStatus(jobId);
        setJobStatus(status);

        if (status.status === 'completed' || status.status === 'failed') {
          setGenerating(false);
          if (pollRef.current) clearInterval(pollRef.current);
        }
      } catch (e) {
        console.error('Poll error:', e);
      }
    };

    pollRef.current = setInterval(poll, 2000);
    poll(); // Immediate first poll

    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, [jobId, generating]);

  const handleAddScene = () => {
    setScenes([...scenes, { ...DEFAULT_SCENE }]);
  };

  const handleSceneUpdate = (index, updatedScene) => {
    const newScenes = [...scenes];
    newScenes[index] = updatedScene;
    setScenes(newScenes);
  };

  const handleSceneDelete = (index) => {
    setScenes(scenes.filter((_, i) => i !== index));
  };

  const handleGenerate = async () => {
    // Validate
    const validScenes = scenes.filter((s) => s.text.trim());
    if (validScenes.length === 0) {
      alert('Tambahkan minimal 1 scene dengan teks');
      return;
    }

    setGenerating(true);
    setJobStatus({ status: 'processing', progress: 0, current_step: 'Starting...' });

    try {
      const data = {
        title: title || 'Untitled Video',
        scenes: validScenes.map((s) => ({
          text: s.text,
          image_source: s.image_source,
          image_prompt: s.image_prompt || null,
          image_style: s.image_style || 'realistic',
          image_url: s.image_url || null,
          image_file_id: s.image_file_id || null,
          duration: s.duration,
        })),
        voice_provider: voiceProvider,
        voice_id: voiceId,
        aspect_ratio: aspectRatio,
        subtitle_style: subtitleStyle,
      };

      const result = await createVideo(data, geminiKey);
      setJobId(result.job_id);
    } catch (e) {
      setGenerating(false);
      setJobStatus({ status: 'failed', current_step: e.message });
    }
  };

  const result = jobStatus?.result;

  return (
    <div className="max-w-4xl mx-auto space-y-6 p-4">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-purple-500/20 flex items-center justify-center">
          <Sparkles size={20} className="text-purple-400" />
        </div>
        <div>
          <h2 className="text-lg font-semibold text-white">Script to Video</h2>
          <p className="text-xs text-zinc-400">Buat video short dari script dengan AI</p>
        </div>
      </div>

      {/* Settings Row */}
      <div className="flex flex-wrap items-center gap-4 p-3 bg-white/5 rounded-xl border border-white/10">
        <AspectRatioSelector value={aspectRatio} onChange={setAspectRatio} />
        <div className="w-px h-6 bg-white/10" />
        <VoiceSelector
          voiceProvider={voiceProvider}
          voiceId={voiceId}
          onProviderChange={setVoiceProvider}
          onVoiceChange={setVoiceId}
          geminiKey={geminiKey}
        />
        <div className="w-px h-6 bg-white/10" />
        <div className="flex items-center gap-2">
          <span className="text-xs text-zinc-400">Subtitle:</span>
          <select
            value={subtitleStyle}
            onChange={(e) => setSubtitleStyle(e.target.value)}
            className="bg-white/5 border border-white/10 rounded-lg px-2 py-1.5 text-xs text-white focus:outline-none"
          >
            <option value="default">Default</option>
            <option value="bold">Bold</option>
            <option value="minimal">Minimal</option>
          </select>
        </div>
      </div>

      {/* Script Editor */}
      <ScriptEditor
        title={title}
        scenes={scenes}
        onTitleChange={setTitle}
        onSceneUpdate={handleSceneUpdate}
        onSceneDelete={handleSceneDelete}
        onAddScene={handleAddScene}
        geminiKey={geminiKey}
      />

      {/* Generate Button */}
      <button
        onClick={handleGenerate}
        disabled={generating || scenes.filter((s) => s.text.trim()).length === 0}
        className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-purple-500 to-blue-500 text-white rounded-xl text-sm font-semibold hover:from-purple-600 hover:to-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
      >
        {generating ? (
          <>
            <Loader2 size={16} className="animate-spin" />
            Generating Video...
          </>
        ) : (
          <>
            <Play size={16} />
            Generate Video
          </>
        )}
      </button>

      {/* Video Preview */}
      {(jobStatus || result) && (
        <div className="p-4 bg-white/5 rounded-xl border border-white/10">
          <VideoPreview jobStatus={jobStatus} result={result} />
        </div>
      )}
    </div>
  );
};

export default ScriptToVideoTab;
