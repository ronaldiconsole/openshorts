import React, { useState } from 'react';
import { Image, Search, Upload, Wand2, Loader2 } from 'lucide-react';
import { generateImage, searchStock, uploadImage } from './api';

const TABS = [
  { id: 'ai_generate', label: 'AI Generate', icon: Wand2 },
  { id: 'stock', label: 'Stock', icon: Search },
  { id: 'upload', label: 'Upload', icon: Upload },
];

const ImageSelector = ({ scene, index, onUpdate, geminiKey }) => {
  const [loading, setLoading] = useState(false);
  const [stockQuery, setStockQuery] = useState('');
  const [stockResults, setStockResults] = useState([]);
  const [error, setError] = useState('');

  const handleChange = (field, value) => {
    onUpdate(index, { ...scene, [field]: value });
  };

  const handleAIGenerate = async () => {
    if (!scene.image_prompt) return;
    setLoading(true);
    setError('');
    try {
      const result = await generateImage(scene.image_prompt, scene.image_style || 'realistic', '9:16', geminiKey);
      handleChange('image_url', result.url);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const handleStockSearch = async () => {
    if (!stockQuery) return;
    setLoading(true);
    setError('');
    try {
      const result = await searchStock(stockQuery, 'unsplash', geminiKey);
      setStockResults(result.images || []);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setError('');
    try {
      const result = await uploadImage(file);
      handleChange('image_file_id', result.file_id);
      handleChange('image_url', result.url);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-2">
      <div className="flex gap-1">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            onClick={() => handleChange('image_source', tab.id)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              scene.image_source === tab.id
                ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                : 'bg-white/5 text-zinc-400 border border-transparent hover:bg-white/10'
            }`}
          >
            <tab.icon size={12} />
            {tab.label}
          </button>
        ))}
      </div>

      {scene.image_source === 'ai_generate' && (
        <div className="space-y-2">
          <div className="flex gap-2">
            <input
              type="text"
              value={scene.image_prompt || ''}
              onChange={(e) => handleChange('image_prompt', e.target.value)}
              placeholder="Deskripsikan gambar yang ingin di-generate..."
              className="flex-1 bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-zinc-500 focus:outline-none focus:border-blue-500/50"
            />
            <select
              value={scene.image_style || 'realistic'}
              onChange={(e) => handleChange('image_style', e.target.value)}
              className="bg-white/5 border border-white/10 rounded-lg px-2 py-2 text-sm text-white focus:outline-none"
            >
              <option value="realistic">Realistic</option>
              <option value="anime">Anime</option>
              <option value="3d">3D</option>
              <option value="digital_art">Digital Art</option>
            </select>
          </div>
          <button
            onClick={handleAIGenerate}
            disabled={loading || !scene.image_prompt}
            className="w-full px-3 py-2 bg-blue-500/20 text-blue-400 border border-blue-500/30 rounded-lg text-sm font-medium hover:bg-blue-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
          >
            {loading ? <Loader2 size={14} className="animate-spin" /> : <Wand2 size={14} />}
            {loading ? 'Generating...' : 'Generate Image'}
          </button>
        </div>
      )}

      {scene.image_source === 'stock' && (
        <div className="space-y-2">
          <div className="flex gap-2">
            <input
              type="text"
              value={stockQuery}
              onChange={(e) => setStockQuery(e.target.value)}
              placeholder="Cari gambar stok..."
              className="flex-1 bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-zinc-500 focus:outline-none focus:border-blue-500/50"
              onKeyDown={(e) => e.key === 'Enter' && handleStockSearch()}
            />
            <button
              onClick={handleStockSearch}
              disabled={loading || !stockQuery}
              className="px-3 py-2 bg-white/10 text-white rounded-lg text-sm hover:bg-white/15 disabled:opacity-50 transition-colors"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <Search size={14} />}
            </button>
          </div>
          {stockResults.length > 0 && (
            <div className="grid grid-cols-3 gap-2 max-h-40 overflow-y-auto">
              {stockResults.map((img) => (
                <button
                  key={img.id}
                  onClick={() => {
                    handleChange('image_url', img.url);
                    handleChange('image_source', 'stock');
                  }}
                  className={`rounded-lg overflow-hidden border-2 transition-colors ${
                    scene.image_url === img.url ? 'border-blue-500' : 'border-transparent hover:border-white/20'
                  }`}
                >
                  <img src={img.thumb} alt="" className="w-full h-20 object-cover" />
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      {scene.image_source === 'upload' && (
        <div className="space-y-2">
          <label className="flex flex-col items-center justify-center w-full h-24 border-2 border-dashed border-white/10 rounded-lg cursor-pointer hover:border-white/20 transition-colors">
            <Upload size={20} className="text-zinc-500 mb-1" />
            <span className="text-xs text-zinc-500">Klik atau drag-drop gambar</span>
            <input type="file" accept="image/*" onChange={handleUpload} className="hidden" />
          </label>
        </div>
      )}

      {/* Image Preview */}
      {scene.image_url && (
        <div className="relative">
          <img src={scene.image_url} alt="Preview" className="w-full h-32 object-cover rounded-lg" />
          <button
            onClick={() => {
              handleChange('image_url', '');
              handleChange('image_file_id', '');
            }}
            className="absolute top-1 right-1 p-1 bg-black/60 rounded-full text-white hover:bg-black/80"
          >
            ×
          </button>
        </div>
      )}

      {error && <p className="text-xs text-red-400">{error}</p>}
    </div>
  );
};

export default ImageSelector;
