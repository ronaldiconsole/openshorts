import React from 'react';
import { Smartphone, Monitor } from 'lucide-react';

const AspectRatioSelector = ({ value, onChange }) => {
  return (
    <div className="flex items-center gap-2">
      <span className="text-xs text-zinc-400">Format:</span>
      <div className="flex gap-1">
        <button
          onClick={() => onChange('9:16')}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
            value === '9:16'
              ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
              : 'bg-white/5 text-zinc-400 border border-transparent hover:bg-white/10'
          }`}
        >
          <Smartphone size={12} />
          9:16 Vertical
        </button>
        <button
          onClick={() => onChange('16:9')}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
            value === '16:9'
              ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
              : 'bg-white/5 text-zinc-400 border border-transparent hover:bg-white/10'
          }`}
        >
          <Monitor size={12} />
          16:9 Horizontal
        </button>
      </div>
    </div>
  );
};

export default AspectRatioSelector;
