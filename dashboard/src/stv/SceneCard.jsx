import React from 'react';
import { Trash2, GripVertical, Clock } from 'lucide-react';
import ImageSelector from './ImageSelector';

const SceneCard = ({ scene, index, onUpdate, onDelete, geminiKey }) => {
  const handleChange = (field, value) => {
    onUpdate(index, { ...scene, [field]: value });
  };

  return (
    <div className="bg-white/5 border border-white/10 rounded-xl p-4 space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <GripVertical size={16} className="text-zinc-500 cursor-grab" />
          <span className="text-sm font-semibold text-white bg-white/10 px-2 py-0.5 rounded">
            Scene {index + 1}
          </span>
        </div>
        <button
          onClick={() => onDelete(index)}
          className="p-1.5 text-zinc-500 hover:text-red-400 hover:bg-red-400/10 rounded-lg transition-colors"
        >
          <Trash2 size={16} />
        </button>
      </div>

      <textarea
        value={scene.text}
        onChange={(e) => handleChange('text', e.target.value)}
        placeholder="Tulis narasi untuk scene ini..."
        rows={3}
        className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-zinc-500 focus:outline-none focus:border-blue-500/50 resize-none"
      />

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 flex-1">
          <Clock size={14} className="text-zinc-400" />
          <span className="text-xs text-zinc-400">Durasi:</span>
          <input
            type="range"
            min={3}
            max={15}
            value={scene.duration}
            onChange={(e) => handleChange('duration', parseInt(e.target.value))}
            className="flex-1 h-1 bg-white/10 rounded-lg appearance-none cursor-pointer"
          />
          <span className="text-xs text-white font-mono w-8">{scene.duration}s</span>
        </div>
      </div>

      <ImageSelector
        scene={scene}
        index={index}
        onUpdate={onUpdate}
        geminiKey={geminiKey}
      />
    </div>
  );
};

export default SceneCard;
