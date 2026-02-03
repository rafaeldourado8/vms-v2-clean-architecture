import api from './api'

export interface LPRAnalysis {
  id: string
  clip_id: string
  camera_id: string
  camera_name: string
  plate: string
  confidence: number
  timestamp: string
  image_path?: string
  vehicle_type?: string
  created_at: string
}

export interface LPRSearchParams {
  plate?: string
  camera_id?: string
  start_time?: string
  end_time?: string
  min_confidence?: number
  limit?: number
  offset?: number
}

export interface LPRStats {
  total_analyses: number
  unique_plates: number
  avg_confidence: number
  analyses_by_camera: Record<string, number>
}

export const lprService = {
  async searchAnalyses(params: LPRSearchParams): Promise<LPRAnalysis[]> {
    const { data } = await api.get<{ analyses: LPRAnalysis[] }>('/lpr/analyses', { params })
    return data.analyses
  },

  async getAnalysis(analysisId: string): Promise<LPRAnalysis> {
    const { data } = await api.get<LPRAnalysis>(`/lpr/analyses/${analysisId}`)
    return data
  },

  async getStats(cameraId?: string): Promise<LPRStats> {
    const { data } = await api.get<LPRStats>('/lpr/stats', {
      params: cameraId ? { camera_id: cameraId } : undefined
    })
    return data
  },

  async exportCSV(params: LPRSearchParams): Promise<Blob> {
    const { data } = await api.get('/lpr/export', {
      params: { ...params, format: 'csv' },
      responseType: 'blob'
    })
    return data
  },

  async exportPDF(params: LPRSearchParams): Promise<Blob> {
    const { data } = await api.get('/lpr/export', {
      params: { ...params, format: 'pdf' },
      responseType: 'blob'
    })
    return data
  },
}
