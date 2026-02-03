import api from './api'

export interface Camera {
  id: string
  name: string
  location?: string
  manufacturer: 'hikvision' | 'intelbras' | 'dahua' | 'generic'
  ip_address: string
  port: number
  username: string
  protocol: 'rtsp' | 'rtmp' | 'http'
  status: 'online' | 'offline' | 'connecting'
  recording_enabled: boolean
  retention_days: number
  created_at: string
  updated_at: string
}

export interface CreateCameraRequest {
  name: string
  location?: string
  manufacturer: 'hikvision' | 'intelbras' | 'dahua' | 'generic'
  ip_address: string
  port: number
  username: string
  password: string
  protocol?: 'rtsp' | 'rtmp' | 'http'
}

export interface UpdateCameraRequest {
  name?: string
  location?: string
  username?: string
  password?: string
  recording_enabled?: boolean
  retention_days?: number
}

export interface TestConnectionResponse {
  success: boolean
  message: string
  main_stream_url?: string
  sub_stream_url?: string
  latency_ms?: number
}

export const cameraService = {
  async listCameras(): Promise<Camera[]> {
    const { data } = await api.get<{ cameras: Camera[] }>('/cameras')
    return data.cameras
  },

  async getCamera(cameraId: string): Promise<Camera> {
    const { data } = await api.get<Camera>(`/cameras/${cameraId}`)
    return data
  },

  async createCamera(request: CreateCameraRequest): Promise<Camera> {
    const { data } = await api.post<Camera>('/cameras', request)
    return data
  },

  async updateCamera(cameraId: string, request: UpdateCameraRequest): Promise<Camera> {
    const { data } = await api.put<Camera>(`/cameras/${cameraId}`, request)
    return data
  },

  async deleteCamera(cameraId: string, deleteRecordings: boolean = false): Promise<void> {
    await api.delete(`/cameras/${cameraId}`, {
      params: { delete_recordings: deleteRecordings }
    })
  },

  async testConnection(request: CreateCameraRequest): Promise<TestConnectionResponse> {
    const { data } = await api.post<TestConnectionResponse>('/cameras/test', request)
    return data
  },

  async toggleRecording(cameraId: string, enabled: boolean): Promise<void> {
    await api.patch(`/cameras/${cameraId}/recording`, { enabled })
  },

  async getSnapshot(cameraId: string): Promise<Blob> {
    const { data } = await api.get(`/cameras/${cameraId}/snapshot`, {
      responseType: 'blob'
    })
    return data
  },
}
