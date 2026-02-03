import { useState } from 'react'
import { Grid, Maximize2 } from 'lucide-react'

type GridLayout = '1x1' | '2x2' | '3x3' | '4x4'

interface GridLayoutSelectorProps {
  currentLayout: GridLayout
  onLayoutChange: (layout: GridLayout) => void
  onFullscreen: () => void
}

export function GridLayoutSelector({ 
  currentLayout, 
  onLayoutChange, 
  onFullscreen 
}: GridLayoutSelectorProps) {
  const [isOpen, setIsOpen] = useState(false)

  const layouts: GridLayout[] = ['1x1', '2x2', '3x3', '4x4']

  const getGridIcon = (layout: GridLayout) => {
    const size = parseInt(layout[0])
    return (
      <div className="grid gap-0.5" style={{ 
        gridTemplateColumns: `repeat(${size}, 1fr)`,
        width: '24px',
        height: '24px'
      }}>
        {Array.from({ length: size * size }).map((_, i) => (
          <div key={i} className="bg-current rounded-sm" />
        ))}
      </div>
    )
  }

  return (
    <div className="flex items-center gap-2">
      <div className="relative">
        <button
          onClick={() => setIsOpen(!isOpen)}
          className="flex items-center gap-2 px-3 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
        >
          <Grid className="w-4 h-4" />
          <span className="text-sm">{currentLayout}</span>
        </button>

        {isOpen && (
          <div className="absolute top-full mt-2 left-0 bg-gray-800 rounded-lg shadow-lg p-2 z-50">
            <div className="grid grid-cols-2 gap-2">
              {layouts.map((layout) => (
                <button
                  key={layout}
                  onClick={() => {
                    onLayoutChange(layout)
                    setIsOpen(false)
                  }}
                  className={`p-3 rounded-lg transition-colors ${
                    currentLayout === layout
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-700 hover:bg-gray-600 text-gray-300'
                  }`}
                >
                  <div className="flex flex-col items-center gap-1">
                    {getGridIcon(layout)}
                    <span className="text-xs">{layout}</span>
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      <button
        onClick={onFullscreen}
        className="p-2 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
        title="Fullscreen"
      >
        <Maximize2 className="w-4 h-4" />
      </button>
    </div>
  )
}
