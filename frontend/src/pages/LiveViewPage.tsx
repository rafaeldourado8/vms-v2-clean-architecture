import { useState, useEffect } from 'react'
import { GridLayoutSelector } from '@/components/live/GridLayoutSelector'
import { CameraSidebar } from '@/components/live/CameraSidebar'
import { VideoPlayer } from '@/components/live/VideoPlayer'
import { cameraService, Camera } from '@/services/camera'
import { streamingService } from '@/services/streaming'

type GridLayout = '1x1' | '2x2' | '3x3' | '4x4'

interface GridSlot {
  camera: Camera | null
  streamUrl: string | null
}

export default function LiveViewPage() {
  const [layout, setLayout] = useState<GridLayout>('2x2')
  const [cameras, setCameras] = useState<Camera[]>([])
  const [gridSlots, setGridSlots] = useState<GridSlot[]>([])
  const [isFullscreen, setIsFullscreen] = useState(false)

  const gridSize = parseInt(layout[0])
  const totalSlots = gridSize * gridSize

  useEffect(() => {
    loadCameras()
  }, [])

  useEffect(() => {
    setGridSlots(Array(totalSlots).fill({ camera: null, streamUrl: null }))
  }, [totalSlots])

  const loadCameras = async () => {
    try {
      const data = await cameraService.listCameras()
      setCameras(data)
    } catch (error) {
      console.error('Failed to load cameras:', error)
    }
  }

  const handleDrop = async (e: React.DragEvent, slotIndex: number) => {
    e.preventDefault()
    const cameraData = e.dataTransfer.getData('camera')
    if (!cameraData) return

    const camera: Camera = JSON.parse(cameraData)

    try {
      await streamingService.startStream(camera.id)
      const urls = await streamingService.getStreamURLs(camera.id)

      setGridSlots((prev) => {
        const newSlots = [...prev]
        newSlots[slotIndex] = { camera, streamUrl: urls.hls }
        return newSlots
      })
    } catch (error) {
      console.error('Failed to start stream:', error)
    }
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    e.dataTransfer.dropEffect = 'copy'
  }

  const handleRemoveCamera = async (slotIndex: number) => {
    const slot = gridSlots[slotIndex]
    if (slot.camera) {
      try {
        await streamingService.stopStream(slot.camera.id)
      } catch (error) {
        console.error('Failed to stop stream:', error)
      }
    }

    setGridSlots((prev) => {
      const newSlots = [...prev]
      newSlots[slotIndex] = { camera: null, streamUrl: null }
      return newSlots
    })
  }

  const handleFullscreen = () => {
    const elem = document.documentElement
    if (!isFullscreen) {
      elem.requestFullscreen?.()
    } else {
      document.exitFullscreen?.()
    }
    setIsFullscreen(!isFullscreen)
  }

  return (
    <div className="flex h-screen bg-gray-950">
      <CameraSidebar cameras={cameras} onCameraSelect={() => {}} />

      <div className="flex-1 flex flex-col">
        <div className="p-4 border-b border-gray-800 flex items-center justify-between">
          <h1 className="text-xl font-bold text-white">Live View</h1>
          <GridLayoutSelector
            currentLayout={layout}
            onLayoutChange={setLayout}
            onFullscreen={handleFullscreen}
          />
        </div>

        <div className="flex-1 p-4">
          <div
            className="grid gap-4 h-full"
            style={{
              gridTemplateColumns: `repeat(${gridSize}, 1fr)`,
              gridTemplateRows: `repeat(${gridSize}, 1fr)`,
            }}
          >
            {gridSlots.map((slot, index) => (
              <div
                key={index}
                onDrop={(e) => handleDrop(e, index)}
                onDragOver={handleDragOver}
                className="relative bg-gray-900 rounded-lg border-2 border-dashed border-gray-700 hover:border-gray-600 transition-colors"
              >
                {slot.camera && slot.streamUrl ? (
                  <VideoPlayer
                    cameraId={slot.camera.id}
                    cameraName={slot.camera.name}
                    streamUrl={slot.streamUrl}
                    onRemove={() => handleRemoveCamera(index)}
                  />
                ) : (
                  <div className="absolute inset-0 flex items-center justify-center text-gray-600">
                    <p className="text-sm">Arraste uma câmera aqui</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
