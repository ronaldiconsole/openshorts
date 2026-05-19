import React from 'react';
import { Download, Loader2, CheckCircle2, XCircle } from 'lucide-react';

const VideoPreview = ({ jobStatus, result }) => {
  if (!jobStatus) return null;

  return (
    <div className="space-y-3">
      {/* Progress */}
      {jobStatus.status === 'processing' && (
        <div className="space-y-2">
          <div className="flex items-center justify-between text-sm">
            <span className="text-zinc-400">{jobStatus.current_step || 'Processing...'}</span>
            <span className="text-white font-mono">{jobStatus.progress || 0}%</span>
          </div>
          <div className="w-full bg-white/10 rounded-full h-2">
            <div
              className="bg-blue-500 h-2 rounded-full transition-all duration-300"
              style={{ width: `${jobStatus.progress || 0}%` }}
            />
          </div>
        </div>
      )}

      {/* Status */}
      {jobStatus.status === 'completed' && result && (
        <div className="space-y-3">
          <div className="flex items-center gap-2 text-green-400">
            <CheckCircle2 size={16} />
            <span className="text-sm font-medium">Video selesai dibuat!</span>
          </div>

          {/* Video Player */}
          <div className="rounded-xl overflow-hidden bg-black">
            <video
              src={result.video_url}
              controls
              className="w-full max-h-[500px]"
            />
          </div>

          {/* Actions */}
          <div className="flex gap-2">
            <a
              href={result.video_url}
              download
              className="flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-lg text-sm font-medium hover:bg-blue-600 transition-colors"
            >
              <Download size={14} />
              Download Video
            </a>
          </div>

          {result.duration && (
            <p className="text-xs text-zinc-500">Durasi: {result.duration}s</p>
          )}
        </div>
      )}

      {/* Error */}
      {jobStatus.status === 'failed' && (
        <div className="flex items-center gap-2 text-red-400 bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2">
          <XCircle size={16} />
          <span className="text-sm">{jobStatus.current_step || 'Video generation failed'}</span>
        </div>
      )}

      {/* Logs */}
      {jobStatus.logs && jobStatus.logs.length > 0 && (
        <div className="bg-black/30 rounded-lg p-3 max-h-32 overflow-y-auto">
          {jobStatus.logs.slice(-5).map((log, i) => (
            <p key={i} className="text-xs text-zinc-500 font-mono">{log}</p>
          ))}
        </div>
      )}
    </div>
  );
};

export default VideoPreview;
