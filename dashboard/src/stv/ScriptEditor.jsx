import React from 'react';
import { Plus } from 'lucide-react';
import SceneCard from './SceneCard';

const ScriptEditor = ({ title, scenes, onTitleChange, onSceneUpdate, onSceneDelete, onAddScene, geminiKey }) => {
  return (
    <div className="space-y-4">
      {/* Title Input */}
      <div>
        <label className="block text-xs text-zinc-400 mb-1">Judul Video</label>
        <input
          type="text"
          value={title}
          onChange={(e) => onTitleChange(e.target.value)}
          placeholder="Masukkan judul video..."
          className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-zinc-500 focus:outline-none focus:border-blue-500/50"
        />
      </div>

      {/* Scenes */}
      <div className="space-y-3">
        {scenes.map((scene, index) => (
          <SceneCard
            key={index}
            scene={scene}
            index={index}
            onUpdate={onSceneUpdate}
            onDelete={onSceneDelete}
            geminiKey={geminiKey}
          />
        ))}
      </div>

      {/* Add Scene Button */}
      <button
        onClick={onAddScene}
        className="w-full flex items-center justify-center gap-2 px-4 py-3 border-2 border-dashed border-white/10 rounded-xl text-sm text-zinc-400 hover:border-white/20 hover:text-white transition-colors"
      >
        <Plus size={16} />
        Tambah Scene
      </button>

      {scenes.length === 0 && (
        <p className="text-center text-sm text-zinc-600 py-8">
          Klik "Tambah Scene" untuk mulai membuat video
        </p>
      )}
    </div>
  );
};

export default ScriptEditor;
