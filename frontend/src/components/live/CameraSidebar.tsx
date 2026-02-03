import { Camera as CameraIcon, Circle } from 'lucide-react'
import { Camera } from '@/services/camera'

interface CameraSidebarProps {
  cameras: Camera[]
  onCameraSelect: (camera: Camera) => void
}

export function CameraSidebar({ cameras, onCameraSelect }: CameraSidebarProps) {
  const handleDragStart = (e: React.DragEvent, camera: Camera) => {
    e.dataTransfer.setData('camera', JSON.stringify(camera))
    e.dataTransfer.effectAllowed = 'copy'
  }

  return (
    <div className="w-64 bg-gray-900 border-r border-gray-800 flex flex-col">
      <div className="p-4 border-b border-gray-800">
        <h2 className="text-lg font-semibold text-white">Câmeras</h2>
        <p className="text-xs text-gray-400 mt-1">
          Arraste para o grid
        </p>
      </div>

      <div className="flex-1 overflow-y-auto p-2">
        {cameras.map((camera) => (
          <div
            key={camera.id}
            draggable
            onDragStart={(e) => handleDragStart(e, camera)}
            onClick={() => onCameraSelect(camera)}
            className="p-3 mb-2 bg-gray-800 hover:bg-gray-700 rounded-lg cursor-move transition-colors"
          >
            <div className="flex items-center gap-2">
              <CameraIcon className="w-4 h-4 text-gray-400" />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-white truncate">
                  {camera.name}
                </p>
                {camera.location && (
                  <p className="text-xs text-gray-400 truncate">
                    {camera.location}
                  </p>
                )}
              </div>
              <Circle
                className={`w-2 h-2 ${
                  camera.status === 'online'
                    ? 'text-green-500 fill-green-500'
                    : 'text-red-500 fill-red-500'
                }`}
              />
            </div>
          </div>
        ))}

        {cameras.length === 0 && (
          <div className="text-center py-8 text-gray-500">
            <CameraIcon className="w-8 h-8 mx-auto mb-2 opacity-50" />
            <p className="text-sm">Nenhuma câmera</p>
          </div>
        )}
      </div>
    </div>
  )
}
