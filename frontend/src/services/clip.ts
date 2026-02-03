import api from './api'

export interface Clip {
  id: string
  camera_id: string
  camera_name: string
  name: string
  start_time: string
  end_time: string
  duration_seconds: number
  file_path: string
  thumbnail_path?: string
  is_permanent: boolean
  created_at: string
}

export interface CreateClipRequest {
  camera_id: string
  name: string
  start_time: string
  end_time: string
}

export interface ClipAnalysis {
  id: string
  clip_id: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  results: LPRResult[]
  created_at: string
}

export interface LPRResult {
  plate: string
  confidence: number
  timestamp: string
  frame_number: number
  bbox?: { x: number; y: number; width: number; height: number }
}

export const clipService = {
  async listClips(cameraId?: string): Promise<Clip[]> {
    const { data } = await api.get<{ clips: Clip[] }>('/clips', {
      params: cameraId ? { camera_id: cameraId } : undefined
    })
    return data.clips
  },

  async createClip(request: CreateClipRequest): Promise<Clip> {
    const { data } = await api.post<Clip>('/clips', request)
    return data
  },

  async getClip(clipId: string): Promise<Clip> {
    const { data } = await api.get<Clip>(`/clips/${clipId}`)
    return data
  },

  async deleteClip(clipId: string): Promise<void> {
    await api.delete(`/clips/${clipId}`)
  },

  async analyzeClipLPR(clipId: string): Promise<ClipAnalysis> {
    const { data } = await api.post<ClipAnalysis>(`/clips/${clipId}/analyze/lpr`)
    return data
  },

  async getClipAnalysis(clipId: string): Promise<ClipAnalysis> {
    const { data } = await api.get<ClipAnalysis>(`/clips/${clipId}/analysis`)
    return data
  },

  getClipURL(clipId: string): string {
    return `/api/clips/${clipId}/download`
  },
}
