import { useEffect, useRef, useState } from 'react'
import Hls from 'hls.js'
import { Camera, Circle, Download, Mic, MicOff, Video } from 'lucide-react'

interface VideoPlayerProps {
  cameraId: string
  cameraName: string
  streamUrl: string
  onRemove?: () => void
}

export function VideoPlayer({ cameraId, cameraName, streamUrl, onRemove }: VideoPlayerProps) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const hlsRef = useRef<Hls | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [isOnline, setIsOnline] = useState(false)
  const [isMuted, setIsMuted] = useState(true)
  const [isRecording, setIsRecording] = useState(false)

  useEffect(() => {
    const video = videoRef.current
    if (!video || !streamUrl) return

    setIsLoading(true)
    setError(null)

    if (Hls.isSupported()) {
      const hls = new Hls({
        enableWorker: false,
        lowLatencyMode: true,
        maxBufferLength: 5,
        maxBufferSize: 5 * 1000 * 1000,
      })

      hls.loadSource(streamUrl)
      hls.attachMedia(video)

      hls.on(Hls.Events.MANIFEST_PARSED, () => {
        setIsLoading(false)
        setIsOnline(true)
        video.play().catch(() => {})
      })

      hls.on(Hls.Events.ERROR, (_, data) => {
        if (data.fatal) {
          setIsOnline(false)
          setError('Offline')
          setIsLoading(false)
        }
      })

      hlsRef.current = hls

      return () => {
        hls.destroy()
      }
    }
  }, [streamUrl])

  const handleScreenshot = () => {
    const video = videoRef.current
    if (!video) return

    const canvas = document.createElement('canvas')
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    ctx.drawImage(video, 0, 0)
    canvas.toBlob((blob) => {
      if (!blob) return
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${cameraName}_${new Date().toISOString()}.jpg`
      a.click()
      URL.revokeObjectURL(url)
    }, 'image/jpeg')
  }

  const handleToggleRecording = () => {
    setIsRecording(!isRecording)
    // TODO: Implement manual recording
  }

  const handleToggleMute = () => {
    if (videoRef.current) {
      videoRef.current.muted = !isMuted
      setIsMuted(!isMuted)
    }
  }

  return (
    <div className="relative aspect-video bg-black rounded-lg overflow-hidden group">
      <video
        ref={videoRef}
        className="w-full h-full object-cover"
        muted={isMuted}
        playsInline
        autoPlay
      />

      {isLoading && (
        <div className="absolute inset-0 flex items-center justify-center bg-black/50">
          <div className="w-6 h-6 border-2 border-white border-t-transparent rounded-full animate-spin" />
        </div>
      )}

      {error && (
        <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/80">
          <Camera className="w-8 h-8 text-gray-400 mb-2" />
          <span className="text-xs text-gray-400">{error}</span>
        </div>
      )}

      {/* Overlay Controls */}
      <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity">
        <div className="absolute top-2 right-2 flex gap-2">
          <button
            onClick={handleScreenshot}
            className="p-2 bg-gray-900/80 hover:bg-gray-800 rounded-lg transition-colors"
            title="Screenshot"
          >
            <Download className="w-4 h-4 text-white" />
          </button>

          <button
            onClick={handleToggleRecording}
            className={`p-2 rounded-lg transition-colors ${
              isRecording
                ? 'bg-red-600 hover:bg-red-700 animate-pulse'
                : 'bg-gray-900/80 hover:bg-gray-800'
            }`}
            title="Gravação Manual"
          >
            <Video className="w-4 h-4 text-white" />
          </button>

          <button
            onClick={handleToggleMute}
            className="p-2 bg-gray-900/80 hover:bg-gray-800 rounded-lg transition-colors"
            title={isMuted ? 'Ativar Áudio' : 'Desativar Áudio'}
          >
            {isMuted ? (
              <MicOff className="w-4 h-4 text-white" />
            ) : (
              <Mic className="w-4 h-4 text-white" />
            )}
          </button>
        </div>

        <div className="absolute top-2 left-2">
          <Circle
            className={`w-2 h-2 ${
              isOnline
                ? 'text-green-500 fill-green-500'
                : 'text-red-500 fill-red-500'
            }`}
          />
        </div>

        <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-2">
          <span className="text-xs text-white truncate block">{cameraName}</span>
        </div>
      </div>
    </div>
  )
}
